"""High-level ReflectWell engine: train, evaluate, classify, and run dialogue."""

import uuid

from .categories import CATEGORY_META, match_category_by_answer
from .corpus import load_corpus, split_train_eval
from .nlp import NaiveBayesClassifier, tokenize
from .resources import get_resources, load_resources

# Confidence gates below which the tool refuses to commit and asks for
# clarification instead of guessing.
MIN_CONFIDENCE = 0.45
MIN_MARGIN = 0.12
TOP_N_OPTIONS = 3

DISCLAIMER = (
    "ReflectWell is a referral support tool, not medical, legal, or "
    "financial advice. The listings shown are sample entries; verify "
    "current availability and eligibility with local services. In an "
    "emergency, contact local emergency services."
)

_MESSAGES = {
    "matched": "Here are resources that match your situation.",
    "clarify": "I'm not completely sure which kind of help fits best. Could you choose one of these?",
    "refused": "Please tell us a little more about what you are going through.",
}


class ReflectWellEngine:
    """Wraps the classifier, resource guide, evaluation split, and sessions."""

    def __init__(self) -> None:
        self.records = load_corpus()
        train, self.eval_set = split_train_eval(self.records)
        self.classifier = NaiveBayesClassifier()
        self.classifier.fit(train)
        self.guide = load_resources()
        self.sessions: dict[str, dict] = {}

    def _cross_validation(self, folds: int = 5) -> dict:
        """Deterministic index-based k-fold accuracy over the whole corpus."""
        n = len(self.records)
        fold_acc: list[float] = []
        for k in range(folds):
            test = [
                (record["text"], record["label"])
                for i, record in enumerate(self.records)
                if i % folds == k
            ]
            train = [
                (record["text"], record["label"])
                for i, record in enumerate(self.records)
                if i % folds != k
            ]
            clf = NaiveBayesClassifier()
            clf.fit(train)
            correct = sum(clf.predict(text)["label"] == label for text, label in test)
            fold_acc.append(round(correct / len(test), 4))
        return {
            "folds": fold_acc,
            "mean": round(sum(fold_acc) / len(fold_acc), 4),
            "total": n,
        }

    def evaluate(self) -> dict:
        """Score the held-out split and return accuracy details plus cross-validation."""
        correct = 0
        details: list[dict] = []
        for text, label in self.eval_set:
            prediction = self.classifier.predict(text)
            is_correct = prediction["label"] == label
            correct += int(is_correct)
            details.append(
                {
                    "text": text,
                    "label": label,
                    "predicted": prediction["label"],
                    "correct": is_correct,
                }
            )
        total = len(self.eval_set)
        return {
            "accuracy": round(correct / total, 4) if total else 0.0,
            "total": total,
            "correct": correct,
            "cross_validation": self._cross_validation(),
            "per_category": self._per_category_metrics(details),
            "confusion": self._confusion_matrix(details),
            "details": details,
        }

    @staticmethod
    def _confusion_matrix(details: list[dict]) -> dict[str, dict[str, int]]:
        """True label -> predicted label -> count, over the evaluation split."""
        confusion: dict[str, dict[str, int]] = {}
        for item in details:
            true = item["label"]
            pred = item["predicted"]
            confusion.setdefault(true, {})
            confusion[true][pred] = confusion[true].get(pred, 0) + 1
        return confusion

    @staticmethod
    def _per_category_metrics(details: list[dict]) -> dict[str, dict]:
        """Per-category support, precision, recall, and false-prediction counts."""
        labels = sorted({item["label"] for item in details})
        metrics: dict[str, dict] = {}
        for label in labels:
            true_pos = sum(
                1 for d in details if d["label"] == label and d["predicted"] == label
            )
            pred_pos = sum(1 for d in details if d["predicted"] == label)
            support = sum(1 for d in details if d["label"] == label)
            precision = round(true_pos / pred_pos, 4) if pred_pos else 0.0
            recall = round(true_pos / support, 4) if support else 0.0
            metrics[label] = {
                "support": support,
                "predicted_as": pred_pos,
                "correct": true_pos,
                "precision": precision,
                "recall": recall,
            }
        return metrics

    # ------------------------------------------------------------------
    # Single-shot classification

    def _options(self, prediction: dict) -> list[dict]:
        ranked = [
            {"label": prediction["label"], "confidence": prediction["confidence"]}
        ] + prediction["alternatives"]
        options = []
        for item in ranked[:TOP_N_OPTIONS]:
            meta = CATEGORY_META[item["label"]]
            options.append(
                {
                    "key": item["label"],
                    "label": meta["label"],
                    "description": meta["description"],
                    "confidence": item["confidence"],
                }
            )
        return options

    def _build_result(self, statement: str, prediction: dict, status: str | None = None) -> dict:
        top = prediction["label"]
        confidence = prediction["confidence"]
        alternatives = prediction["alternatives"]
        second = alternatives[0] if alternatives else None
        second_conf = second["confidence"] if second else 0.0
        margin = round(confidence - second_conf, 4)

        if len(tokenize(statement)) == 0:
            status = "refused"
        elif status is None:
            status = (
                "matched"
                if confidence >= MIN_CONFIDENCE and margin >= MIN_MARGIN
                else "clarify"
            )

        if status == "refused":
            top = None
            options = []
            alternatives = []
            runner_up = None
        else:
            options = self._options(prediction)
            alternatives = prediction["alternatives"]
            runner_up = second["label"] if second else None

        resources = get_resources(self.guide, top) if status == "matched" else []

        return {
            "statement": statement,
            "category": top,
            "category_label": CATEGORY_META[top]["label"] if top else None,
            "confidence": confidence,
            "margin": margin,
            "status": status,
            "message": _MESSAGES[status],
            "alternatives": alternatives,
            "resources": resources,
            "options": options,
            "runner_up_category": runner_up,
            "runner_up_resources": get_resources(self.guide, runner_up) if runner_up else [],
            "disclaimer": DISCLAIMER,
        }

    def classify(self, statement: str) -> dict:
        """Single-shot match a statement to a resource category."""
        prediction = self.classifier.predict(statement)
        return self._build_result(statement, prediction)

    # ------------------------------------------------------------------
    # Multi-turn dialogue sessions

    def start_session(self, statement: str) -> dict:
        """Start a new dialogue session and return the first assistant turn."""
        session_id = uuid.uuid4().hex
        result = self.classify(statement)
        result["session_id"] = session_id
        history = [
            {"role": "user", "text": statement},
            {"role": "assistant", **result},
        ]
        self.sessions[session_id] = {"history": history}
        result["history"] = history
        return result

    def continue_session(self, session_id: str, answer: str) -> dict:
        """Continue an existing session; start a new one if the id is unknown."""
        session = self.sessions.get(session_id)
        if session is None:
            return self.start_session(answer)

        prior_user = next(
            (turn["text"] for turn in session["history"] if turn["role"] == "user"),
            "",
        )
        prior_options = session["history"][-1].get("options", [])
        candidate_keys = [option["key"] for option in prior_options]
        if answer in candidate_keys:
            matched = answer
        else:
            matched = match_category_by_answer(answer, candidate_keys)

        if matched:
            prediction = self.classifier.predict(f"{prior_user} {answer}")
            result = self._build_result(
                f"{prior_user} {answer}", prediction, status="matched"
            )
            result["category"] = matched
            result["category_label"] = CATEGORY_META[matched]["label"]
            result["resources"] = get_resources(self.guide, matched)
        else:
            combined = f"{prior_user} {answer}".strip()
            prediction = self.classifier.predict(combined)
            result = self._build_result(combined, prediction)

        session["history"].append({"role": "user", "text": answer})
        result["session_id"] = session_id
        session["history"].append({"role": "assistant", **result})
        result["history"] = session["history"]
        return result
