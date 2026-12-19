import unittest

from reflectwell.categories import match_category_by_answer
from reflectwell.engine import ReflectWellEngine


class TestCategoryMatching(unittest.TestCase):
    def test_match_food_by_synonym(self):
        self.assertEqual(
            match_category_by_answer("need groceries and bread", ["food_aid", "mental_health"]),
            "food_aid",
        )

    def test_match_nothing_when_no_overlap(self):
        self.assertIsNone(
            match_category_by_answer("blib blab", ["food_aid", "mental_health"])
        )


class TestDialogueSession(unittest.TestCase):
    def setUp(self):
        self.engine = ReflectWellEngine()

    def test_start_session_returns_id_and_history(self):
        result = self.engine.start_session("I need daycare for my toddler")
        self.assertTrue(result["session_id"])
        self.assertEqual(result["category"], "childcare")
        self.assertEqual(len(result["history"]), 2)
        self.assertEqual(result["history"][0]["role"], "user")
        self.assertEqual(result["history"][1]["role"], "assistant")

    def test_clarify_then_choice_commits_to_category(self):
        result = self.engine.start_session(
            "I am having a rough time and need some help please"
        )
        self.assertEqual(result["status"], "clarify")
        session_id = result["session_id"]

        follow_up = self.engine.continue_session(session_id, "I need groceries and food")
        self.assertEqual(follow_up["status"], "matched")
        self.assertEqual(follow_up["category"], "food_aid")
        self.assertTrue(follow_up["resources"])
        self.assertGreaterEqual(len(follow_up["history"]), 4)

    def test_continue_without_choice_reclassifies_combined(self):
        result = self.engine.start_session(
            "I am having a rough time and need some help please"
        )
        follow_up = self.engine.continue_session(
            result["session_id"], "I cannot pay my electricity bill this month"
        )
        self.assertEqual(follow_up["category"], "utility_relief")

    def test_unknown_session_id_starts_new_session(self):
        result = self.engine.continue_session(
            "does-not-exist", "I need daycare for my toddler"
        )
        self.assertEqual(result["category"], "childcare")
        self.assertTrue(result["session_id"])

    def test_history_persists_across_turns(self):
        first = self.engine.start_session("I need food groceries this week")
        session_id = first["session_id"]
        second = self.engine.continue_session(session_id, "also my heating bill is overdue")
        self.assertEqual(len(second["history"]), 4)
        roles = [turn["role"] for turn in second["history"]]
        self.assertEqual(roles, ["user", "assistant", "user", "assistant"])


if __name__ == "__main__":
    unittest.main()
