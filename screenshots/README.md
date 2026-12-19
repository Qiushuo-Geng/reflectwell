# ReflectWell screenshots and captured evidence

These images are captured from the actual running code (Python 3.11+ standard
library only, offline). They back the Devpost project page under the
"Gallery / Screenshots" slot and the video script.

## Web demo (`python -m reflectwell demo --port 8149`)

| File | What it shows |
|---|---|
| `00-web-empty-state.png` | Initial web form before any statement is entered. |
| `01-web-matched-food-aid.png` | Clear statement matched to Food & groceries with 79% confidence, confidence bar, and sample resource cards. |
| `02-web-clarification.png` | Vague statement below the confidence/margin gate: the app asks a clarifying question and offers three candidate categories as buttons. |
| `03-web-matched-housing.png` | Housing statement matched to Housing & shelter with 98% confidence and sample shelter / rent-relief resources. |

## CLI and test evidence (plain text)

| File | Command that produced it |
|---|---|
| `01-cli-food-aid.txt` | `PYTHONPATH=. python3 -m reflectwell classify "I can't afford groceries this week and the fridge is empty"` |
| `02-cli-housing.txt` | `PYTHONPATH=. python3 -m reflectwell classify "Cannot pay rent this month and need shelter"` |
| `03-cli-elder-care.txt` | `PYTHONPATH=. python3 -m reflectwell classify "My elderly parent needs help with meals and daily chores"` |
| `04-clarify-dialogue.txt` | Engine session: vague statement -> clarification options -> follow-up that commits to a category. |
| `05-evaluation.json` | Held-out split report: 21/24 correct (87.5%) plus 5-fold cross-validation mean 0.8667 on the bundled demo corpus. |
| `06-test-suite.txt` | Full unittest run: 31 tests, OK. |
| `07-verify-run.txt` | One-command pass (`bash scripts/verify.sh`): 31 tests OK, held-out 21/24 (0.875), 5-fold CV mean 0.8667, per-category precision/recall and confusion matrix. |

## Architecture

`architecture.svg` shows the offline inference and dialogue flow:

statement -> tokenize -> TF-IDF -> Multinomial Naive Bayes -> confidence /
margin gate -> matched category + sample resources, or clarification with
candidate categories.

## Recapture

```bash
# From repo/
PYTHONPATH=. python3 -m reflectwell demo --port 8149 &
# Then open http://127.0.0.1:8149/ in a browser and take screenshots,
# or rerun the capture script used to generate these files.
```

All sample resource listings are placeholder entries and must be replaced with
verified local services before any real-world use.
