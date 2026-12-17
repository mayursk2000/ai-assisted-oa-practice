# Campaign budget optimizer

Practice dynamic programming with a marketing budget allocator. Choose campaigns to maximize expected return under a fixed budget. Each campaign can be selected at most once: this is 0/1 knapsack. Allow 30–45 minutes.

Python 3.10+; standard library only. No setup or API keys needed. Costs use small integer budget units; large real-world monetary budgets need a different scaling/optimization strategy.

## Files

- `optimizer.py`: models and the function you fill in. The implementation is intentionally unfinished.
- `test_optimizer.py`: behavioral tests, including a small exhaustive-search oracle.
- `demo.py`: sample input and expected output.

## Contract

- Budget and returns are nonnegative integers; costs are positive integers. Reject booleans as numeric fields.
- IDs are unique nonempty strings; whitespace-only IDs are invalid. Compare IDs exactly as supplied.
- Invalid input raises ValueError, even if budget is zero.
- Maximize return; on equal take/skip values, skip the current campaign. This is not a minimum-cost tie-break.
- Return selected IDs in original input order, plus actual total cost and return.
- Empty inputs, no affordable campaigns, or zero budget produce an empty selection with zero totals.
- Do not modify the input or reuse campaigns.

## Implementation stages

1. Validate all inputs with a set for duplicate IDs.
2. Allocate an (n + 1) by (budget + 1) table. Each row must be a separate list.
3. Let dp[i][b] be the best return using the first i campaigns with budget at most b. The current campaign is campaigns[i - 1]. Start with skip = dp[i - 1][b]. If it fits, compare skip with its return plus dp[i - 1][b - cost]. Always use the previous row for taking, so the campaign cannot be reused.
4. Reconstruct from row n and the original budget. A value greater than the cell above means the campaign was selected. Record its ID, subtract its cost, and move to the previous row. On equality, only move to the previous row.
5. Reverse the collected IDs and calculate totals from the selected campaigns.

Target time and space: O(n * budget). Once it works, explain why one-dimensional DP must iterate budgets backward and why reconstruction then needs extra care.

## Run

From the workspace root:

```powershell
cd python-practice/campaign-optimizer
python -m unittest -v
python demo.py
```

Tests and demo will raise NotImplementedError until you implement the function. For a focused start:

```powershell
python -m unittest -v test_optimizer.TestOptimizer.test_best_combination
```

Ask for pseudocode or a review when you finish a stage.
