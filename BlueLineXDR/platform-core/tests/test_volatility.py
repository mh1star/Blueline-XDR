import unittest
from volatility_order import get_collection_plan  # evidence-collector


class VolatilityTests(unittest.TestCase):
    def test_ten_stages_most_volatile_first(self):
        plan = get_collection_plan()
        self.assertEqual([p["stage"].value for p in plan], list(range(1, 11)))
        self.assertEqual(plan[0]["collector"], "collect_memory_artifacts")
        self.assertEqual(plan[-1]["collector"], "collect_system_info")
