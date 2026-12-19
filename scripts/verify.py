"""One-command verification: run the unit test suite and the evaluation report.

Run from the repo root:

    PYTHONPATH=. python3 scripts/verify.py

(or use the wrapper ``bash scripts/verify.sh``.)

Exits 0 only when the test suite passes and the evaluation report is
structurally consistent; prints the held-out split, 5-fold cross-validation
mean, per-category precision/recall, and the confusion matrix. Standard
library only; no network access or third-party packages are required.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from reflectwell.engine import ReflectWellEngine  # noqa: E402


def _print_evaluation(report: dict) -> None:
    cv = report["cross_validation"]
    print("\n=== Evaluation report (bundled demo corpus) ===")
    print(
        f"Held-out split: {report['correct']}/{report['total']} "
        f"accuracy={report['accuracy']}"
    )
    print(
        f"5-fold cross-validation: mean={cv['mean']} "
        f"folds={cv['folds']} total={cv['total']}"
    )

    print("\nPer-category metrics:")
    print(
        f"  {'label':16s} {'support':>7s} {'predicted_as':>12s} "
        f"{'correct':>8s} {'precision':>10s} {'recall':>7s}"
    )
    for label, m in report["per_category"].items():
        print(
            f"  {label:16s} {m['support']:7d} {m['predicted_as']:12d} "
            f"{m['correct']:8d} {m['precision']:10} {m['recall']:7}"
        )

    print("\nConfusion matrix (true label -> predicted label: count):")
    for true_label, row in report["confusion"].items():
        print(f"  {true_label:16s} {row}")


def _sanity_check(report: dict) -> list[str]:
    """Structural consistency guards; return a list of failure messages."""
    problems: list[str] = []
    details = report["details"]
    if report["total"] != len(details):
        problems.append("eval total does not match details length")
    if report["correct"] != sum(1 for d in details if d["correct"]):
        problems.append("correct count does not match details")
    expected_acc = round(report["correct"] / report["total"], 4) if report["total"] else 0.0
    if report["accuracy"] != expected_acc:
        problems.append("accuracy does not match correct/total")
    if not (0.0 <= report["cross_validation"]["mean"] <= 1.0):
        problems.append("CV mean outside [0, 1]")
    return problems


def main() -> int:
    loader = unittest.TestLoader()
    suite = loader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    engine = ReflectWellEngine()
    report = engine.evaluate()
    _print_evaluation(report)

    problems = _sanity_check(report)
    if not result.wasSuccessful():
        problems.append("unit test suite did not pass")
    if problems:
        print("\nVERIFY FAILED:")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print("\nVERIFY OK: tests pass and the evaluation report is consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
