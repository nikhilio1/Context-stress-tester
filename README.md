https://context-stress-tester.streamlit.app/
# Context Window Retrieval Stress Tester

A needle-in-a-haystack test bench for large language models. It hides a made-up fact (the "needle") inside a long text (the "haystack") at a chosen depth, asks the model to find it, grades the answer, and shows where retrieval starts to fail.

**Live app:** `<add your deployed URL here>`

Models advertise large context windows. This project measures the other half: how reliably a model *finds* things in them. You bring your own API key, pick a model, and run the tests in your browser.

---

## What you can do in the app

| Page | What it does |
| --- | --- |
| **Dashboard** | Summary of the saved experiment runs: totals, accuracy by text length, accuracy by model, latest requests. |
| **Run a test** | Run a live test with your own key. Choose **One fact** (accuracy by length and depth), **Many facts at once** (recall when 2 to N facts are hidden) or **Challenge tests** (harder question types, below). Results appear as a heatmap. |
| **Your own document** | Paste or upload a document and check whether a model finds facts in it: either facts you hide yourself, or facts that are already in your text (with integrity checks that the answer really is there). |
| **Saved results** | The larger experiment runs, which are too long to repeat live. |

### Challenge tests

Every case is generated from a fixed seed, so a given trial always gives the same text, question and answer.

| Challenge | What it tests | Counted as a miss when |
| --- | --- | --- |
| Look-alike facts | The right station sits among three with almost the same name | The reply contains a look-alike's code |
| Reworded question | The fact and question share no keywords | The model does not understand the meaning |
| Not in the text | The station asked about is never mentioned | The model invents a code instead of `NOT FOUND` |
| Add two facts | Two crate counts, far apart, must be added | Wrong total |
| Two-step lookup | A manager is named in one place, their code in another, with a decoy | Wrong person's code |
| Latest value wins | A code is changed by a later sentence | The reply contains the old code at all |

### How to read a heatmap

- Green = found, amber = sometimes, red = missed.
- A box reading **67%** with 3 trials means 2 of 3 correct. Each trial is right or wrong, so small trial counts give coarse percentages.
- **Hatched deep red, "ERR/FAILED"** means the *request* failed (rate limit, bad key, text too large for the plan). This is an error, not a wrong answer, and it is **never counted in accuracy**.

---

## How it works

1. **Haystack:** background text is built from the `.txt` files in `data/sources/`, shuffled with a fixed seed (42), and trimmed to an exact token count (`tiktoken`, `cl100k_base`). If no files are present, the app generates its own neutral background text.
2. **Insertion:** each fact goes in at a chosen depth (0% = start, 100% = end), snapped back to the previous sentence boundary so a sentence is never cut.
3. **Query:** the document and a question are sent at temperature 0. The system prompt says to answer only from the document, or reply `NOT FOUND`.
4. **Grading:** the reply must contain the expected value (case-insensitive). Challenge tests also reject replies that contain a forbidden value (a decoy or an old value).
5. **Logging:** one row per request, with `status` (`OK` or `ERROR`), latency and token counts.
6. **Retries:** rate limits (429), server errors (5xx) and connection errors are retried after 20, 60, 60 and 90 seconds. Errors such as 400/401/404 are not retried.

---

## Safety and privacy

- **Your key stays in your browser session.** It is never saved, logged or written to a file. The app has no `.env` option; the deployment holds no keys.
- **Request cap:** each run is limited to 36 requests, so a free quota is not used up by accident.
- **Your document is sent to the provider you choose** (Google, Groq and so on) to get an answer. Do not paste anything confidential.
- **Free-tier limits are respected:** Groq's free plan allows about 8,000 tokens per minute, so the app refuses larger requests for it instead of failing.

---

## Results

**`gemini-3.5-flash-lite`, one fact:** 108 of 108 correct across 10K, 50K and 100K tokens, three depths (0%, 50%, 100%), four needle types and 12 trials per cell.

- No "lost in the middle" effect was seen in this range.
- With 12 trials per cell this rules out large failure rates, not small ones.
- One earlier miss (a `NOT FOUND` at 10K, 25% depth) did not reproduce in 6 re-runs.

**Fill in after your runs:**

| Test | Model | Setting | Result |
| --- | --- | --- | --- |
| Many facts at once | | | |
| Challenge: look-alike, reworded, not in text | | | |
| Challenge: add two, two-step, latest value wins | | | |

`gpt-oss-20b` on Groq's free plan cannot take more than about 5,000 tokens, so its long-text rows show as failed requests. This is a plan limit, not a model result.

---

## Run it locally (Windows, PowerShell)

```powershell
git clone <your-repo-url>
cd context-stress-tester
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Use Python 3.12 or 3.13. Use `python -m pip` and `python -m streamlit` so the virtual environment's own Python is used. Run everything from the project root.

The command-line scripts (for the saved experiment runs) read keys from a `.env` file (git-ignored; see `.env.example`):

```
GEMINI_API_KEY=your_key_here
GROQ_API_KEY=your_key_here
```

### Supported models

| Label | Provider | Free-tier note |
| --- | --- | --- |
| `gemini-3.5-flash-lite` | Google Gemini | 15 requests/min, 250K input tokens/min, 500 requests/day (limits vary by key) |
| `gpt-oss-20b` | Groq | 8,000 tokens/min, so about 5K tokens per request |

OpenAI and Anthropic clients are also wired in `src/model_clients.py`. To add a model, write a `_query_xxx` function and register it in `MODEL_REGISTRY`.

---

## Project structure

```
context-stress-tester/
├── app.py                  # Streamlit app (pages, layout, run loop)
├── src/
│   ├── app_core.py         # jobs, grading, challenge tests, retries (no Streamlit)
│   ├── multi_needle.py     # background text, fact generation, insertion
│   ├── filler.py           # generated neutral background text
│   ├── model_clients.py    # one wrapper per provider
│   ├── ui_strip.py, ui_dash.py, ui_charts.py, ui_float.py, ui_polish.py   # theme, dashboard, heatmaps, responsive CSS
│   └── haystack.py, needle.py, run_experiment.py, visualize.py            # command-line harness
├── data/sources/           # background text (see ATTRIBUTION.md)
├── results/                # saved runs (CSV)
├── demo/                   # demo documents, DEMO_TESTS.md, TEST_PLAN.md
├── .streamlit/config.toml  # theme
├── ATTRIBUTION.md, DECISIONS.md, requirements.txt, .env.example
```

---

## Limitations

- **Small samples.** A few trials per cell: small failure rates can go unseen, and results are coarse (see "67%" above).
- **Synthetic facts.** The needles are made up and short. Real documents are messier.
- **Grading is string matching.** It can accept a reply that lists several candidates, or reject a correct answer worded unexpectedly. A model-based grader would be stricter.
- **Token counts use `cl100k_base`,** not each model's own tokenizer (about 1.5% off for Gemini at 100K).
- **Free plans limit what can be tested:** text length, requests per minute and per day.
- Results describe the models, prompt and settings tested, not other models.

---

## Data attribution

Background text in `data/sources/` is partly from English Wikipedia (CC BY-SA 4.0). See [ATTRIBUTION.md](ATTRIBUTION.md). The invented facts inserted into it are not from Wikipedia and are not true.

## Further reading

- Design decisions: [DECISIONS.md](DECISIONS.md)
- Demo script and test plan: [demo/DEMO_TESTS.md](demo/DEMO_TESTS.md), [demo/TEST_PLAN.md](demo/TEST_PLAN.md)
- *Lost in the Middle* (Liu et al., 2023), on position effects in long-context retrieval.