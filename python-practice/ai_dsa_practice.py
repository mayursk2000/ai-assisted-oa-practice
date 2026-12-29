"""Four short AI-engineering exercises. Fill the TODOs in this file.

Run one case: python python-practice/ai_dsa_practice.py 1
Run all:      python python-practice/ai_dsa_practice.py
Cases 1..4 initially report NOT IMPLEMENTED. Checks run after implementation.
No external packages, API keys, or additional files needed.
"""

import json
import sys
import inspect
import re
from collections import deque



# CASE 1: TOOL-CALL DEDUPLICATOR (20 minutes)
# Cache successful calls to read-only tools. Use strings and a dictionary.
# Equivalent dictionaries must have the same cache key, even when nested.
# List order matters. Assume finite JSON-compatible arguments and string keys.
# Unknown tool -> ValueError; tool exceptions propagate and are NOT cached.
# Return the tool's original result; assume callers do not mutate results.
# Hints:
#   json.dumps(arguments, sort_keys=True) makes dictionary order stable.
#   Include the tool name in the key, so different tools cannot collide.
#   Test key membership rather than result truthiness: None is cacheable.
#   Each instance needs its own cache. Store only after the tool succeeds.
class ToolExecutor:
    def __init__(self, tools: dict):
        # TODO: save the registry and initialize an instance cache.
        self.ToolRegistry = {}

        for tool in tools.keys():
            if not isinstance(tool, str):
                raise ValueError

            val = tools[tool]

            if not callable(val):
                raise ValueError


        self.ToolRegistry.update(tools)

        self.ResultCache = {}
        
    def execute(self, name: str, arguments: dict):
        # TODO: validate name, construct key, return cached result if present.
        # Otherwise call tool(**arguments), cache its result, and return it.
        
        if name not in self.ToolRegistry:
            raise ValueError

        arguments_key = json.dumps(arguments, sort_keys=True)
        key = (name, arguments_key)

        if key in self.ResultCache:
            return self.ResultCache[key]

        result = self.ToolRegistry[name](**arguments)

        self.ResultCache[key] = result

        return result

# CASE 2: RETRIEVED-CHUNK MERGER (25 minutes)
# Chunks: {"doc": "a", "start": 0, "end": 10}.
# Half-open character ranges [start, end); merge overlaps AND touching ranges.
# Only merge ranges from the same document. Output sorted by doc, then start.
# Assume each input is a dict with these fields and doc is a string.
# Validate endpoints: exact integers (not bool), 0 <= start < end.
# Invalid endpoints -> ValueError. Empty input -> []. Do not mutate inputs.
# Hints:
#   Validate first, then use sorted with key (doc, start, end).
#   Compare each chunk with the last merged range.
#   For a matching doc and start <= previous end, extend the previous end.
#   Build NEW output dictionaries, so merging cannot change input dictionaries.
# Target: O(n log n) time, O(n) extra space
def merge_chunks(chunks: list[dict]) -> list[dict]:

    if chunks is None or len(chunks) == 0:
        return []

    for chunk in chunks:
        if type(chunk["start"]) != int or type(chunk["end"]) != int:
            raise ValueError

        if chunk["start"] < 0 or chunk["start"] >= chunk["end"]:
            raise ValueError

    merged = []

    sorted_chunks = sorted(chunks, key = lambda chunk: (chunk["doc"], chunk["start"], chunk["end"]))

    for chunk in sorted_chunks:
        if len(merged) == 0:
            merged.append(chunk.copy())
            continue

        previous = merged[-1]

        if chunk["doc"] == previous["doc"] and chunk["start"] <= previous["end"]:
            previous["end"] = max(previous["end"], chunk["end"])
        else:
            merged.append(chunk.copy())
    return merged



# CASE 3: AGENT TRACE VALIDATOR (25 minutes)
# Events are strings: START:name or END:name. Names are nonempty, have no
# surrounding whitespace, and contain no colon. Other characters are allowed.
# An END must match the latest unmatched START, like balanced parentheses.
# Reusing the same name, including nested calls, is allowed.
# Malformed events, wrong nesting, or unfinished calls -> False; [] -> True.
# Hints:
#   Use a list as a stack: append(), pop(), and stack[-1].
#   Validate event shape before accessing split parts.
#   On END, first check that the stack is not empty.
#   At the end there must be no unmatched STARTs.
# Target: O(total input characters) time; O(n) stack entries.

