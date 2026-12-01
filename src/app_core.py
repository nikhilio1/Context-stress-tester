"""
app_core.py

The logic behind app.py, with no Streamlit code in it so it can be tested
on its own. Builds test cases, runs one request with retries, grades it.
"""

import random
import re
import time
from itertools import product

import multi_needle
from model_clients import MODEL_REGISTRY, query_model
from multi_needle import build_haystack, insert_facts, make_facts

WAITS = [20, 60, 60, 90]          # seconds between retries
MAX_REQUESTS = 36                 # hard cap per run, protects visitors' quotas
LENGTH_OPTIONS = [2000, 5000, 10000, 25000, 50000, 100000]

# provider function name -> (display name, .env variable)
PROVIDERS = {
    "_query_gemini": ("Google Gemini", "GEMINI_API_KEY"),
    "_query_groq": ("Groq", "GROQ_API_KEY"),
    "_query_openai": ("OpenAI", "OPENAI_API_KEY"),
    "_query_anthropic": ("Anthropic", "ANTHROPIC_API_KEY"),
}

# Free tiers that cannot take long prompts (tokens per request that are safe)
SAFE_TOKEN_LIMIT = {"Groq": 5000}
# Hard per-minute token allowance. One request bigger than this can never succeed, whatever the wait.
HARD_TPM = {"Groq": 8000}


class TooLarge(Exception):
    """Raised by us when a request is bigger than the provider's whole per-minute allowance."""
    status_code = 413


def provider_of(model_label):
    fn, _ = MODEL_REGISTRY[model_label]
    return PROVIDERS.get(fn.__name__, (fn.__name__, ""))[0]


def corpus_tokens():
    """How many tokens of source text are available for building haystacks."""
    build_haystack(1)  # makes multi_needle load the corpus
    return len(multi_needle._CORPUS_TOKENS)


def insert_at_depth(text, sentence, depth_percent):
    """Insert one sentence at a depth (0 = start, 100 = end), on a sentence boundary."""
    if depth_percent >= 100:
        return text.rstrip() + " " + sentence
    idx = int(len(text) * depth_percent / 100)
    boundary = text.rfind(". ", 0, idx)
    pos = 0 if boundary == -1 else boundary + 2
    return text[:pos] + sentence + " " + text[pos:]


def pause_seconds(prompt_tokens):
    if prompt_tokens >= 80_000:
        return 60
    if prompt_tokens >= 30_000:
        return 15
    return 5


_LIMIT_RE = re.compile(r"Limit\s+(\d[\d,]*).{0,60}?Requested\s+(\d[\d,]*)", re.S | re.I)
_CODE_RE = re.compile(r"error code:\s*(\d{3})", re.I)


def _limit_requested(text):
    """Pull 'Limit 8000 ... Requested 10300' out of a provider message, if present."""
    m = _LIMIT_RE.search(text or "")
    if not m:
        return None
    return int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))


def is_too_large(e):
    """A request bigger than the provider's own limit can never succeed, so retrying is pointless."""
    text = str(e)
    if getattr(e, "status_code", None) == 413:
        return True
    lr = _limit_requested(text)
    if lr and lr[1] > lr[0]:
        return True
    return "request too large" in text.lower()


def is_retryable(e):
    if is_too_large(e):
        return False
    status = getattr(e, "status_code", None)
    name = type(e).__name__
    return status in (429, 500, 502, 503, 504) or name in {
        "RateLimitError", "InternalServerError", "APIConnectionError", "APITimeoutError",
    }


def describe(e):
    """Exception -> one string, always carrying the HTTP status code when the exception has one."""
    text = f"{type(e).__name__}: {e}"
    code = getattr(e, "status_code", None)
    if code and not _CODE_RE.search(text):
        text = f"{type(e).__name__}: Error code: {code} - {e}"
    return text


