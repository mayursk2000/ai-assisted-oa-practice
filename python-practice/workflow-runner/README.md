# Marketing agent workflow runner

Build a sequential workflow engine using a directed graph. Allow 45–60 minutes. Python 3.10+ and the standard library are sufficient. No installation, API keys, or network access required.

The implementation is deliberately unfinished. The four methods in `workflow_runner.py` raise `NotImplementedError` until you fill them in. Tests describe the target behavior; they are expected to fail initially.

```text
fetch_metrics -> analyze_metrics --+
                                  +-> draft_report -> review_report
fetch_budget ---------------------+
```

An edge A -> B means B depends on A. Each action receives only its direct dependencies' outputs in a dictionary.

## Rules

- Task IDs are unique; duplicate registration raises ValueError.
- Dependencies may be added later, but must exist when validating/running.
- Repeated dependencies are invalid.
- Validate the entire graph before executing actions: missing nodes, cycles, and self-cycles raise ValueError with zero actions executed.
- Among currently ready nodes, always choose the alphabetically smallest task ID. Use a min-heap, not a queue that sorts only the initial ready nodes.
- On action success, store SUCCESS and the output. None is a valid output.
- Catch Exception from an action, store FAILED and its error message, and continue independent branches.
- A task with any FAILED or SKIPPED dependency is SKIPPED, without executing its action. This propagates through descendants.
- Execute each task at most once per run. Separate run calls start fresh.
- The workflow definitions stay fixed during a run. No parallel execution or LLM integration is needed.

## Files

- `workflow_runner.py`: data models and four TODO methods.
- `test_workflow_runner.py`: behavioral checks grouped by implementation stage.
- `demo.py`: a sample marketing workflow to run after implementation.

## Start here

From the workspace root:

```powershell
cd python-practice/workflow-runner
python -m unittest -v test_workflow_runner.TestModels
```

Then fill one method at a time:

1. `add_task`: dictionary membership, reject duplicate IDs, store Task.
2. `build_graph`: initialize every node with an empty children list and zero indegree. For each dependency, add dependency -> task and increment the task's indegree. Validate missing/repeated dependencies.
3. `execution_order`: Kahn's algorithm. Put all zero-indegree IDs in a min-heap. Pop one, append it to the order, decrement its children's indegrees, and push children that reach zero. An order shorter than the task count indicates a cycle.
4. `run`: first obtain the complete order, then build results in that order. Check dependency statuses before calling each action.

Run the relevant stage checks as you progress:

```powershell
python -m unittest -v test_workflow_runner.TestRegistration
python -m unittest -v test_workflow_runner.TestGraph
python -m unittest -v test_workflow_runner.TestOrder
python -m unittest -v test_workflow_runner.TestExecution
```

Run everything and the demo when done:

```powershell
python -m unittest -v
python demo.py
```

## Python reminders

```python
task_id in self.tasks            # Dictionary key membership
children[parent].append(child)  # Add a directed edge
heapq.heapify(ready)             # Turn a list into a min-heap
heapq.heappop(ready)             # Remove the smallest ready ID
heapq.heappush(ready, task_id)   # Add a newly ready task
```

Expected graph-processing cost with heap ordering: O(E + V log V), excluding action execution. Graph storage: O(V + E). Each edge should be examined only a constant number of times.

When ready, ask for a review of this folder. Start with add_task and build_graph; leave the remaining TODOs in place until you understand the graph representation.
