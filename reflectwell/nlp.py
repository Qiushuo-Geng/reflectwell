"""From-scratch TF-IDF vectorization + Multinomial Naive Bayes classifier.

No third-party ML libraries are used: the classifier is implemented
directly so the project is transparent and runs offline.
"""

import math
import re
from collections import Counter, defaultdict

# Minimal English stopword list; short generic words carry little signal
# for resource matching.
STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "then", "than", "that",
    "this", "these", "those", "i", "me", "my", "we", "our", "you", "your",
    "he", "him", "his", "she", "her", "it", "its", "they", "them", "their",
    "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "do", "does", "did", "will", "would", "could", "should", "may", "might",
    "must", "can", "of", "in", "on", "at", "to", "for", "with", "from",
    "by", "as", "into", "about", "between", "during", "before", "after",
    "above", "below", "up", "down", "out", "off", "over", "under", "again",
    "further", "once", "here", "there", "when", "where", "why", "how",
    "all", "any", "both", "each", "few", "more", "most", "other", "some",
    "such", "no", "nor", "not", "only", "own", "same", "so", "too", "very",
    "just", "because", "while", "which", "who", "whom", "what",
}

# Generic, low-discrimination words that appear across many resource
# categories (e.g. "need", "emergency", "family"). They are removed so
# that category-anchoring nouns drive the matching instead.
GENERIC_STOPWORDS = {
    "need", "emergency", "help", "family", "month", "work", "days", "free",
    "affordable", "option", "program", "service", "support", "today",
    "please", "near", "cannot", "pay", "going", "get", "got", "really",
    "something", "anything", "thing", "way", "put", "look", "looking",
    "want", "know", "think", "feel", "feels", "where", "who", "many",
    "much", "every", "next", "still", "back", "home", "household",
}

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Lowercase, split on non-alphanumerics, drop stopwords and 1-char tokens.

    Non-string input (None, numbers, ...) is treated as an empty statement.
    """
    if not isinstance(text, str):
        text = ""
    tokens = _TOKEN_RE.findall(text.lower())
    return [
        t for t in tokens
        if t not in STOPWORDS and t not in GENERIC_STOPWORDS and len(t) > 1
    ]


class NaiveBayesClassifier:
    """TF-IDF weighted Multinomial Naive Bayes over categorical labels."""

    def __init__(self) -> None:
        self.classes: list[str] = []
        self.prior: dict[str, float] = {}
        self.class_total: dict[str, float] = {}
        self.token_class_weight: dict[str, Counter] = {}
        self.idf: dict[str, float] = {}
        self.vocab: set[str] = set()

    def fit(self, docs: list[tuple[str, str]]) -> None:
        """Train on a list of ``(text, label)`` pairs."""
        n = len(docs)
        document_frequency: Counter = Counter()
        class_doc_count: Counter = Counter()
        tokenized: list[list[str]] = []

        for text, label in docs:
            tokens = tokenize(text)
            tokenized.append(tokens)
            class_doc_count[label] += 1
            for token in set(tokens):
                document_frequency[token] += 1

        self.idf = {
            token: math.log((n + 1) / (df + 1)) + 1.0
            for token, df in document_frequency.items()
        }
        self.vocab = set(self.idf)

        class_token_weight: defaultdict[str, Counter] = defaultdict(Counter)
        for (_, label), tokens in zip(docs, tokenized):
            tf = Counter(tokens)
            length = max(len(tokens), 1)
            for token, count in tf.items():
                weight = (count / length) * self.idf[token]
                class_token_weight[label][token] += weight

        self.classes = sorted(class_doc_count)
        for cls in self.classes:
            self.prior[cls] = math.log(class_doc_count[cls] / n)
            self.class_total[cls] = sum(class_token_weight[cls].values())
            self.token_class_weight[cls] = class_token_weight[cls]

    def _raw_scores(self, tokens: list[str]) -> dict[str, float]:
        scores: dict[str, float] = {}
        vocab_size = len(self.vocab)
        query_length = max(len(tokens), 1)
        for cls in self.classes:
            score = self.prior[cls]
            total = self.class_total[cls]
            for token in tokens:
                if token not in self.vocab:
                    continue
                token_weight = (1 / query_length) * self.idf[token]
                likelihood = math.log(
                    (self.token_class_weight[cls][token] + 1.0) / (total + vocab_size)
                )
                score += token_weight * likelihood
            scores[cls] = score
        return scores

    def predict(self, text: str) -> dict:
        """Return predicted label, softmax confidence, and ranked alternatives."""
        tokens = tokenize(text)
        raw = self._raw_scores(tokens)
        max_raw = max(raw.values())
        exps = {cls: math.exp(value - max_raw) for cls, value in raw.items()}
        total = sum(exps.values())
        confidence = {cls: round(exps[cls] / total, 4) for cls in exps}

        label = max(confidence, key=confidence.get)
        alternatives = sorted(
            (
                {"label": cls, "confidence": score}
                for cls, score in confidence.items()
                if cls != label
            ),
            key=lambda item: item["confidence"],
            reverse=True,
        )
        return {
            "label": label,
            "confidence": confidence[label],
            "alternatives": alternatives,
        }
