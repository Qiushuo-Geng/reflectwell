# Demo narration and subtitle copy (ReflectWell)

> Purpose: English voice-over and on-screen subtitles for the ≤3-minute demo
> video. These lines are presentation copy only. The running product does not
> generate natural language; classification and gating come from deterministic
> rules and the from-scratch TF-IDF + Naive Bayes classifier.
> Shot order matches the root `演示视频脚本.md` table.

## Shot 1 — Opening (0:00–0:15)

**On-screen title:**
- ReflectWell — Offline AI Community-Resource Navigator
- ForgeHacks · AI for Social Good track

**Narration:**
"Hi, we built ReflectWell, an offline AI navigator that matches a person's
everyday description of their situation to the right community support category
— food aid, mental health, housing, elder care, childcare, or utility relief."

## Shot 2 — Problem and users (0:15–0:50)

**Subtitles:**
- People in hardship often don't know which service to contact.
- Directories are organized by institution, not by everyday language.
- Many tools rely on paid cloud APIs; we built for offline, privacy-sensitive settings.

**Narration:**
"Someone who can't afford groceries may also be anxious and sleep-deprived, but
food aid, counseling, and housing help live in separate directories. Volunteers
and individuals need a fast first step to narrow the right category, before a
human confirms the referral locally. ReflectWell works without an internet
connection and without sending personal data anywhere."

## Shot 3 — AI approach (0:50–1:15)

**Subtitles (flow):**
- statement → tokenize → TF-IDF → Naive Bayes → category + confidence + alternatives
- Uncertain? clarify with options; empty input → refuse

**Narration:**
"The classifier is implemented from scratch on the Python standard library: we
tokenize the statement, weight terms with TF-IDF, and rank categories with a
Multinomial Naive Bayes model trained on a bundled labelled corpus. Each
prediction returns a confidence score and runner-up categories. If the match
is uncertain, ReflectWell asks a clarifying question instead of guessing, and
empty input is refused."

## Shot 4 — Live demo (1:15–2:20)

**Subtitles:**
- Clear groceries statement → food aid, confidence and alternatives shown.
- Vague statement → clarification options; follow-up commits to a category.
- Housing and elder-care statements route to their categories.
- Held-out split: 21/24 (87.5%); 5-fold CV mean 0.867 on the bundled demo corpus.

**Narration:**
"A clear groceries statement routes to food aid. In the chat, a vague reply
triggers a clarification with options; once the person adds details about
groceries, the match commits to food aid. A housing statement routes to relief,
and an elder-care request matches the senior care category. The local web demo
shows the same result in a browser. On our held-out split, the model scores 21
out of 24 on this bundled demo corpus, with a five-fold cross-validation mean of
0.867; we treat that as a starting point, not a real-world guarantee."

## Shot 5 — Tests and AI basis (2:20–2:45)

**Subtitles:**
- 31 passing unit tests.
- Trained text classifier; no hosted LLM or external API called.

**Narration:**
"Thirty-one unit tests cover tokenization, class separation, confidence range,
held-out accuracy, cross-validation, per-category precision/recall and the
confusion matrix, clarification and refusal, dialogue sessions, and the resource
guide. The AI is a trained text classifier — not a wrapper around a hosted LLM —
and no external API is called at any point."

## Shot 6 — Impact, limits, next steps (2:45–3:00)

**Subtitles:**
- Faster first step toward the right community service.
- Sample listings are placeholders; verify local services.
- Next: larger multilingual corpus, verified directory, low-confidence handoff.

**Narration:**
"ReflectWell helps direct limited volunteer time toward the right kind of
support. It's a referral tool, not medical, legal, or financial advice, and the
sample listings need field verification. Next, we want a larger multilingual
corpus, a verified local resource directory, and a clear handoff to a human
navigator when confidence is low. Thanks for watching."
