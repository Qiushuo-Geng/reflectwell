# ReflectWell

**Offline AI community-resource navigator.**

ReflectWell turns a short first-person statement — for example, *"I can't afford groceries this week and I feel anxious"* — into a matched set of community-support categories, using a from-scratch TF-IDF + Multinomial Naive Bayes text classifier trained on a bundled labelled corpus. The engine runs multi-turn clarification dialogues: low-confidence or ambiguous statements are sent to a clarification question instead of a hard guess, empty input is refused, and sessions keep a conversation history. The package runs fully offline with the Python standard library; no API keys, downloads, or third-party ML packages are required.

## Problem

People facing hardship often do not know which service to contact: food aid, mental health support, housing relief, elder care, childcare, and utility assistance live in separate directories, and people describe their situation in everyday language rather than service names. ReflectWell provides a first-pass matching tool that narrows the likely category before a human or local directory confirms the referral.

## Features

- **From-scratch text classifier** — TF-IDF weighting plus Multinomial Naive Bayes, implemented directly on the standard library.
- **Six support categories** — food aid, mental health, housing relief, elder care, childcare, utility relief.
- **Confidence + alternatives** — each prediction includes a softmax confidence score, a margin over the runner-up, and a ranked list of alternatives.
- **Clarification & refusal** — below a confidence gate or a small top-1/top-2 margin the app asks a clarifying question and offers candidate categories; empty or token-free input is refused instead of guessing.
- **Multi-turn dialogue** — sessions persist in memory; a follow-up can pick a candidate category or add more detail, and the history is rendered in the web UI.
- **Bundled sample resource guide** — each category ships with sample listings (name, phone, description) that must be replaced with verified local services before real use.
- **Three interfaces** — an interactive `chat`, a single-shot CLI `classify`, and an offline stdlib web demo with no external CDN, fonts, or APIs.
- **Deterministic evaluation split** — 20% of the corpus is held out for evaluation; 31 unit tests cover tokenization, classification, held-out accuracy, cross-validation, per-category precision/recall and the confusion matrix, resources, dialogue sessions, and web smoke paths.

## Quick start

Requirements: Python 3.11 or newer. No `pip install` step is needed.

```bash
# From the repo/ directory

# 1. Classify a statement from the command line
PYTHONPATH=. python3 -m reflectwell classify "I can't afford groceries this week and the fridge is empty"

# 2. Interactive multi-turn dialogue in the terminal
PYTHONPATH=. python3 -m reflectwell chat

# 3. Start the local web demo
PYTHONPATH=. python3 -m reflectwell demo --port 8000

# 4. Run the held-out evaluation split
PYTHONPATH=. python3 -m reflectwell evaluate

# 5. Run the test suite
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

Convenience scripts:

```bash
bash scripts/run_demo.sh    # CLI sample statements
bash scripts/run_chat.sh    # interactive dialogue
bash scripts/run_web.sh     # web demo on port 8000
bash scripts/run_eval.sh    # held-out evaluation report
bash scripts/run_tests.sh    # full test suite
```

## Reproduce from scratch

1. Ensure Python 3.11+ is available (`python3 --version`).
2. Clone / copy this `repo/` folder; no virtualenv or package install is required.
3. Regenerate the bundled data (optional, the checked-in files are already present):
   ```bash
   PYTHONPATH=. python3 tools/build_corpus.py
   ```
4. Regenerate the bundled sample outputs:
   ```bash
   PYTHONPATH=. python3 tools/export_assets.py
   ```
5. Run the evaluation and tests as above.

## Project structure

```
repo/
├── reflectwell/
│   ├── __main__.py      # CLI entry point (classify / chat / evaluate / demo)
│   ├── nlp.py           # Tokenization, TF-IDF, Naive Bayes classifier
│   ├── categories.py     # Category labels, descriptions, clarification synonyms
│   ├── corpus.py         # Corpus loading and deterministic train/eval split
│   ├── resources.py      # Sample resource guide loading and validation
│   ├── engine.py         # Engine: train, evaluate, classify, dialogue sessions
│   └── webapp.py         # Offline stdlib HTTP demo
├── data/
│   ├── corpus.jsonl      # Bundled labelled training/eval records
│   └── resources.json    # Sample resource listings
├── tools/
│   ├── build_corpus.py   # Regenerates data/corpus.jsonl and resources.json
│   └── export_assets.py  # Exports assets/sample_result.json and sample_dialogue.md
├── assets/               # Bundled sample outputs and architecture diagram
├── screenshots/          # Browser captures and refreshed terminal records
├── scripts/              # Run / test / demo shell scripts (executable)
├── prompts/README.md     # Decision-policy location map (no LLM prompts used)
├── tests/                # Unit tests (unittest, stdlib)
├── README.md
├── requirements.txt      # Intentionally empty: stdlib only
└── LICENSE               # MIT
```

## Data and evaluation

- The bundled corpus holds 120 labelled first-person statements across six categories (see `tools/build_corpus.py`).
- The split is index-based: every fifth record is held out for evaluation, so tests and demos always use the same partition without a random seed.
- Current held-out accuracy: **21/24 (87.5%)** on this bundled corpus; a deterministic 5-fold cross-validation over the whole corpus gives a mean of **0.867** (fold accuracies in `assets/sample_result.json`). Both figures reflect fit on a small demo dataset only; real-world performance needs a larger corpus, error analysis, and fairness checks.

## How the classifier works

1. **Tokenize:** lowercase, split on non-alphanumerics, remove stopwords and low-discrimination generic terms (e.g. "need", "emergency", "family").
2. **TF-IDF:** term frequency weighted by inverse document frequency estimated from the training corpus.
3. **Naive Bayes:** class-conditional token weights with Laplace smoothing; class priors from training counts.
4. **Predict:** rank classes by log-score, convert to softmax confidence, return the top label and ranked alternatives.
5. **Gate:** a prediction commits to a category only when confidence ≥ `MIN_CONFIDENCE` (0.45) and the top-1/top-2 margin ≥ `MIN_MARGIN` (0.12); otherwise it enters clarification. Empty token lists are refused. Thresholds live in `reflectwell/engine.py`.

## Categories

| Key | Category |
|---|---|
| `food_aid` | Food banks, meals, groceries, pantry support |
| `mental_health` | Counseling, therapy, crisis and peer support |
| `housing_relief` | Shelter, eviction and rental assistance, transitional housing |
| `elder_care` | In-home senior care, respite, caregiver support |
| `childcare` | Daycare, after-school care, nursery and playgroups |
| `utility_relief` | Energy, water, gas, internet and phone bill assistance |

## Limits and disclaimer

ReflectWell is a **referral support tool, not medical, legal, or financial advice**. The sample listings are placeholders; verify current availability and eligibility with local services before any real-world use. The current model is English-only and works best on short, direct statements. Sessions are kept in memory only and are wiped on restart. In an emergency, contact local emergency services.

## License

MIT — see `LICENSE`.
