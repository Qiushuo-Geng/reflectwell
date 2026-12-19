import unittest

from reflectwell.nlp import NaiveBayesClassifier, tokenize


class TestTokenize(unittest.TestCase):
    def test_lowercase_strip_stopwords(self):
        tokens = tokenize("I CAN'T pay the RENT and need a SHELTER")
        self.assertNotIn("the", tokens)
        self.assertNotIn("a", tokens)
        self.assertIn("rent", tokens)
        self.assertIn("shelter", tokens)
        self.assertTrue(all(t.isalpha() for t in tokens))

    def test_empty_input(self):
        self.assertEqual(tokenize(""), [])


class TestClassifier(unittest.TestCase):
    def setUp(self):
        self.docs = [
            ("cannot pay rent facing eviction need shelter housing", "housing"),
            ("behind on lease rent look for temporary accommodation", "housing"),
            ("anxiety panic attacks cannot sleep need counseling", "mental"),
            ("low mood grief stress want therapy someone to talk", "mental"),
            ("cannot pay rent facing eviction need shelter housing", "housing"),
            ("anxiety panic attacks cannot sleep need counseling", "mental"),
        ]
        self.clf = NaiveBayesClassifier()
        self.clf.fit(self.docs)

    def test_predict_separates_classes(self):
        housing = self.clf.predict("eviction notice and no place to stay")
        mental = self.clf.predict("constant panic and sleepless nights")
        self.assertEqual(housing["label"], "housing")
        self.assertEqual(mental["label"], "mental")

    def test_confidence_range(self):
        result = self.clf.predict("rent and shelter needed")
        self.assertGreaterEqual(result["confidence"], 0.0)
        self.assertLessEqual(result["confidence"], 1.0)
        self.assertEqual(
            [a["label"] for a in result["alternatives"]],
            sorted((a["label"] for a in result["alternatives"]), reverse=True),
        )

    def test_unseen_tokens_do_not_crash(self):
        result = self.clf.predict("zzqx banana widget")
        self.assertIn(result["label"], {"housing", "mental"})


if __name__ == "__main__":
    unittest.main()
