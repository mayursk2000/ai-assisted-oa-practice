"""Fill in the four TODO methods. No third-party packages are required."""

import heapq
from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class Task:
    task_id: str
    dependencies: list[str]
    action: Callable[[dict[str, Any]], Any]


@dataclass
class TaskResult:
    status: str  # SUCCESS, FAILED, or SKIPPED
    output: Any = None
    error: str | None = None


class WorkflowRunner:
    def __init__(self):
        self.tasks: dict[str, Task] = {}
        self.results: dict[str,TaskResult] = {}

    def add_task(self, task: Task) -> None:
        """Reject duplicate IDs. Dependencies may be registered later."""
        # TODO 1: check for a duplicate, then store the task.

        if task.task_id in self.tasks:
            raise ValueError

        self.tasks[task.task_id] = task
        

    def build_graph(self) -> tuple[dict[str, list[str]], dict[str, int]]:
        """Return dependency -> children and task -> dependency count.

        Include isolated tasks. Raise ValueError for missing or repeated
        dependencies. Cycle detection belongs in execution_order.
        """
        children = defaultdict(list)
        indegree = {}

        for task_id in self.tasks.keys():
            children[task_id] = []

            indegree[task_id] = 0

        for task in self.tasks.values():
            seen_dependencies = set()

            for dependency_id in task.dependencies:
                if dependency_id not in self.tasks.keys():
                    raise ValueError

                if dependency_id in seen_dependencies:
                    raise ValueError

                seen_dependencies.add(dependency_id)

                children[dependency_id].append(task.task_id)
                indegree[task.task_id]+=1

        return (children,indegree)


    def execution_order(self) -> list[str]:
        """Kahn's topological sort; choose the smallest ready ID each time.

        Raise ValueError for any cycle, including self-dependencies.
        Never execute actions here or mutate the registered graph.
        """
        children, indegree = self.build_graph()

        # TODO 3: use heapq for ready tasks and detect an incomplete traversal.
        ready = []
        for task_id in indegree.keys():
            if indegree[task_id] == 0:
                ready.append(task_id)

        heapq.heapify(ready)

        order = []

        while ready:
            task_id = heapq.heappop(ready)

            order.append(task_id)

            for child_id in children[task_id]:
                indegree[child_id]-=1

                if indegree[child_id] == 0:
                    heapq.heappush(ready, child_id)


        if len(order) != len(self.tasks):
            raise ValueError("Cycle Detected!!")

        return order
            

    def run(self) -> dict[str, TaskResult]:
        """Validate the whole graph before running any action.

        For each task in execution order:
        - If any dependency is not SUCCESS, record SKIPPED without calling it.
        - Otherwise pass {dependency_id: dependency_output} to its action.
        - Record SUCCESS with the returned output, including None.
        - Catch Exception and record FAILED with str(exception).

        Each task executes at most once per run. Separate run() calls start
        fresh. Task actions must not modify this workflow's task definitions.
        """
        # TODO 4: obtain the complete order first, then execute and record results.
        order = self.execution_order()

        results = {}

        for task_id in order:
            task = self.tasks[task_id]

            if any(
                    results[dependency_id].status != "SUCCESS"
                    for dependency_id in task.dependencies
            ):
                results[task_id] = TaskResult("SKIPPED")
                continue
            inputs = {}

            for dependency_id in task.dependencies:
                inputs[dependency_id] = results[dependency_id].output

            try:
                output = task.action(inputs)

                results[task_id] = TaskResult(status = "SUCCESS", output = output)
            except Exception as error:
                results[task_id] = TaskResult(status = "FAILED", error = f"{error}")

        self.results = results

        return results

            
