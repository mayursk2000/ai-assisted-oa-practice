import unittest

from workflow_runner import Task, TaskResult, WorkflowRunner


def no_op(inputs):
    return None


class TestModels(unittest.TestCase):
    def test_result_defaults(self):
        result = TaskResult("SKIPPED")
        self.assertIsNone(result.output)
        self.assertIsNone(result.error)


class TestRegistration(unittest.TestCase):
    def test_register_and_reject_duplicate(self):
        runner = WorkflowRunner()
        task = Task("a", [], no_op)
        runner.add_task(task)
        self.assertIs(runner.tasks["a"], task)
        with self.assertRaises(ValueError):
            runner.add_task(Task("a", [], no_op))
        self.assertIs(runner.tasks["a"], task)

    def test_forward_reference_is_allowed(self):
        runner = WorkflowRunner()
        runner.add_task(Task("b", ["a"], no_op))
        runner.add_task(Task("a", [], no_op))
        self.assertEqual(set(runner.tasks), {"a", "b"})


class TestGraph(unittest.TestCase):
    def test_graph_includes_isolated_nodes(self):
        runner = WorkflowRunner()
        runner.add_task(Task("b", ["a"], no_op))
        runner.add_task(Task("a", [], no_op))
        runner.add_task(Task("isolated", [], no_op))
        children, indegree = runner.build_graph()
        self.assertEqual(dict(children), {"a": ["b"], "b": [], "isolated": []})
        self.assertEqual(indegree, {"a": 0, "b": 1, "isolated": 0})

    def test_missing_dependency(self):
        runner = WorkflowRunner()
        runner.add_task(Task("a", ["missing"], no_op))
        with self.assertRaises(ValueError):
            runner.build_graph()

    def test_repeated_dependency(self):
        runner = WorkflowRunner()
        runner.add_task(Task("a", [], no_op))
        runner.add_task(Task("b", ["a", "a"], no_op))
        with self.assertRaises(ValueError):
            runner.build_graph()


class TestOrder(unittest.TestCase):
    def test_smallest_ready_task_not_whole_level(self):
        runner = WorkflowRunner()
        for task in [Task("z", [], no_op), Task("b", ["a"], no_op), Task("a", [], no_op)]:
            runner.add_task(task)
        self.assertEqual(runner.execution_order(), ["a", "b", "z"])
        # Sorting must be repeatable and must not consume stored dependencies.
        self.assertEqual(runner.execution_order(), ["a", "b", "z"])
        self.assertEqual(runner.tasks["b"].dependencies, ["a"])

    def test_cycle(self):
        runner = WorkflowRunner()
        runner.add_task(Task("a", ["b"], no_op))
        runner.add_task(Task("b", ["a"], no_op))
        with self.assertRaises(ValueError):
            runner.execution_order()

    def test_self_cycle(self):
        runner = WorkflowRunner()
        runner.add_task(Task("a", ["a"], no_op))
        with self.assertRaises(ValueError):
            runner.execution_order()


class TestExecution(unittest.TestCase):
    def test_empty_workflow(self):
        runner = WorkflowRunner()
        self.assertEqual(runner.run(), {})

    def test_happy_path_and_direct_inputs(self):
        runner = WorkflowRunner()
        calls = []

        def action(task_id, expected_inputs, output):
            def execute(inputs):
                self.assertEqual(inputs, expected_inputs)
                calls.append(task_id)
                return output
            return execute

        runner.add_task(Task("draft_report", ["analyze_metrics", "fetch_budget"],
                             action("draft_report", {"analyze_metrics": {"ctr": 0.03},
                                                     "fetch_budget": {"remaining": 500}}, "report")))
        runner.add_task(Task("fetch_metrics", [], action("fetch_metrics", {}, 120)))
        runner.add_task(Task("analyze_metrics", ["fetch_metrics"],
                             action("analyze_metrics", {"fetch_metrics": 120}, {"ctr": 0.03})))
        runner.add_task(Task("fetch_budget", [], action("fetch_budget", {}, {"remaining": 500})))
        results = runner.run()
        self.assertEqual(calls, ["fetch_budget", "fetch_metrics", "analyze_metrics", "draft_report"])
        self.assertEqual(set(results), set(runner.tasks))
        self.assertTrue(all(result.status == "SUCCESS" for result in results.values()))
        self.assertEqual(results["draft_report"].output, "report")
        self.assertIsNone(results["draft_report"].error)

    def test_failure_skips_descendants_but_not_independent_branch(self):
        runner = WorkflowRunner()
        calls = []

        def fail(inputs):
            calls.append("a")
            raise RuntimeError("provider unavailable")

        def record(task_id):
            def execute(inputs):
                calls.append(task_id)
                return task_id
            return execute

        runner.add_task(Task("a", [], fail))
        runner.add_task(Task("b", ["a"], record("b")))
        runner.add_task(Task("c", ["b"], record("c")))
        runner.add_task(Task("x", [], record("x")))
        runner.add_task(Task("y", ["x"], record("y")))
        results = runner.run()
        self.assertEqual(calls, ["a", "x", "y"])
        self.assertEqual(results["a"].status, "FAILED")
        self.assertEqual(results["a"].error, "provider unavailable")
        self.assertEqual(results["b"].status, "SKIPPED")
        self.assertEqual(results["c"].status, "SKIPPED")
        self.assertEqual(results["x"].status, "SUCCESS")
        self.assertEqual(results["y"].status, "SUCCESS")

    def test_validation_precedes_all_actions(self):
        for invalid_dependencies in (["missing"], ["bad"]):
            with self.subTest(dependencies=invalid_dependencies):
                runner = WorkflowRunner()
                calls = []
                runner.add_task(Task("a_ready", [], lambda inputs: calls.append("executed")))
                runner.add_task(Task("bad", invalid_dependencies, no_op))
                with self.assertRaises(ValueError):
                    runner.run()
                self.assertEqual(calls, [])

    def test_diamond_runs_shared_ancestor_once_and_accepts_none(self):
        runner = WorkflowRunner()
        calls = []

        def root(inputs):
            calls.append("root")
            return None

        runner.add_task(Task("root", [], root))
        runner.add_task(Task("left", ["root"], lambda inputs: inputs["root"]))
        runner.add_task(Task("right", ["root"], lambda inputs: inputs["root"]))
        runner.add_task(Task("end", ["left", "right"], lambda inputs: inputs))
        results = runner.run()
        self.assertEqual(calls, ["root"])
        self.assertEqual(results["end"].status, "SUCCESS")
        self.assertEqual(results["end"].output, {"left": None, "right": None})


if __name__ == "__main__":
    unittest.main()
