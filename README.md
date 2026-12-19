# ReflectWell

**Offline AI community-resource navigator.**

ReflectWell turns a short first-person statement — for example, *"I can't afford groceries this week and I feel anxious"* — into a matched set of community-support categories, using a from-scratch TF-IDF + Multinomial Naive Bayes text classifier trained on a bundled labelled corpus. The engine runs multi-turn clarification dialogues: low-confidence or ambiguous statements are sent to a clarification question instead of a hard guess, empty input is refused, and sessions keep a conversation history. The package runs fully offline with the Python standard library; no API keys, downloads, or third-party ML packages are required.

- **Public repository:** https://github.com/Qiushuo-Geng/reflectwell
- **Demo video (public, ≤3 min):** https://youtu.be/g1ts7ILxVRA (83.04 s, 1280×720, H.264)
- **Judge evidence map:** [`docs/RUBRIC_EVIDENCE.md`](docs/RUBRIC_EVIDENCE.md) — five official dimensions, evidence files, reproducing commands, real recorded results, and matching submission copy.

## Reviewer navigation

| You are looking for | Go to |
|---|---|
| What problem this solves | [Problem](#problem) |
| What the product does | [Features](#features) |
| 30-second local run | [Quick start](#quick-start) |
| Test / held-out / CV / per-category / confusion-matrix evidence | [Evidence table](#evidence-table) |
| Architecture and classifier pipeline | [How the classifier works](#how-the-classifier-works) |
| Limits, "what it is not", and disclaimers | [Limits and disclaimer](#limits-and-disclaimer) |
| AI use disclosure and open-source notes | [AI use disclosure & open source](#ai-use-disclosure--open-source) |
| Reproduce everything from scratch | [Reproduce from scratch](#reproduce-from-scratch) |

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

Requirements: Python 3.11 or newer (the bundled suite was last run on Python 3.12). No `pip install` step is needed; the package uses only the standard library.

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

# 5. One-command verification: unit tests + evaluation report (exit 0 on success)
bash scripts/verify.sh

# 6. Run the test suite verbosely
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

Convenience scripts:

```bash
bash scripts/run_demo.sh    # CLI sample statements
bash scripts/run_chat.sh    # interactive dialogue
bash scripts/run_web.sh     # web demo on port 8000
bash scripts/run_eval.sh    # held-out evaluation report
bash scripts/run_tests.sh    # full test suite
bash scripts/verify.sh      # tests + evaluation report in one pass
```

## Evidence table

All figures below were reproduced locally on the bundled demo corpus; they are not real-world performance estimates. Transcripts are checked in under `screenshots/`.

| Evidence | File / command | Real recorded result |
|---|---|---|
| Unit tests | `tests/`; `PYTHONPATH=. python3 -m unittest discover -s tests -v`; transcript `screenshots/06-test-suite.txt`, `screenshots/07-verify-run.txt` | **31 tests, OK** |
| Held-out split | `PYTHONPATH=. python3 -m reflectwell evaluate`; report `screenshots/05-evaluation.json` | **21/24 correct, accuracy 0.875** |
| 5-fold cross-validation | `reflectwell/engine.py` (`_cross_validation`); same report | **mean 0.8667**; folds [0.9167, 0.875, 0.8333, 0.8333, 0.875]; total 120 |
| Per-category precision / recall | `screenshots/05-evaluation.json` → `per_category` | 4 evaluation statements per category; see report (e.g. food_aid 1.0/1.0, childcare 0.6667/0.5) |
| Confusion matrix | `screenshots/05-evaluation.json` → `confusion` | True label → predicted label counts; 3 errors on the held-out split |
| Sample classification | `assets/sample_result.json` | Food-aid match, confidence 0.7858, runner-up alternatives and sample listings |
| Sample dialogue | `assets/sample_dialogue.md`; `screenshots/04-clarify-dialogue.txt` | Vague statement → clarification options → follow-up commits to a category |
| Web / CLI captures | `screenshots/00..03-*.png`, `screenshots/01..03-*.txt` | Captured from the running offline code |
| Architecture | `assets/architecture.md`, `screenshots/architecture.svg` | Statement → tokenize → TF-IDF → Naive Bayes → gate → match or clarify |
| Demo video | https://youtu.be/g1ts7ILxVRA | 83.04 s recording of the real running code |
| Dimension-by-dimension map | `docs/RUBRIC_EVIDENCE.md` | Five rubric dimensions → evidence → commands → submission copy |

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
   PYTHONPATH=. python3 tools/export_screenshots.py
   ```
5. Run the evaluation and tests as above, or `bash scripts/verify.sh` for one pass.

## Project structure

```
repo/
├── reflectwell/
│   ├── __main__.py      # CLI entry point (classify / chat / evaluate / demo)
│   ├── nlp.py           # Tokenization, TF-IDF, Naive Bayes classifier
│   ├── categories.py     # Category labels, descriptions, clarification synonyms
│   ├── corpus.py        # Corpus loading and deterministic train/eval split
│   ├── resources.py      # Sample resource guide loading and validation
│   ├── engine.py        # Engine: train, evaluate, classify, dialogue sessions
│   └── webapp.py         # Offline stdlib HTTP demo
├── data/
│   ├── corpus.jsonl      # Bundled labelled training/eval records
│   └── resources.json  # Sample resource listings
├── tools/
│   ├── build_corpus.py   # Regenerates data/corpus.jsonl and resources.json
│   ├── export_assets.py  # Exports assets/sample_result.json and sample_dialogue.md
│   └── export_screenshots.py  # Refreshes screenshots/ terminal evidence
├── scripts/              # Run / test / verify / demo shell scripts
├── docs/                 # Judge evidence map (RUBRIC_EVIDENCE.md)
├── assets/               # Bundled sample outputs and architecture notes
├── screenshots/          # Browser captures and refreshed terminal records
├── prompts/README.md     # Decision-policy location map (no LLM prompts used)
├── tests/                # Unit tests (unittest, stdlib)
├── README.md
├── requirements.txt      # Intentionally empty: stdlib only
└── LICENSE               # MIT
```

## Data and evaluation

- The bundled corpus holds 120 labelled first-person statements across six categories (20 per category; see `tools/build_corpus.py`).
- The split is index-based: every fifth record is held out for evaluation, so tests and demos always use the same partition without a random seed.
- Current held-out accuracy: **21/24 (87.5%)** on this bundled corpus; a deterministic 5-fold cross-validation over the whole corpus gives a mean of **0.8667** (fold accuracies in `assets/sample_result.json` and `screenshots/05-evaluation.json`). Both figures reflect fit on a small demo dataset only; real-world performance needs a larger corpus, error analysis, and fairness checks.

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

ReflectWell is an **offline demonstration prototype** and a **referral support tool, not medical, legal, or financial advice**. It does **not** guarantee a correct referral: the model may misclassify, and uncertain cases should be escalated to a human navigator or a verified local directory rather than relied on directly.

- **Placeholder listings.** The sample name/phone/description entries in `data/resources.json` are placeholders that have not been field-verified; they must be replaced with verified local services (current availability, eligibility, opening hours) before any real-world use.
- **Rule-based and statistical, not an LLM.** The running application calls no large language model, hosted AI API, or third-party ML package. Its learned component is the TF-IDF + Naive Bayes classifier; the clarification and refusal decisions are explicit rules in code.
- **Small labelled corpus.** The evaluation rests on 120 labelled statements (20 per category; 4 per category in the held-out split). Per-category precision/recall fluctuate with such small support; the 21/24 and 0.8667 figures are demo-corpus results, not real-world estimates.
- **English-only short statements.** The model works best on short, direct English statements; it cannot reliably handle longer narratives, negation, sarcasm, or multilingual input.
- **Gate thresholds are demo-scale.** The confidence gate (`MIN_CONFIDENCE = 0.45`) and top-1/top-2 margin gate (`MIN_MARGIN = 0.12`) were tuned on the bundled 120-statement demo corpus; they have not been validated on real-world traffic. The clarification dialogue is a single-turn state machine, not a human agent.
- **Session memory.** Sessions are kept in memory only and are wiped on restart; there is no account system, persistence, or external database.
- **Offline by design.** No personal data leaves the machine; equally, there is no remote directory sync, availability check, or online fallback.
- In an emergency, contact local emergency services.

## What it is not

- **Not medical, legal, or financial advice.** It refers people to a category of support; it does not diagnose, adjudicate benefits, or give legal/financial direction.
- **Not a verified live directory.** The resource listings are sample placeholders; availability and eligibility must be confirmed with local services before real use.
- **Not a hosted LLM or agent service.** The classifier runs from scratch on the standard library; no external AI API is called, and session data stays in memory.
- **Not a multilingual or long-document system.** It works best on short, direct English statements; negation, sarcasm, and complex sentences are not reliably handled.

## AI use disclosure & open source

- **Runtime AI component:** the only learned component is the from-scratch TF-IDF + Multinomial Naive Bayes classifier trained on the bundled labelled corpus. No external LLM, hosted inference API, model weights, or third-party ML framework is called at any point.
- **Development assistance:** an AI programming assistant was used during development to draft and refactor code, tests, and documentation; every suggested change was reviewed and edited by the maintainer before committing. The competition rules allow AI programming tools; judges assess the project's own AI/ML use separately, which is the classifier described above.
- **Dependencies:** Python standard library only (`re`, `math`, `json`, `argparse`, `uuid`, `http.server`, `unittest`, and stdlib collections); `requirements.txt` is intentionally empty.
- **Data privacy:** the bundled corpus contains synthetic first-person statements and no real personal information; sample phone numbers are `555-01xx` placeholders.
- **License:** MIT — see `LICENSE`.

## Project materials

| Material | Location | Notes |
|---|---|---|
| Application code | `reflectwell/` | CLI, engine, NLP, categories, resources, offline stdlib web demo |
| Test suite | `tests/` | 31 unittest cases (tokenization, classification, gating, evaluation, dialogue, resources, web smoke paths) |
| Bundled data | `data/corpus.jsonl`, `data/resources.json` | 120 labelled synthetic statements (6 categories × 20); 2 placeholder listings per category |
| Screenshots & evidence | `screenshots/` | Web/CLI captures, evaluation JSON, test-suite transcript, verify transcript, architecture SVG |
| Sample assets | `assets/` | Sample classification result, dialogue transcript, architecture notes |
| Reproducibility tooling | `tools/`, `scripts/` | Corpus/asset regeneration scripts, run/test/verify shell scripts |
| Judge evidence map | `docs/RUBRIC_EVIDENCE.md` | Five dimensions → evidence → commands → results → submission copy |
| Demo video (public) | https://youtu.be/g1ts7ILxVRA | 83.04 s recording of the real running code; local backup `../demo_video/reflectwell_demo.mp4` |
| Git history backup | `../git_bundle/reflectwell.bundle` | Full repository history bundle; restore with `git clone <bundle>` |
| Documentation | `README.md`, `prompts/`, `LICENSE` | Reproducibility notes, decision-policy map, MIT license |

## License

MIT — see `LICENSE`.
