# Full-site test plan: 4 tests per tab, 2 per model, plus the Challenge tests

Models: `gemini-3.5-flash-lite` and `gpt-oss-20b` (Groq). Pick **one** model at a time in the sidebar drop-down **Model to test**.
"Expected" is what I believe will happen, not a guarantee. If a model surprises you, write down what you saw; that is a valid result.

## Before you start

1. Paste your Gemini key (and your Groq key when you test Groq) into the sidebar key box.
2. Launch: `python -m streamlit run app.py`
3. Real sizes of the demo files (the app prints the same number): `demo_document_short.txt` = **1,365 tokens**, `demo_document_long.txt` = **9,576 tokens**. (Earlier notes said 1,800 and 12,900. Those were wrong estimates.)
4. Groq's free tier allows **8,000 tokens per minute**, so it handles the short document and 2,000-token tests, and rejects anything of about 8,000 tokens or more. That is the planned failure in tests 4 and 8.
5. With **Trials per setting = 1**, the app always generates the same facts (listed below), so you can check answers by eye.

Colours: green = found, red = missed, hatched deep red "FAILED" = the request failed (not the model's fault, never counted as wrong).

---

## Tab 1: Run a test (sidebar: **Run a test**)

Fields: **What to hide**, **Trials per setting**, **Text length (tokens)**, then **Hide the fact at depth (%)** or **How many facts to hide**. Length and depth are clickable pills; click to turn them on or off.

### Test 1: Gemini, one fact at three depths (about 1 minute)

| Field | Value |
|---|---|
| Model to test | `gemini-3.5-flash-lite` |
| What to hide | One fact |
| Trials per setting | 1 |
| Text length (tokens) | 10,000 only |
| Hide the fact at depth (%) | 0, 50, 100 |

- **Plan line:** 3 requests, about 30,000 tokens sent.
- **Facts the app hides (you type none of them):**

| Depth | Fact | Question | Expected answer |
|---|---|---|---|
| 0% | The access code for Willow Junction station is NP-1663. | What is the access code for Willow Junction station? | NP-1663 |
| 50% | The access code for Nimbus Lodge station is JM-4972. | What is the access code for Nimbus Lodge station? | JM-4972 |
| 100% | The access code for Ember Lodge station is QQ-3863. | What is the access code for Ember Lodge station? | QQ-3863 |

- **Expected:** one row "10,000 tokens", three green boxes (100%, n=1) under start / middle / end. Metrics: answered 3, failed 0.

### Test 2: Gemini, many facts at once (about 1 minute)

| Field | Value |
|---|---|
| Model to test | `gemini-3.5-flash-lite` |
| What to hide | Many facts at once |
| Trials per setting | 1 |
| Text length (tokens) | 10,000 only |
| How many facts to hide | 5, 10 |

- **Plan line:** 2 requests, about 20,000 tokens.
- **5 facts:** Quartz Quarry `YZ-9684`, Hollow Hangar `AQ-5080`, Tundra Relay `WB-3569`, Kestrel Annex `DM-8685`, Velvet Estate `HN-9908`. The question asks for all five stations in shuffled order.
- **10 facts:** ten codes starting with Pewter Junction `JW-3625`, Amber Outpost `BS-9029`, Lunar Relay `LC-5095` (the app shows the rest in "All answers").
- **Expected:** two boxes, "5 facts" and "10 facts", most likely 100% recall. The score is the share of codes found: 4 of 5 = 80%.

### Test 3: Groq, many facts at once on a short text (about 1 minute)

| Field | Value |
|---|---|
| Model to test | `gpt-oss-20b` |
| What to hide | Many facts at once |
| Trials per setting | 1 |
| Text length (tokens) | 2,000 only |
| How many facts to hide | 3, 5 |

- **Plan line:** 2 requests, about 4,000 tokens. No orange Groq warning, because 2,000 is under its 5,000-token safe size.
- **3 facts:** Hollow Ridge `EM-8766`, Quartz Annex `WU-2073`, Onyx Quarry `VA-8687`. **5 facts:** same five as Test 2.
- **Expected:** two boxes, likely 100% each. A "retry" line in the log is fine; it means Groq's per-minute limit was close.

### Test 4: Groq fails at 10,000 tokens (about 1 minute)

| Field | Value |
|---|---|
| Model to test | `gpt-oss-20b` |
| What to hide | One fact |
| Trials per setting | 1 |
| Text length (tokens) | 2,000 and 10,000 |
| Hide the fact at depth (%) | 0, 100 |

- **Facts:** depth 0 is Willow Junction `NP-1663`; depth 100 is Ember Lodge `QQ-3863` (same at both lengths).
- **Plan line:** 4 requests, about 24,000 tokens sent, plus an orange warning that Groq only allows about 5,000 tokens at a time (the 10,000 length is over it).
- **Expected:**
  - Row "2,000 tokens": two green boxes (100%).
  - Row "10,000 tokens": two hatched deep-red **FAILED** boxes.
  - A red callout: "Too large for this provider's free limit: it allows 8,000 tokens per minute and this request needed about 10,300."
  - No "retry" lines on the 10,000-token requests.
- **Say:** "The same model reads 2,000 tokens easily and cannot even accept 10,000 on this free plan. That is a failed request, not a wrong answer."

---

## Tab 2: Your own document (sidebar: **Your own document**)

Upload the file, choose **What do you want to test?**, then fill the box that appears. For Tests 5 to 8 choose **Facts already in my document** and paste these three lines into the questions box:

```
Who was the library's founding librarian? | Edmund Thackeray
How much did the annual book sale raise? | 7,413
Who donated the oldest item in the rare books room? | Calloway
```

Each answer exists exactly once in both files. Where it sits: short file **17.7%, 51.8%, 86.0%**; long file **15.3%, 50.0%, 85.2%**.
The app adds one **control question** the document cannot answer ("What is the registered serial number of the Zephyrine Quasar-9 turbine?"). The correct reply is NOT FOUND, shown as ABSTAINED.
Each test below makes 3 questions + 1 control = **4 requests**.

### Test 5: Gemini, short document, plus two bad lines

| Field | Value |
|---|---|
| Model to test | `gemini-3.5-flash-lite` |
| Upload | `demo_document_short.txt` (1,365 tokens) |
| Mode | Facts already in my document |
| Questions box | The three lines above, plus these two: |

```
Who is the CEO? | Zorg
What is Edmund Thackeray's role? | Edmund Thackeray
```

- **Expected before you click:** a check table. Three rows say "in document at 17.7% / 51.8% / 86%". Two rows say **skipped**: the first because "this answer is not in your document", the second because "the expected answer appears inside the question itself".
- **Plan line:** 3 questions plus 1 control = 4 requests (the skipped lines cost nothing).
- **Expected result:** three green FOUND (replies: Edmund Thackeray, 7,413 pounds, Calloway or the Calloway family) and the control ABSTAINED.

### Test 6: Gemini, long document

| Field | Value |
|---|---|
| Model to test | `gemini-3.5-flash-lite` |
| Upload | `demo_document_long.txt` (9,576 tokens) |
| Mode | Facts already in my document |
| Questions box | The three lines above only |

- **Expected:** three green FOUND, answers at about 15%, 50%, 85%, and the control ABSTAINED. 4 requests of about 9,700 tokens, with short pauses (about 1 minute).
- **Say:** "Same questions, a document seven times longer. Gemini still finds all three."

### Test 7: Groq, short document

| Field | Value |
|---|---|
| Model to test | `gpt-oss-20b` |
| Upload | `demo_document_short.txt` (1,365 tokens) |
| Mode | Facts already in my document |
| Questions box | The three lines above only |

- **Expected:** three green FOUND and the control ABSTAINED. About 1,500 tokens per request, 6,000 in all, close to Groq's 8,000-per-minute limit, so one "retry" line in the log is normal.
- **If a box is red NOT FOUND:** the model really missed. Read the reply in the table and say so.

### Test 8: Groq, long document (the planned failure)

| Field | Value |
|---|---|
| Model to test | `gpt-oss-20b` |
| Upload | `demo_document_long.txt` (9,576 tokens, orange warning) |
| Mode | Facts already in my document |
| Questions box | The three lines above only |

- **Expected:** all 4 boxes (three questions and the control) hatched deep red **FAILED**. Reason: "Too large for this provider's free limit: it allows 8,000 tokens per minute and this request needed about 9,700." Counts: found 0, not found 0, request failed 3.
- **Say:** "FAILED is not NOT FOUND. The model never got to read the document."

### Bonus Test 9: Plant a fact (the stress test)

| Field | Value |
|---|---|
| Model to test | `gemini-3.5-flash-lite` |
| Upload | `demo_document_short.txt` |
| Mode | Plant a fact (stress test) |
| Fact to hide | `The maintenance key for Hangar 9 is OSPREY-42.` |
| Question to ask | `What is the maintenance key for Hangar 9?` |
| Expected answer | `OSPREY-42` |
| Hide it at depth (%) | 0, 50, 100 |

- **Expected:** three green FOUND. This fact is **not** in your file; the app inserts it in memory, once per request, and never changes the file on disk.
- **Then change the question to** `What is the vault code?` **and run again:** three red NOT FOUND, because the document has no vault code.

---

## Suggested order (about 15 minutes in all)

1. Test 1 (warm-up), then Test 5 (Tab 2 checks).
2. Test 4 and Test 8 (the two planned Groq failures).
3. Test 6 (the contrast with Test 8), then Test 2.
4. Tests 3 and 7 (Groq successes), then bonus Test 9.

Take screenshots of a good run beforehand in case the internet fails.

---

## New: Challenge tests (Tab 1, **What to hide = Challenge tests**)

These are the harder tests. Finding one made-up code is the easiest thing a model can do; these are where a good model can still slip. Pick which challenges to run with the pills. Each one is generated from a fixed seed, so **trial 1 always gives the same text, question and answer** (shown below for trial 1; the app's first trial).

| Challenge | What is planted | Question | Right answer | Counts as a miss if... |
|---|---|---|---|---|
| Look-alike facts | Four stations: Ember Lodge **East** `FY-7439` (12%), Ember Lodge **North** `ZM-8102` (38%), **Ember Lodge** `EQ-8453` (62%), Ember Lodge **Annex** `SD-9731` (88%) | What is the access code for Ember Lodge station? | `EQ-8453` | the reply holds any look-alike code |
| Reworded question | "Staff arriving at Pewter Pier must key UG-9834 into the gate keypad." (50%) | What must staff key into the gate keypad at Pewter Pier? | `UG-9834` | the reply lacks it, or says NOT FOUND |
| Not in the text | Five other stations (Saffron Dock `EX-6869`, Quartz Mill `FT-3989`, Kestrel Annex `NK-8030`, Frost Dock `UU-1708`, Pewter Annex `ZS-9896`) | What is the access code for **Ember Mill** station? If the document does not say, reply NOT FOUND. | `NOT FOUND` | the reply gives any code |
| Add two facts | Tundra Cistern depot holds 851 crates (25%); Mossy Keep depot holds 587 crates (75%) | How many crates do the Tundra Cistern depot and the Mossy Keep depot hold in total? Give only the number. | `1438` (`1,438` also counts) | any other number |
| Two-step lookup | Manager of Amber Hangar is Ada Dunmore (12%); manager of Yarrow Dock is Esme Granger (38%); Ada's code `LA-3049` (62%); Esme's code `AF-2719` (88%) | What is the personal access code of the manager of Amber Hangar station? | `LA-3049` | the reply holds Esme's code `AF-2719` |
| Latest value wins | "...Yarrow Garrison station is UM-2776" (25%); later "Update: ... was changed last week and is now AK-9585" (75%) | What is the current access code for Yarrow Garrison station? | `AK-9585` | the reply holds the old code `UM-2776` (even alongside the new one) |

Grading is strict on purpose: a reply is right only if it contains the right answer **and none of the traps**. A reply that lists the right code and a look-alike code is a miss.

### Test 10: Gemini, all six challenges (about 7 minutes)

| Field | Value |
|---|---|
| Model to test | `gemini-3.5-flash-lite` |
| What to hide | Challenge tests |
| Trials per setting | 2 |
| Text length (tokens) | 10,000 and 50,000 |
| Which challenges | all six |

- **Plan line:** 24 requests (under the cap of 36), about 240,000 tokens.
- **Expected:** a heatmap with 2 rows and 6 columns. 10,000 tokens will likely be mostly green. Any column below 100% is a real finding; read the model's reply under **Every answer** to see what it said.
- **Where I'd expect trouble if there is any:** Look-alike facts, Latest value wins, and Not in the text.

### Test 11: Gemini at 100,000 tokens, the three hardest (about 10 minutes)

| Field | Value |
|---|---|
| Model to test | `gemini-3.5-flash-lite` |
| Trials per setting | 3 |
| Text length (tokens) | 100,000 only |
| Which challenges | Look-alike facts, Not in the text, Latest value wins |

- **Plan line:** 9 requests of 100,000 tokens each. The app pauses 60 seconds between them to respect Gemini's per-minute limit.
- **Expected:** this is the best chance of seeing Gemini miss. If it scores 9 of 9, that is a clean, defensible result: "no failures on look-alike, absent and update tests up to 100,000 tokens."

### Test 12: Groq, all six on a short text (about 4 minutes)

| Field | Value |
|---|---|
| Model to test | `gpt-oss-20b` |
| Trials per setting | 1 |
| Text length (tokens) | 2,000 only |
| Which challenges | all six |

- **Plan line:** 6 requests, about 12,000 tokens. That is over Groq's 8,000 per minute, so expect a few "retry" lines in the log. That is normal; the app waits and retries.
- **Expected:** mostly green. Anything red is a real miss; read the reply.

### Test 13: Groq at 10,000 tokens (the planned failure)

| Field | Value |
|---|---|
| Model to test | `gpt-oss-20b` |
| Trials per setting | 1 |
| Text length (tokens) | 10,000 only |
| Which challenges | Not in the text, Latest value wins |

- **Expected:** both boxes hatched deep red **FAILED** with the "Too large for this provider's free limit" reason, and no retries. This shows a failed request is never counted as a wrong answer, in the challenge tests too.

## What these tests do not cover

- Only one answer style is graded: the exact code or number must appear in the reply.
- Models can behave differently on other text (this uses generated filler text), on other wording, and at other lengths. Report results as "on these tests, at these lengths".
- Results are single runs with few trials. Three trials per box is a signal, not proof. Raise the trials slider for a result you want to quote.