def is_valid_format(text: str) -> bool:
    PATTERN = re.compile(r"^(START|END):[a-z]+$")
    return bool(PATTERN.fullmatch(text))

def validate_trace(events: list[str]) -> bool:
    # TODO
    if events is None:
        return False

    event_stack = deque()

    for event in events:
        if not isinstance(event, str) or len(event) == 0 or event is None:
            return False

        if not is_valid_format(event):
            return False
            

        if "START" in event:
            event_stack.append(event)
        else:
            if not event_stack:
                return False
            top = event_stack[-1]

            if top.split(":")[1] == event.split(":")[1]:
                event_stack.pop()
            else:
                return False
                

    return not event_stack
            

        



# CASE 4: CONTEXT-BUDGET SELECTOR (35 minutes)
# Chunks: {"id": "a", "tokens": 3, "score": 5}.
# Choose chunks maximizing total score without exceeding token_budget.
# Each chunk can be selected ONCE. Return IDs in original input order.
# On equal take/skip scores, SKIP the current chunk; not a lowest-cost tie-break.
# Assume chunk dicts have all required fields. Validate:
#   budget: nonnegative integer; tokens: positive integer;
#   score: nonnegative integer; exclude bool from all numeric fields.
#   IDs: unique nonempty strings, not whitespace-only.
# Invalid input -> ValueError, even when budget is zero. Do not mutate inputs.
# Hints:
#   dp[i][b] = best score using first i chunks with budget at most b.
#   skip = dp[i - 1][b]
#   take = score + dp[i - 1][b - tokens], only if the chunk fits.
#   Always read the previous row, so you cannot reuse the current chunk.
#   Reconstruct backward: a value greater than the cell above means selected.
#   Subtract selected token cost from remaining budget; reverse collected IDs.
# Target: O(n * token_budget) time and space; use small integer budgets here.
def select_context(chunks: list[dict], token_budget: int) -> list[str]:
    #either i take the new chunk and updte my score else i use my previous best

    #dp[i][b] -> max score using first i chunks with b token budget
    if token_budget < 0 or len(chunks) <= 0:
        return []

    n = len(chunks)

    dp = [[0] * (token_budget+1) for _ in range(n+1)]

    for i in range(0, n):
        for j in range(token_budget+1):

            cost = chunks[i]["tokens"]
            reward = chunks[i]["score"]

            if cost<=j:
                dp[i+1][j] = max(
                    dp[i][j], dp[i][j-cost]+reward,
                )

            else:
                dp[i+1][j] = dp[i][j]

    selected = []

    remaining = token_budget

    for i in range(n, 0 , -1):
        if dp[i][remaining] > dp[i-1][remaining]:
            selected.append(chunks[i-1]["id"])
            remaining -= chunks[i-1]["tokens"]
    selected.reverse()
    return selected



# -------------------- CHECKS: run after filling a case --------------------
# Leave these below your implementations. Add your own edge cases too.

def expect_error(error_type, action):
    try:
        action()
    except error_type:
        return
    raise AssertionError(f"Expected {error_type.__name__}")


def check_case_1():
    calls = []

    def search(**arguments):
        calls.append(arguments)
        return {"found": True}

    executor = ToolExecutor({"search": search, "other": search})
    first = {"query": "python", "filters": {"b": 2, "a": 1}, "tags": ["x", "y"]}
    reordered = {"tags": ["x", "y"], "filters": {"a": 1, "b": 2}, "query": "python"}
    assert executor.execute("search", first) == {"found": True}
    assert executor.execute("search", reordered) == {"found": True}
    assert len(calls) == 1, "Equivalent arguments should hit the cache"
    executor.execute("search", {**first, "tags": ["y", "x"]})
    executor.execute("other", first)
    assert len(calls) == 3, "List order and tool name must distinguish calls"
    expect_error(ValueError, lambda: executor.execute("missing", {}))

    attempts = []

    def flaky():
        attempts.append(1)
        if len(attempts) == 1:
            raise TimeoutError("Temporary failure")
        return None

    executor = ToolExecutor({"flaky": flaky})
    expect_error(TimeoutError, lambda: executor.execute("flaky", {}))
    assert executor.execute("flaky", {}) is None
    assert executor.execute("flaky", {}) is None
    assert len(attempts) == 2, "Do not cache errors; do cache None"
    ToolExecutor({"flaky": flaky}).execute("flaky", {})
    assert len(attempts) == 3, "Caches must be independent per instance"


