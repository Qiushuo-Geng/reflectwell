# RUBRIC_EVIDENCE.md — Judge evidence map (ReflectWell · ForgeHacks December 2026)

This file maps the five official, equally weighted judging dimensions to the
actual evidence in this repository, the commands that reproduce it, the real
recorded result, and the matching Devpost submission copy. Every number below
comes from a local run on the bundled demo corpus; see the honest limits in
[`README.md`](../README.md#limits-and-disclaimer) and the "What it is not"
section of the submission draft.

## Reproduction

Run from the repo root (Python 3.11+, standard library only; no network access):

```bash
# One command: unit tests + evaluation report, exit code 0 on success
bash scripts/verify.sh

# Equivalent individual commands
PYTHONPATH=. python3 -m unittest discover -s tests -v
PYTHONPATH=. python3 -m reflectwell evaluate
```

## Verified run record

- Date: 2026-12-20 (Beijing time); Python 3.12.11; Linux.
- Full transcript: [`screenshots/07-verify-run.txt`](../screenshots/07-verify-run.txt)
- Machine-readable evaluation report: [`screenshots/05-evaluation.json`](../screenshots/05-evaluation.json)
- Earlier test-suite transcript: [`screenshots/06-test-suite.txt`](../screenshots/06-test-suite.txt)

Headline figures (bundled 120-statement demo corpus only; not a real-world
performance estimate):

| Signal | Result |
|---|---|
| Unit tests | **31 tests, OK** |
| Held-out split | **21/24 correct, accuracy 0.875** |
| 5-fold cross-validation | **mean 0.8667**; folds [0.9167, 0.875, 0.8333, 0.8333, 0.875]; total 120 |
| Per-category precision / recall | see report below; evaluation support is 4 statements per category |

Per-category metrics (true label → predicted count):

| Category | Support | Predicted as | Correct | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| `food_aid` | 4 | 4 | 4 | 1.0 | 1.0 |
| `mental_health` | 4 | 3 | 3 | 1.0 | 0.75 |
| `housing_relief` | 4 | 4 | 4 | 1.0 | 1.0 |
| `elder_care` | 4 | 5 | 4 | 0.8 | 1.0 |
| `childcare` | 4 | 3 | 2 | 0.6667 | 0.5 |
| `utility_relief` | 4 | 5 | 4 | 0.8 | 1.0 |

Confusion matrix:

| True label | Predicted labels (count) |
|---|---|
| `food_aid` | food_aid: 4 |
| `mental_health` | mental_health: 3, childcare: 1 |
| `housing_relief` | housing_relief: 4 |
| `elder_care` | elder_care: 4 |
| `childcare` | childcare: 2, utility_relief: 1, elder_care: 1 |
| `utility_relief` | utility_relief: 4 |

## Dimension-by-dimension evidence

### 1. Real-World Impact & Relevance

**Official criterion:** How clearly the project addresses a genuine problem;
potential for actual use or meaningful benefit to users and communities; fit
with the chosen track (AI for Social Good).

| Evidence | Location / command | Real result |
|---|---|---|
| Problem statement and target users | `submission.md` → *Inspiration*, *Who it is for*; field table §3 | Hardship individuals/families, caregivers, community volunteers/navigators; six support categories covered |
| Six-category community resource guide | `data/resources.json`, `reflectwell/resources.py` | 2 placeholder listings per category; validated required fields by `tests/test_resources.py` |
| Offline, privacy-first design | `reflectwell/webapp.py`, `reflectwell/engine.py`; README *Limits* | No external CDN/API/network call; sessions in memory only; listings clearly marked placeholders |
| Track fit | This project enters **AI for Social Good** | See track rationale below |

**Matching Devpost copy:** `submission.md` → *Inspiration*, *Who it is for*,
*Real-world impact* (field table §5); README → *Problem*.

**Honest weak spots:** listings are unverified placeholders; no real community
pilot; evaluation reflects only the small demo corpus; no multilingual or
accessibility coverage yet.

**Track rationale (why AI for Social Good, not the other three):**

- **AI for Social Good** — the project matches people facing hardship to food,
  mental health, housing, elder care, childcare, and utility support; the
  target population and benefit are community/social-welfare oriented. This is
  the closest fit.
- **AI + Education** — no tutoring, learning, classroom, or teacher-workflow
  purpose; the navigator does not teach or assess learners.
- **AI + Cybersecurity** — no fraud/phishing detection, threat defense, or
  security tooling; privacy is a design side effect, not a security product.
- **Open Innovation** — reserved for AI applications that do not fit the other
  tracks; ReflectWell's social-good purpose is specific enough to stay in the
  dedicated track.

### 2. Technical Implementation & AI Use

**Official criterion:** Quality of the AI/ML components, technical depth,
correctness, and thoughtful integration of AI (not just a wrapper).

| Evidence | Location / command | Real result |
|---|---|---|
| From-scratch TF-IDF + Multinomial Naive Bayes | `reflectwell/nlp.py` | Tokenization, TF-IDF weighting, Laplace smoothing, class priors, softmax confidence, ranked alternatives; no third-party ML package |
| Gating and dialogue rules | `reflectwell/engine.py` | Commit only when confidence ≥ 0.45 and top-1/top-2 margin ≥ 0.12; otherwise clarify; empty token list refused; in-memory sessions |
| Test suite | `tests/`; `bash scripts/verify.sh` | **31 tests OK**: tokenization, class separation, confidence range, held-out accuracy, 5-fold CV, per-category metrics, confusion matrix, resources, dialogue sessions, web smoke paths |
| Held-out evaluation | `PYTHONPATH=. python3 -m reflectwell evaluate`; `screenshots/05-evaluation.json` | **21/24 = 0.875**; per-category P/R and confusion matrix reported |
| Cross-validation | `reflectwell/engine.py` `_cross_validation` | Deterministic index-based 5-fold, **mean 0.8667** over 120 records |
| AI component disclosure | README → *AI use disclosure & open source*; `prompts/README.md` | The project's own AI is the trained classifier; no hosted LLM/API is called; an AI programming assistant was used during development (see disclosure) |

**Matching Devpost copy:** `submission.md` → *How we built it*, *Challenges we
ran into*, *Built with*; field table §4, §13.

**Honest weak spots:** the model is a classic Naive Bayes classifier; no
pretrained model, hyperparameter tuning, benchmark, error-analysis write-up,
or real-service API integration; evaluation support is 4 statements per
category, so per-category P/R fluctuate.

### 3. Innovation & Creativity

**Official criterion:** Originality of the idea or approach; fresh combinations
of technology or novel application to the problem space.

| Evidence | Location / command | Real result |
|---|---|---|
| "Uncertainty → clarification" flow in a referral navigator | `reflectwell/engine.py` `start_session`/`continue_session`; `assets/sample_dialogue.md` | Low-confidence/close matches enter a clarification turn with candidate options instead of a hard guess; follow-up can pick a category or add detail |
| Explainable-by-construction design | `reflectwell/nlp.py`, `assets/architecture.md` | Every result carries confidence, margin, runner-up, and category description; no black-box score presented as a verdict |
| Offline-first social-good application | `README.md`, `prompts/README.md` | Standard-library-only, no model download or API key; positioned for low-bandwidth, privacy-sensitive settings |

**Matching Devpost copy:** `submission.md` → *What it does*, *Challenges we ran
into*; field table §8, §9.

**Honest weak spots:** TF-IDF + Naive Bayes + rule gating is a classic
combination; the dialogue is a single-turn state machine; no retrieval
augmentation, semantic similarity, multimodal, or multilingual input yet.

### 4. Execution & Completeness

**Official criterion:** Working demo, polish, usability, and how much was
actually shipped during the hackathon.

| Evidence | Location / command | Real result |
|---|---|---|
| Three interfaces | `reflectwell/__main__.py`, `reflectwell/webapp.py`; `scripts/run_*.sh` | CLI `classify`, interactive `chat`, offline stdlib web demo; web smoke paths covered by `tests/test_webapp.py` |
| Reproducibility tooling | `tools/build_corpus.py`, `tools/export_assets.py`, `tools/export_screenshots.py`, `scripts/` | Corpus/asset regeneration scripts; run/test/demo shell scripts; one-command `scripts/verify.sh` |
| Bundled data and sample outputs | `data/corpus.jsonl`, `assets/sample_result.json`, `assets/sample_dialogue.md` | 120 labelled statements (6 × 20); sample classification and dialogue transcript checked in |
| Licensing and documentation | `LICENSE`, `README.md`, `prompts/README.md`, `docs/` | MIT license; reproducibility notes; decision-policy location map; this evidence map |
| Demo video (public) | https://youtu.be/g1ts7ILxVRA | 83.04 s, 1280×720, H.264; recording of the real running code |

**Matching Devpost copy:** `submission.md` → *Accomplishments*, *Notes for
reviewers*; field table §10.

**Honest weak spots:** no public web deployment (Try-it-out left empty);
sessions are in memory only; no account system or persistence; screenshots are
local captures; mobile responsiveness is not tuned.

### 5. Presentation & Communication

**Official criterion:** Clarity of the video, README, and written description;
ability to explain the problem, solution, and impact simply.

| Evidence | Location | Real result |
|---|---|---|
| README navigation and evidence table | `README.md` | Problem, what it is, 30-second run, evidence links, limits, and disclosure in one document |
| Submission draft | `submission.md`; `提交字段表.md` | Covers problem/users, technical approach & AI use, real-world impact, and event-built scope |
| Video script and narration | `prompts/demo_narration.md`, `../演示视频脚本.md` | Shot-by-shot English narration aligned to CLI, clarification dialogue, web UI, evaluation, tests |
| Screenshots and architecture | `screenshots/` (4 web PNGs, CLI/eval/test text), `screenshots/architecture.svg`, `assets/architecture.md` | Captured from the running offline code |
| Honest framing | README *Limits and disclaimer*; submission *What it is not* | Placeholder listings, demo-scale evaluation, English-only short statements, and non-advice status are stated up front |

**Matching Devpost copy:** `submission.md` full structure; field table §2–§13.

**Honest weak spots:** the project-page gallery and online playback are
finalized at submission time; no hosted link to demo from the README; the
written depth is bounded by a student hackathon scope.

## Evidence inventory

| Artifact | Path |
|---|---|
| Source code | `reflectwell/` |
| Unit tests | `tests/` |
| Bundled corpus and resource guide | `data/corpus.jsonl`, `data/resources.json` |
| Evaluation report (JSON) | `screenshots/05-evaluation.json` |
| Test-suite transcript | `screenshots/06-test-suite.txt` |
| Round7 verify transcript | `screenshots/07-verify-run.txt` |
| Sample classification and dialogue | `assets/sample_result.json`, `assets/sample_dialogue.md` |
| Architecture notes and diagram | `assets/architecture.md`, `screenshots/architecture.svg` |
| Web/CLI captures | `screenshots/00..03-*.png`, `screenshots/01..04-*.txt` |
| One-command verification | `scripts/verify.sh`, `scripts/verify.py` |
| Demo video (public) | https://youtu.be/g1ts7ILxVRA |
| Public repository | https://github.com/Qiushuo-Geng/reflectwell |

## Sponsor prizes note

Named sponsor prizes (e.g. The Vixentio Prize, Best Use of Atomphon, The
Atomphon Prize, OxCode subscriptions for the top three) are **sponsor
awards**, not rubric dimensions; they do not change the five equal-weighted
judging criteria above.