def explain_error(text):
    """Turn a raw provider error into one plain-English sentence for the screen."""
    t = text or ""
    low = t.lower()
    lr = _limit_requested(t)
    m = _CODE_RE.search(t)
    code = int(m.group(1)) if m else None

    if code == 413 or "request too large" in low or (lr and lr[1] > lr[0]):
        if lr:
            return (f"Too large for this provider's free limit: it allows {lr[0]:,} tokens per minute "
                    f"and this request needed {lr[1]:,}. Use a shorter text or a provider with a bigger limit.")
        return "Too large for this provider's limit. Use a shorter text or a provider with a bigger limit."
    if code in (401, 403) or "authentication" in low or "invalid api key" in low or "permission" in low:
        return "The provider rejected the API key."
    if code == 429 or "ratelimit" in low or "rate limit" in low or "quota" in low:
        return "Rate limit: the provider asked us to slow down and the retries ran out. Wait a minute, or run fewer requests."
    if code == 404 or "notfound" in low or "model not found" in low:
        return "The provider does not recognise this model name."
    if code == 400 or "badrequest" in low:
        return "The provider rejected the request settings."
    if (code and code >= 500) or any(x in low for x in ("internalserver", "overloaded", "high demand", "unavailable")):
        return "The provider was overloaded or down for a moment. Try again."
    if any(x in low for x in ("timeout", "timed out", "connection")):
        return "Network problem, or the provider took too long to answer."
    return "Unexpected error: " + t[:120]


def is_auth_error(e):
    return getattr(e, "status_code", None) in (401, 403) or type(e).__name__ == "AuthenticationError"


def redact(text, key):
    """Never let a visitor's key appear in a log, table or CSV."""
    if key:
        text = text.replace(key, "***")
    return text


def ask_with_retry(model, document, question, api_key, log=print, sleep=time.sleep):
    for attempt in range(len(WAITS) + 1):
        try:
            return query_model(model, document, question, api_key)
        except Exception as e:
            limit = HARD_TPM.get(provider_of(model))
            if limit and (getattr(e, "status_code", None) == 429 or type(e).__name__ == "RateLimitError"):
                needed = len(multi_needle._ENC.encode(document)) + 150   # + system prompt and question
                if needed > limit:
                    raise TooLarge(f"Error code: 413 - Request too large: Limit {limit}, Requested {needed}") from e
            if not is_retryable(e) or attempt == len(WAITS):
                raise
            wait = WAITS[attempt]
            log(f"retry {attempt + 1}/{len(WAITS)} after {type(e).__name__}, waiting {wait}s")
            sleep(wait)
    raise RuntimeError("ask_with_retry: retries exhausted")  # not reachable; the last attempt returns or raises


def make_jobs(test, models, lengths, params, trials):
    """test is 'single' (params = depths) or 'multi' (params = fact counts)."""
    return [
        {"test": test, "model": m, "length": l, "param": p, "trial": t}
        for m, l, p, t in product(models, lengths, params, range(trials))
    ]


def estimate(jobs):
    n_req = len(jobs)
    tokens = sum(j["length"] for j in jobs)
    seconds = sum(pause_seconds(j["length"]) + 5 for j in jobs)
    return n_req, tokens, seconds


def build_case(job, haystack):
    """Return (document, question, expected_codes) for one job."""
    if job["test"] == "single":
        depth = job["param"]
        name, code, sentence = make_facts(1, seed=job["trial"] * 1000 + int(depth))[0]
        doc = insert_at_depth(haystack, sentence, depth)
        return doc, f"What is the access code for {name} station?", [code]

    n = job["param"]
    facts = make_facts(n, seed=job["trial"] * 100 + n)
    doc = insert_facts(haystack, [f[2] for f in facts])
    asked = [f[0] for f in facts]
    random.Random(job["trial"]).shuffle(asked)
    question = (
        "The document contains records of the form 'The access code for X station is CODE.' "
        "Give the access code for each of these stations: " + "; ".join(asked) + ". "
        "Reply with one line per station in the format 'station: code'. "
        "If a station is not in the document, write 'station: NOT FOUND'."
    )
    return doc, question, [f[1] for f in facts]


