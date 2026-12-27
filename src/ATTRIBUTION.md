# Attribution

## Background text from Wikipedia

The long background texts in `data/sources/` that start with `wiki_` are taken from English Wikipedia and are used here as filler text in which the app hides its made-up facts.

| Article | Source | Authors | File |
| --- | --- | --- | --- |
| Ancient Egypt | [Ancient Egypt](https://en.wikipedia.org/wiki/Ancient_Egypt) | [authors](https://en.wikipedia.org/w/index.php?title=Ancient_Egypt&action=history) | `data/sources/wiki_Ancient_Egypt.txt` |
| Climate change | [Climate change](https://en.wikipedia.org/wiki/Climate_change) | [authors](https://en.wikipedia.org/w/index.php?title=Climate_change&action=history) | `data/sources/wiki_Climate_change.txt` |
| Cold War | [Cold War](https://en.wikipedia.org/wiki/Cold_War) | [authors](https://en.wikipedia.org/w/index.php?title=Cold_War&action=history) | `data/sources/wiki_Cold_War.txt` |
| Evolution | [Evolution](https://en.wikipedia.org/wiki/Evolution) | [authors](https://en.wikipedia.org/w/index.php?title=Evolution&action=history) | `data/sources/wiki_Evolution.txt` |
| French Revolution | [French Revolution](https://en.wikipedia.org/wiki/French_Revolution) | [authors](https://en.wikipedia.org/w/index.php?title=French_Revolution&action=history) | `data/sources/wiki_French_Revolution.txt` |
| Great Depression | [Great Depression](https://en.wikipedia.org/wiki/Great_Depression) | [authors](https://en.wikipedia.org/w/index.php?title=Great_Depression&action=history) | `data/sources/wiki_Great_Depression.txt` |
| History of India | [History of India](https://en.wikipedia.org/wiki/History_of_India) | [authors](https://en.wikipedia.org/w/index.php?title=History_of_India&action=history) | `data/sources/wiki_History_of_India.txt` |
| Human evolution | [Human evolution](https://en.wikipedia.org/wiki/Human_evolution) | [authors](https://en.wikipedia.org/w/index.php?title=Human_evolution&action=history) | `data/sources/wiki_Human_evolution.txt` |
| World War II | [World War II](https://en.wikipedia.org/wiki/World_War_II) | [authors](https://en.wikipedia.org/w/index.php?title=World_War_II&action=history) | `data/sources/wiki_World_War_II.txt` |

- **Licence:** [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/). The authors of each article are listed on its history page (the "authors" links above).
- **Retrieved:** 2026. The text reflects each article as it was on the day it was downloaded.
- **Changes made:** the text was saved as plain text (links, images, tables and references removed), and the section markup was left in. For a test, a text is cut to the chosen length, several articles are joined and shuffled in a fixed order (seed 42), and invented sentences (made-up facts and codes) are inserted at chosen positions. These invented sentences are **not** from Wikipedia and are not true.
- **Share-alike:** the adapted background text is shared under the same licence, CC BY-SA 4.0. This licence applies to this text only. The program code in this repository is covered by the licence stated in the README.
- This project is not affiliated with or endorsed by Wikipedia, the Wikimedia Foundation or the article authors.

## Other background texts

The files `01_coral_reefs.txt` to `08_ancient_libraries.txt` in `data/sources/` are short original texts written for this project. No attribution is needed for them.

## Third-party software

Streamlit, OpenAI and Anthropic Python SDKs, tiktoken, matplotlib, pandas, numpy and python-dotenv are used under their own open-source licences. Model outputs come from the providers the visitor chooses (Google Gemini, Groq, and others), using the visitor's own API key.
