import unittest

from reflectwell.resources import REQUIRED_FIELDS, get_resources, load_resources


class TestResourceGuide(unittest.TestCase):
    def setUp(self):
        self.guide = load_resources()

    def test_all_categories_present(self):
        self.assertEqual(
            set(self.guide),
            {
                "food_aid",
                "mental_health",
                "housing_relief",
                "elder_care",
                "childcare",
                "utility_relief",
            },
        )

    def test_entries_have_required_fields(self):
        for category, entries in self.guide.items():
            self.assertGreaterEqual(len(entries), 1, category)
            for entry in entries:
                for field in REQUIRED_FIELDS:
                    self.assertTrue(entry.get(field), f"{category} missing {field}")

    def test_get_resources_unknown_category_empty(self):
        self.assertEqual(get_resources(self.guide, "does_not_exist"), [])


if __name__ == "__main__":
    unittest.main()