def check_case_2():
    chunks = [
        {"doc": "a", "start": 10, "end": 20},
        {"doc": "b", "start": 0, "end": 5},
        {"doc": "a", "start": 0, "end": 12},
        {"doc": "a", "start": 20, "end": 22},
        {"doc": "a", "start": 30, "end": 35},
        {"doc": "a", "start": 2, "end": 4},
    ]
    original = [dict(chunk) for chunk in chunks]
    assert merge_chunks(chunks) == [
        {"doc": "a", "start": 0, "end": 22},
        {"doc": "a", "start": 30, "end": 35},
        {"doc": "b", "start": 0, "end": 5},
    ]
    assert chunks == original, "Do not modify input order or dictionaries"
    assert merge_chunks([]) == []
    for start, end in [(-1, 2), (2, 2), (4, 2), (True, 3), (0, 2.5)]:
        expect_error(ValueError, lambda: merge_chunks([{"doc": "a", "start": start, "end": end}]))


def check_case_3():
    assert validate_trace([]) is True
    assert validate_trace(["START:agent", "START:search", "END:search", "END:agent"]) is True
    assert validate_trace(["START:a", "START:a", "END:a", "END:a"]) is True
    assert validate_trace(["START:a", "END:a", "START:b", "END:b"]) is True
    for events in [
        ["END:a"], ["START:a"], ["START:a", "END:b"],
        ["START:a", "START:b", "END:a", "END:b"],
        ["START:"], ["START: a"], ["START:a:b"], ["CALL:a"], ["invalid"], [None],
    ]:
        assert validate_trace(events) is False, events


def check_case_4():
    chunks = [{"id": "a", "tokens": 3, "score": 5},
              {"id": "b", "tokens": 4, "score": 6},
              {"id": "c", "tokens": 2, "score": 3}]
    original = [dict(chunk) for chunk in chunks]
    assert select_context(chunks, 6) == ["b", "c"]
    assert select_context(chunks, 0) == []
    assert select_context([], 10) == []
    assert select_context(chunks, 1) == []
    assert chunks == original
    assert select_context([{"id": "a", "tokens": 2, "score": 5}], 6) == ["a"]
    assert select_context([{"id": "a", "tokens": 3, "score": 5},
                           {"id": "b", "tokens": 2, "score": 5}], 3) == ["a"]
    assert select_context([{"id": "z", "tokens": 1, "score": 0}], 1) == []
    for budget in [-1, True, 1.5]:
        expect_error(ValueError, lambda: select_context([], budget))
    for field, value in [("tokens", 0), ("tokens", True), ("tokens", 1.5),
                         ("score", -1), ("score", True), ("score", 1.5), ("id", " ")]:
        invalid = {"id": "a", "tokens": 1, "score": 1, field: value}
        expect_error(ValueError, lambda: select_context([invalid], 0))
    expect_error(ValueError, lambda: select_context([chunks[0], dict(chunks[0])], 10))


if __name__ == "__main__":
    checks = {"1": check_case_1, "2": check_case_2, "3": check_case_3, "4": check_case_4}
    selected = sys.argv[1:] or list(checks)
    if any(case not in checks for case in selected):
        raise SystemExit("Choose case 1, 2, 3, or 4; omit arguments to run all.")

    failed = False
    for case in selected:
        try:
            checks[case]()
        except NotImplementedError as error:
            failed = True
            print(f"Case {case}: NOT IMPLEMENTED - {error}")
        except Exception:
            failed = True
            print(f"Case {case}: FAILED", flush=True)
            import traceback
            traceback.print_exc()
        else:
            print(f"Case {case}: PASSED")
    raise SystemExit(1 if failed else 0)
