import unittest
from copy import deepcopy
from itertools import product

from optimizer import Campaign, OptimizationResult, optimize_campaigns


class TestOptimizer(unittest.TestCase):
    def test_best_combination(self):
        campaigns = [Campaign("email", 3, 5), Campaign("search", 4, 6), Campaign("social", 2, 3)]
        self.assertEqual(optimize_campaigns(campaigns, 6),
                         OptimizationResult(["search", "social"], 6, 9))

    def test_empty_and_zero_budget(self):
        self.assertEqual(optimize_campaigns([], 10), OptimizationResult([], 0, 0))
        self.assertEqual(optimize_campaigns([Campaign("a", 1, 5)], 0), OptimizationResult([], 0, 0))

    def test_nothing_fits(self):
        self.assertEqual(optimize_campaigns([Campaign("a", 10, 20)], 3), OptimizationResult([], 0, 0))

    def test_campaign_cannot_be_reused(self):
        self.assertEqual(optimize_campaigns([Campaign("a", 2, 5)], 6), OptimizationResult(["a"], 2, 5))

    def test_skip_current_on_tie(self):
        campaigns = [Campaign("first", 3, 5), Campaign("second", 2, 5)]
        # Ties do not imply choosing the cheapest campaign.
        self.assertEqual(optimize_campaigns(campaigns, 3), OptimizationResult(["first"], 3, 5))

    def test_zero_return_is_skipped(self):
        self.assertEqual(optimize_campaigns([Campaign("a", 1, 0)], 2), OptimizationResult([], 0, 0))

    def test_output_order_and_no_mutation(self):
        campaigns = [Campaign("z", 1, 2), Campaign("a", 1, 3)]
        original = deepcopy(campaigns)
        self.assertEqual(optimize_campaigns(campaigns, 2), OptimizationResult(["z", "a"], 2, 5))
        self.assertEqual(campaigns, original)

    def test_invalid_budget(self):
        for budget in [-1, True, 1.5, "3"]:
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                optimize_campaigns([], budget)

    def test_invalid_campaign_fields(self):
        invalid = [Campaign("a", 0, 1), Campaign("a", -1, 1),
                   Campaign("a", True, 1), Campaign("a", 1.5, 1),
                   Campaign("a", 1, -1), Campaign("a", 1, True),
                   Campaign("a", 1, 2.5), Campaign("", 1, 1),
                   Campaign("   ", 1, 1), Campaign(123, 1, 1)]
        for campaign in invalid:
            with self.subTest(campaign=campaign), self.assertRaises(ValueError):
                optimize_campaigns([campaign], 5)

    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            optimize_campaigns([Campaign("a", 1, 2), Campaign("a", 2, 3)], 5)

    def test_matches_exhaustive_search_on_small_instances(self):
        # A separate brute-force oracle checks optimal value and reconstruction.
        for returns in product(range(3), repeat=3):
            campaigns = [Campaign(str(i), i + 1, value) for i, value in enumerate(returns)]
            for budget in range(7):
                with self.subTest(returns=returns, budget=budget):
                    best = 0
                    for choices in product([False, True], repeat=3):
                        chosen = [c for c, take in zip(campaigns, choices) if take]
                        if sum(c.cost for c in chosen) <= budget:
                            best = max(best, sum(c.expected_return for c in chosen))
                    result = optimize_campaigns(campaigns, budget)
                    self.assertEqual(result.total_return, best)
                    self.assertEqual(len(result.selected_ids), len(set(result.selected_ids)))
                    self.assertTrue(set(result.selected_ids) <= {c.campaign_id for c in campaigns})
                    selected = [c for c in campaigns if c.campaign_id in result.selected_ids]
                    self.assertEqual(result.selected_ids, [c.campaign_id for c in selected])
                    self.assertEqual(result.total_cost, sum(c.cost for c in selected))
                    self.assertEqual(result.total_return, sum(c.expected_return for c in selected))
                    self.assertLessEqual(result.total_cost, budget)


if __name__ == "__main__":
    unittest.main()
