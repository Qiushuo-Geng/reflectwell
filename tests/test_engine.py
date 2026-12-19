import unittest

from reflectwell.engine import ReflectWellEngine

VALID_CATEGORIES = {
    "food_aid",
    "mental_health",
    "housing_relief",
    "elder_care",
    "childcare",
    "utility_relief",
}

MIN_EVAL_ACCURACY = 0.75


class TestEngine(unittest.TestCase):
    def setUp(self):
        self.engine = ReflectWellEngine()

    def test_evaluation_accuracy_meets_threshold(self):
        report = self.engine.evaluate()
        self.assertGreater(report["total"], 0)
        self.assertGreaterEqual(
            report["accuracy"],
            MIN_EVAL_ACCURACY,
            f"accuracy {report['accuracy']} below {MIN_EVAL_ACCURACY}",
        )

    def test_cross_validation_meets_threshold(self):
        report = self.engine.evaluate()
        cv = report["cross_validation"]
        self.assertEqual(len(cv["folds"]), 5)
        self.assertEqual(cv["total"], 120)
        self.assertGreaterEqual(
            cv["mean"],
            MIN_EVAL_ACCURACY,
            f"CV mean {cv['mean']} below {MIN_EVAL_ACCURACY}",
        )

    def test_per_category_metrics_present_and_valid(self):
        report = self.engine.evaluate()
        per_category = report["per_category"]
        self.assertEqual(set(per_category), VALID_CATEGORIES)
        for label, metrics in per_category.items():
            self.assertGreaterEqual(metrics["support"], 0)
            self.assertGreaterEqual(metrics["precision"], 0.0)
            self.assertLessEqual(metrics["precision"], 1.0)
            self.assertGreaterEqual(metrics["recall"], 0.0)
            self.assertLessEqual(metrics["recall"], 1.0)
            self.assertEqual(
                metrics["correct"],
                sum(
                    1
                    for d in report["details"]
                    if d["label"] == label and d["predicted"] == label
                ),
            )

    def test_confusion_matrix_sums_to_total(self):
        report = self.engine.evaluate()
        confusion = report["confusion"]
        counted = sum(
            count for row in confusion.values() for count in row.values()
        )
        self.assertEqual(counted, report["total"])
    def test_classify_food_statement(self):
        result = self.engine.classify("I cannot afford groceries and the fridge is empty")
        self.assertEqual(result["category"], "food_aid")
        self.assertEqual(result["status"], "matched")
        self.assertTrue(result["resources"])
        self.assertTrue(result["disclaimer"])

    def test_classify_elder_statement(self):
        result = self.engine.classify("My elderly parent needs help with meals and daily chores")
        self.assertEqual(result["category"], "elder_care")
        self.assertEqual(result["status"], "matched")
        self.assertTrue(result["resources"])

    def test_classify_childcare_statement(self):
        result = self.engine.classify("Looking for after-school care for my kids")
        self.assertEqual(result["category"], "childcare")

    def test_predicted_label_valid(self):
        result = self.engine.classify("Looking for after-school care for my kids")
        self.assertIn(result["category"], VALID_CATEGORIES)
        for alt in result["alternatives"]:
            self.assertIn(alt["label"], VALID_CATEGORIES)

    def test_alternatives_sorted(self):
        result = self.engine.classify("Cannot pay rent this month")
        confidences = [a["confidence"] for a in result["alternatives"]]
        self.assertEqual(confidences, sorted(confidences, reverse=True))

    def test_refused_on_empty_statement(self):
        result = self.engine.classify("   ")
        self.assertEqual(result["status"], "refused")
        self.assertIsNone(result["category"])
        self.assertEqual(result["resources"], [])
        self.assertEqual(result["options"], [])

    def test_clarify_on_vague_statement(self):
        result = self.engine.classify("I am having a rough time and need some help please")
        self.assertEqual(result["status"], "clarify")
        self.assertEqual(result["resources"], [])
        self.assertGreaterEqual(len(result["options"]), 2)
        for option in result["options"]:
            self.assertIn(option["key"], VALID_CATEGORIES)

    def test_confidence_and_margin_fields(self):
        result = self.engine.classify("I cannot afford groceries and the fridge is empty")
        self.assertGreaterEqual(result["confidence"], 0.0)
        self.assertLessEqual(result["confidence"], 1.0)
        self.assertGreaterEqual(result["margin"], 0.0)


if __name__ == "__main__":
    unittest.main()