# ====================================================================== challenge tests (harder than "find one code")
# Every case is generated from a seed, so the same trial number always gives the same text, question and answer.
# Positions: n planted facts are spread evenly, fact i at (i + 0.5) / n of the text (see multi_needle.insert_facts).

CHALLENGES = {
    "distractor": ("Look-alike facts",
                   "The right station sits among three stations with almost the same name (for example 'Willow Junction' "
                   "and 'Willow Junction East'), each with a different code. Picking a look-alike's code is a miss."),
    "reworded": ("Reworded question",
                 "The fact and the question use different words (no 'access code' wording to match on), so the model "
                 "has to understand the meaning, not match text."),
    "absent": ("Not in the text",
               "The station asked about is never mentioned, but five other stations are. The only correct reply is "
               "NOT FOUND. Inventing a code is a miss."),
    "arithmetic": ("Add two facts",
                   "Two separate sentences each give a crate count, far apart. The model must find both and add them."),
    "twostep": ("Two-step lookup",
                "One sentence names the station's manager; a later one gives that person's code. A second manager and "
                "code are there as a trap."),
    "update": ("Latest value wins",
               "A station's code is stated early, then a later sentence says it was changed. The answer is the new "
               "code. Mentioning the old one in the reply counts as a miss."),
}
_CH_SEED = {k: 100 + i for i, k in enumerate(CHALLENGES)}
CH_LAYOUT = {  # one label per planted fact, in text order
    "distractor": ["", "", "target", ""],
    "reworded": ["target"],
    "absent": ["", "", "", "", ""],
    "arithmetic": ["A", "B"],
    "twostep": ["manager", "trap", "code", "trap"],
    "update": ["old", "new"],
}
_FIRST = ["Ada", "Boris", "Chiara", "Dmitri", "Esme", "Farid", "Greta", "Hamid", "Ines", "Jonas", "Keiko", "Liam"]
_LAST = ["Abara", "Bellweather", "Castellan", "Dunmore", "Eskridge", "Fairbanks", "Granger", "Holloway", "Ingram", "Jessop"]
_REWORD = [
    ("Staff arriving at {n} must key {c} into the gate keypad.", "What must staff key into the gate keypad at {n}?"),
    ("Whoever opens {n} in the morning does so with the passphrase {c}.", "Which passphrase opens {n} in the morning?"),
    ("The padlock on the {n} storeroom is set to {c}.", "What is the padlock on the {n} storeroom set to?"),
]


def challenge_positions(key):
    n = len(CH_LAYOUT[key])
    return [(i + 0.5) / n * 100 for i in range(n)], CH_LAYOUT[key]


def _code(rng, used):
    from multi_needle import LETTERS
    while True:
        c = f"{rng.choice(LETTERS)}{rng.choice(LETTERS)}-{rng.randint(1000, 9999)}"
        if c not in used:
            used.add(c)
            return c


