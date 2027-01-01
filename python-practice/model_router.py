"""Model routing practice: one small class + a min-heap. Aim for 25 minutes.

WHAT TO DO:
1. Pick a model that meets the request's quality and latency limits.
2. Among models with free capacity, choose cheapest, then fastest, then name.
3. Reserve one slot when routing. release(name) frees one slot.
4. Return None when no model qualifies. No real model/API calls needed.

RUN: python python-practice/model_router.py
Checks initially report NOT IMPLEMENTED. Fill the three TODO methods here.

Assume valid input: unique model names, nonnegative costs/latencies, quality
0..100, positive capacity. Caller releases only known models with active slots.
Latency is an estimate, not a measured deadline. Cost is per request.
"""

import heapq


class ModelRouter:
    def __init__(self, models: list[dict]):
        # Each model has name, cost, quality, latency_ms, capacity.
        # TODO 1: store definitions by name and active request counts by name.
        # Use instance dictionaries, not class attributes. Start counts at zero.
        # Do not modify the caller's model dictionaries.
        models_by_name  = {}
        active = {}

        for model in models:
            models_by_name[model["name"]] = model.copy()
            active[model["name"]] = 0

        self.models_by_name = models_by_name
        self.active = active
        self.models = models

    def route(self, min_quality: int, max_latency_ms: int) -> str | None:
        # TODO 2:
        # Build an empty min-heap of candidates.
        # A model qualifies when:
        #   quality >= min_quality
        #   latency_ms <= max_latency_ms
        #   active count < capacity
        # Push (cost, latency_ms, name) so Python compares in that order.
        # If no candidates exist, return None without changing counts.
        # Pop the best candidate, increment its active count, return its name.
        # Rebuild candidates each call so capacity changes are reflected.
        candidates  = []

        for model in self.models_by_name:
            if self.models_by_name[model]["quality"] >= min_quality and self.models_by_name[model]["latency_ms"] <= max_latency_ms and self.active[model] < self.models_by_name[model]["capacity"]:
                heapq.heappush(
                    candidates, (
                        self.models_by_name[model]["cost"],
                        self.models_by_name[model]["latency_ms"],
                        model
                    )
                )
        if len(candidates) == 0:
            return None

        chosen =  heapq.heappop(candidates)

        self.active[chosen[2]] += 1

        return chosen[2]


    def release(self, name: str) -> None:
        # TODO 3: decrement the named model's active count by one.
        self.active[name] -= 1


# Heap syntax reminders (inside route):
# candidates = []
# heapq.heappush(candidates, (cost, latency_ms, name))
# cost, latency_ms, name = heapq.heappop(candidates)
# Do not call heappop on an empty heap.
# Filtering + individual pushes: O(m log m) time, O(m) space per route.
# Follow-up after finishing: collect tuples then heapify for O(m) construction.


def run_checks():
    models = [
        {"name": "small", "cost": 1, "quality": 60, "latency_ms": 100, "capacity": 2},
        {"name": "medium", "cost": 3, "quality": 85, "latency_ms": 300, "capacity": 1},
        {"name": "large", "cost": 8, "quality": 95, "latency_ms": 800, "capacity": 1},
    ]
    original = [dict(model) for model in models]
    router = ModelRouter(models)

    # Cheapest eligible model, with inclusive quality/latency boundaries.
    assert router.route(60, 100) == "small"
    assert router.route(60, 100) == "small"
    assert router.route(60, 100) is None  # Small is full; others are too slow.
    router.release("small")
    assert router.route(60, 100) == "small"

    # Small is full, so use the next eligible model.
    assert router.route(50, 1000) == "medium"
    assert router.route(50, 1000) == "large"
    assert router.route(50, 1000) is None

    router.release("medium")
    assert router.route(90, 500) is None  # Medium's quality is insufficient.
    assert router.route(85, 300) == "medium"  # Failed routing reserved nothing.

    # Separate instances must not share capacity counters.
    assert ModelRouter(models).route(50, 1000) == "small"
    assert models == original, "Do not mutate input definitions"

    # Equal cost: faster first; equal cost and latency: alphabetical name.
    tied = ModelRouter([
        {"name": "z", "cost": 2, "quality": 80, "latency_ms": 100, "capacity": 1},
        {"name": "b", "cost": 2, "quality": 80, "latency_ms": 50, "capacity": 1},
        {"name": "a", "cost": 2, "quality": 80, "latency_ms": 50, "capacity": 1},
    ])
    assert tied.route(70, 200) == "a"
    assert tied.route(70, 200) == "b"
    assert tied.route(70, 200) == "z"
    assert ModelRouter([]).route(0, 1000) is None
    print("All model-router checks passed")


if __name__ == "__main__":
    try:
        run_checks()
    except NotImplementedError as error:
        print(f"NOT IMPLEMENTED: {error}")
        raise SystemExit(1)
