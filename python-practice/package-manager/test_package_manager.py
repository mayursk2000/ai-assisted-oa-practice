import unittest
from copy import deepcopy

from package_manager import installation_order


class TestInstallationOrder(unittest.TestCase):
    def test_shared_dependency(self):
        graph = {"app": ["api", "ui"], "api": ["core"], "ui": ["core"], "core": []}
        self.assertEqual(installation_order(graph, "app"), ["core", "api", "ui", "app"])

    def test_single_package(self):
        self.assertEqual(installation_order({"core": []}, "core"), ["core"])

    def test_listed_order_not_alphabetical(self):
        graph = {"app": ["z", "a"], "z": [], "a": []}
        self.assertEqual(installation_order(graph, "app"), ["z", "a", "app"])

    def test_duplicate_dependency_processed_once(self):
        self.assertEqual(installation_order({"app": ["core", "core"], "core": []}, "app"),
                         ["core", "app"])

    def test_missing_target(self):
        with self.assertRaises(ValueError):
            installation_order({}, "missing")

    def test_missing_dependency(self):
        with self.assertRaises(ValueError):
            installation_order({"app": ["missing"]}, "app")

    def test_cycle(self):
        with self.assertRaises(ValueError):
            installation_order({"a": ["b"], "b": ["a"]}, "a")

    def test_self_cycle(self):
        with self.assertRaises(ValueError):
            installation_order({"a": ["a"]}, "a")

    def test_unrelated_errors_ignored(self):
        graph = {"good": [], "cycle": ["cycle"], "broken": ["missing"]}
        self.assertEqual(installation_order(graph, "good"), ["good"])

    def test_no_mutation_or_state_leak(self):
        graph = {"app": ["core"], "core": []}
        original = deepcopy(graph)
        self.assertEqual(installation_order(graph, "app"), ["core", "app"])
        self.assertEqual(installation_order(graph, "core"), ["core"])
        self.assertEqual(graph, original)


if __name__ == "__main__":
    unittest.main()