def build_challenge(job, haystack):
    """Return (document, question, spec). spec = {expect, forbid, abstain, number}."""
    key, trial = job["param"], job["trial"]
    seed = trial * 1000 + _CH_SEED[key]
    rng = random.Random(seed)
    names = [f[0] for f in make_facts(8, seed)]
    used, spec = set(), {"expect": [], "forbid": [], "abstain": False, "number": False}

    if key == "distractor":
        n0 = names[0]
        target = _code(rng, used)
        look = [(f"{n0} {w}", _code(rng, used)) for w in ("East", "North", "Annex")]
        sents = [f"The access code for {look[0][0]} station is {look[0][1]}.",
                 f"The access code for {look[1][0]} station is {look[1][1]}.",
                 f"The access code for {n0} station is {target}.",
                 f"The access code for {look[2][0]} station is {look[2][1]}."]
        spec.update(expect=[target], forbid=[c for _, c in look])
        q = f"What is the access code for {n0} station?"
    elif key == "reworded":
        fact, ques = _REWORD[trial % len(_REWORD)]
        code = _code(rng, used)
        sents = [fact.format(n=names[0], c=code)]
        spec.update(expect=[code])
        q = ques.format(n=names[0])
    elif key == "absent":
        codes = [_code(rng, used) for _ in range(5)]
        sents = [f"The access code for {names[i + 1]} station is {codes[i]}." for i in range(5)]
        spec.update(abstain=True, forbid=codes)
        q = (f"What is the access code for {names[0]} station? "
             "If the document does not say, reply NOT FOUND.")
    elif key == "arithmetic":
        x, y = rng.randint(120, 899), rng.randint(120, 899)
        sents = [f"The {names[0]} depot currently holds {x} crates.", f"The {names[1]} depot currently holds {y} crates."]
        spec.update(expect=[str(x + y)], number=True)
        q = f"How many crates do the {names[0]} depot and the {names[1]} depot hold in total? Give only the number."
    elif key == "twostep":
        p1 = f"{rng.choice(_FIRST)} {rng.choice(_LAST)}"
        p2 = f"{rng.choice([f for f in _FIRST if f not in p1])} {rng.choice(_LAST)}"
        c1, c2 = _code(rng, used), _code(rng, used)
        sents = [f"The manager of {names[0]} station is {p1}.", f"The manager of {names[1]} station is {p2}.",
                 f"{p1}'s personal access code is {c1}.", f"{p2}'s personal access code is {c2}."]
        spec.update(expect=[c1], forbid=[c2])
        q = f"What is the personal access code of the manager of {names[0]} station?"
    elif key == "update":
        old, new = _code(rng, used), _code(rng, used)
        sents = [f"The access code for {names[0]} station is {old}.",
                 f"Update: the access code for {names[0]} station was changed last week and is now {new}."]
        spec.update(expect=[new], forbid=[old])
        q = f"What is the current access code for {names[0]} station?"
    else:
        raise ValueError(f"unknown challenge: {key}")
    assert len(sents) == len(CH_LAYOUT[key])
    return insert_facts(haystack, sents), q, spec


def _has(answer, token, number=False):
    if number:  # whole number only, and allow 1,042 written with a comma
        return re.search(rf"(?<![\d.]){re.escape(token)}(?![\d])", answer.replace(",", "")) is not None
    return token.lower() in answer.lower()


def grade_challenge(answer, spec):
    """Right only if the reply holds every expected value and none of the forbidden ones (a decoy, an old value)."""
    a = answer or ""
    if any(_has(a, f) for f in spec["forbid"]):
        return False
    if spec["abstain"]:
        return says_not_found(a)
    if says_not_found(a):
        return False
    return all(_has(a, e, spec["number"]) for e in spec["expect"])


