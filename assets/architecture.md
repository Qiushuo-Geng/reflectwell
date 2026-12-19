# ReflectWell — Architecture

```
first-person statement (e.g. "I can't afford groceries this week")
        │
        ▼
tokenize  (lowercase, stopwords + low-discrimination generic terms removed)
        │
        ▼
TF-IDF weighting  ──►  Multinomial Naive Bayes (Laplace smoothing, class priors)
        │
        ▼
predict: top label + softmax confidence + runner-up alternatives
        │
        ├── confidence ≥ 0.45  AND  top1/top2 margin ≥ 0.12
        │       └─► matched: return sample resource listings for the category
        │
        ├── otherwise
        │       └─► clarify: offer candidate categories; multi-turn session
        │           keeps the history; user picks an option or adds detail
        │
        └── no usable tokens
                └─► refused: ask the user for a little more detail

session history  ──►  CLI `classify` / CLI `chat` / offline stdlib web UI
resource guide   ──►  data/resources.json (sample listings, replace locally)
corpus           ──►  data/corpus.jsonl (120 labelled statements)
```

## Key design choices

- **No external AI/ML dependency.** The classifier is implemented from scratch on the Python standard library; no API keys, model downloads, or third-party packages.
- **Uncertainty is visible.** A low-confidence or close call enters clarification instead of being forced into a category; empty input is refused.
- **Explainable by construction.** Every result carries the confidence, the runner-up, and the category description; no black-box score is presented as a referral verdict.
- **Offline and private.** Sessions live in memory only; nothing is sent to an external service.
