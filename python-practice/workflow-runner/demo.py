"""Run this after implementing WorkflowRunner."""

from workflow_runner import Task, WorkflowRunner


def main():
    runner = WorkflowRunner()
    runner.add_task(Task(
        "fetch_metrics", [],
        lambda inputs: {"clicks": 120, "impressions": 4000},
    ))
    runner.add_task(Task(
        "analyze_metrics", ["fetch_metrics"],
        lambda inputs: {
            "ctr": inputs["fetch_metrics"]["clicks"]
            / inputs["fetch_metrics"]["impressions"]
        },
    ))
    runner.add_task(Task(
        "fetch_budget", [], lambda inputs: {"remaining": 500},
    ))
    runner.add_task(Task(
        "draft_report", ["analyze_metrics", "fetch_budget"],
        lambda inputs: {
            "ctr": inputs["analyze_metrics"]["ctr"],
            "budget": inputs["fetch_budget"]["remaining"],
        },
    ))
    runner.add_task(Task(
        "review_report", ["draft_report"],
        lambda inputs: {"approved": inputs["draft_report"]["budget"] > 0},
    ))

    for task_id, result in runner.run().items():
        print(f"{task_id}: {result.status}, output={result.output}, error={result.error}")


if __name__ == "__main__":
    main()