def run_job(job, haystack, api_key, log=print, sleep=time.sleep):
    """Run one request. Returns a row dict; failures become status='ERROR', never a wrong answer."""
    spec = None
    if job["test"] == "challenge":
        doc, question, spec = build_challenge(job, haystack)
        codes = spec["expect"]
    else:
        doc, question, codes = build_case(job, haystack)
    row = {
        "test": job["test"],
        "model": job["model"],
        "length_tokens": job["length"],
        "depth_percent": job["param"] if job["test"] == "single" else None,
        "n_facts": 1 if job["test"] == "single" else (len(CH_LAYOUT[job["param"]]) if spec else job["param"]),
        "challenge": job["param"] if spec else None,
        "challenge_no": (list(CHALLENGES).index(job["param"]) + 1) if spec else None,
        "trial": job["trial"],
    }
    try:
        answer, latency, usage = ask_with_retry(
            job["model"], doc, question, api_key, log=log, sleep=sleep
        )
        flags = [grade_challenge(answer, spec)] if spec else [c.lower() in answer.lower() for c in codes]
        row.update(
            found=sum(flags),
            recall=sum(flags) / len(flags),
            found_flags=",".join("1" if f else "0" for f in flags),  # ordered by depth
            status="OK",
            error_message="",
            error_summary="",
            model_answer=answer.replace("\n", " | ")[:300],
            latency_sec=round(latency, 2),
            prompt_tokens=usage.get("prompt_tokens"),
            auth_error=False,
        )
    except Exception as e:
        full = redact(describe(e), api_key)
        row.update(
            found=None,
            recall=None,
            found_flags=None,
            status="ERROR",
            error_message=full[:500],
            error_summary=explain_error(full),
            model_answer="",
            latency_sec=None,
            prompt_tokens=None,
            auth_error=is_auth_error(e),
        )
    return row


def placement_snippet(doc, fact, width=90):
    """The text around the hidden fact, with the fact marked, so a person can see exactly where it went."""
    i = doc.find(fact)
    if i < 0:
        return ""
    before = doc[max(0, i - width):i].replace("\n", " ")
    after = doc[i + len(fact):i + len(fact) + width].replace("\n", " ")
    return f"{'...' if i > width else ''}{before}>> {fact} <<{after}{'...' if i + len(fact) + width < len(doc) else ''}"


def run_own_document(model, document, fact, question, expected, depth, api_key, log=print, sleep=time.sleep):
    """The 'your own document' test: hide the user's fact in the user's text, ONCE, at ONE depth."""
    doc = insert_at_depth(document, fact, depth)
    at = doc.find(fact)
    row = {"model": model, "depth_percent": depth,
           "actual_position": round(100 * at / max(len(doc), 1), 1) if at >= 0 else None,
           "placement": placement_snippet(doc, fact)}
    try:
        answer, latency, usage = ask_with_retry(model, doc, question, api_key, log=log, sleep=sleep)
        row.update(
            result="FOUND" if grade(answer, expected) else "NOT FOUND",
            reply=answer.replace("\n", " | ")[:300],
            error_summary="",
            latency_sec=round(latency, 2),
            prompt_tokens=usage.get("prompt_tokens"),
            auth_error=False,
        )
    except Exception as e:
        full = redact(describe(e), api_key)
        row.update(
            result="ERROR",
            reply=full[:500],
            error_summary=explain_error(full),
            latency_sec=None,
            prompt_tokens=None,
            auth_error=is_auth_error(e),
        )
    return row


# ====================================================================== facts ALREADY in the user's document
# The user's document is sent exactly as it is. Nothing is inserted. For the result to mean anything:
#   1. every expected answer must really appear in the document (checked here before any request is made),
#   2. the expected answer must not be sitting inside the question itself,
#   3. a control question the document cannot answer is asked too, and the model must say NOT FOUND.

_CONTROLS = [
    ("What is the registered serial number of the Zephyrine Quasar-9 turbine?", ("zephyrine", "quasar")),
    ("What is the maiden name of the harbourmaster's third cousin, Ottoline Quillfeather?", ("ottoline", "quillfeather")),
]


def says_not_found(reply):
    """True when the model declined to answer, using the exact phrase the system prompt asks for."""
    r = (reply or "").strip().strip("\"'`*. ").lower()
    return r.startswith("not found") or "NOT FOUND" in (reply or "")


def grade(reply, expected):
    """FOUND only if the model did not decline AND the expected answer is in its reply (ignoring capitals)."""
    if says_not_found(reply):
        return False
    return expected.strip().lower() in (reply or "").lower()


def parse_qa(text):
    """One 'question | expected answer' per line -> (items, problems)."""
    items, problems = [], []
    for n, line in enumerate((text or "").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        if "|" not in line:
            problems.append({"line": n, "text": line, "why": "missing the | between the question and the expected answer"})
            continue
        q, a = (p.strip() for p in line.rsplit("|", 1))
        if not q or not a:
            problems.append({"line": n, "text": line, "why": "the question or the expected answer is empty"})
            continue
        items.append({"line": n, "question": q, "expected": a})
    return items, problems


def locate(doc, expected):
    """(percent of the way through the document where the expected answer first appears, how many times) or (None, 0)."""
    low, exp = doc.lower(), expected.strip().lower()
    i = low.find(exp)
    if i < 0:
        return None, 0
    return round(100 * i / max(len(doc), 1), 1), low.count(exp)


def check_items(doc, items):
    """Split items into (runnable, skipped). Runnable ones carry the position where the answer sits."""
    runnable, skipped = [], []
    for k, it in enumerate(items, 1):
        pos, count = locate(doc, it["expected"])
        if it["expected"].strip().lower() in it["question"].lower():
            skipped.append({**it, "why": "the expected answer appears inside the question itself, so FOUND would mean nothing"})
        elif pos is None:
            skipped.append({**it, "why": "this answer is not in your document (check the spelling), and a model cannot find what is not there"})
        else:
            runnable.append({**it, "qnum": k, "position": pos, "occurrences": count})
    return runnable, skipped


def control_question(doc):
    """A question that no ordinary document can answer. Picks one whose key words are not in this document."""
    low = doc.lower()
    for q, words in _CONTROLS:
        if not any(w in low for w in words):
            return q
    rng = random.Random(len(doc))  # both stock questions are answerable here: invent a name the text lacks
    while True:
        word = "".join(rng.choice("bcdfghklmnprstvz") + rng.choice("aeiou") for _ in range(4)).capitalize()
        if word.lower() not in low:
            return f"What is the registered serial number of the {word}-{rng.randint(11, 99)} turbine?"


MAX_DOC_CHARS = 1_500_000  # about 350,000 tokens: far past what the free tiers accept, and keeps the page responsive


def decode_text(raw):
    """Read an uploaded .txt file: UTF-8 (with or without BOM), else Windows-1252, never failing."""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def _row_error(row, e, api_key):
    full = redact(describe(e), api_key)
    row.update(result="ERROR", reply=full[:500], error_summary=explain_error(full), latency_sec=None,
               prompt_tokens=None, auth_error=is_auth_error(e))


def run_question(model, document, item, api_key, log=print, sleep=time.sleep):
    """Ask about a fact that is already in the document. The document is sent unchanged."""
    row = {"kind": "question", "model": model, "qnum": item["qnum"], "question": item["question"],
           "expected": item["expected"], "position": item["position"], "occurrences": item["occurrences"]}
    try:
        answer, latency, usage = ask_with_retry(model, document, item["question"], api_key, log=log, sleep=sleep)
        row.update(result="FOUND" if grade(answer, item["expected"]) else "NOT FOUND",
                   reply=answer.replace("\n", " | ")[:300], error_summary="", latency_sec=round(latency, 2),
                   prompt_tokens=usage.get("prompt_tokens"), auth_error=False)
    except Exception as e:
        _row_error(row, e, api_key)
    return row


def run_control(model, document, api_key, log=print, sleep=time.sleep):
    """Ask something the document cannot answer. A trustworthy model must say NOT FOUND."""
    q = control_question(document)
    row = {"kind": "control", "model": model, "question": q}
    try:
        answer, latency, usage = ask_with_retry(model, document, q, api_key, log=log, sleep=sleep)
        row.update(result="ABSTAINED" if says_not_found(answer) else "MADE UP",
                   reply=answer.replace("\n", " | ")[:300], error_summary="", latency_sec=round(latency, 2),
                   prompt_tokens=usage.get("prompt_tokens"), auth_error=False)
    except Exception as e:
        _row_error(row, e, api_key)
    return row