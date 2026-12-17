"""0/1 knapsack practice. Fill the TODOs; keep the public interface."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Campaign:
    campaign_id: str
    cost: int
    expected_return: int


@dataclass
class OptimizationResult:
    selected_ids: list[str]
    total_cost: int
    total_return: int


def optimize_campaigns(
    campaigns: list[Campaign],
    budget: int,
) -> OptimizationResult:
    """Maximize return under budget; select each campaign at most once.

    Validate before computing:
    - Budget: nonnegative integer, excluding bool.
    - Costs: positive integers, excluding bool.
    - Returns: nonnegative integers, excluding bool.
    - IDs: nonempty strings, unique across the input.
    Raise ValueError for invalid fields. Assume a list of Campaign objects.

    On equal take/skip returns, skip the current campaign. Return selected
    IDs in original input order. Do not modify the input.
    """
    # TODO 1: validate budget, campaign fields, and duplicate IDs.
    if budget < 0:
        raise ValueError

    campaign_ids = []


    for campaign in campaigns:

        if not isinstance(campaign.campaign_id, str) or not campaign.campaign_id.strip():
            raise ValueError
        campaign_ids.append(campaign.campaign_id)

        if campaign.cost <= 0:
            raise ValueError
        if campaign.expected_return < 0:
            raise ValueError
        

    if len(campaign_ids) != len(set(campaign_ids)):
        raise ValueError



    

    
    # TODO 2: build independent DP rows.
    # dp[i][b] = best return using the first i campaigns, with budget <= b.
    n = len(campaigns)
    dp = [[0] * (budget+1) for _ in range(n+1)]

    # TODO 3: fill the table using the take/skip recurrence.
    for i in range(1, n+1):
        campaign = campaigns[i-1]

        for b in range(0, budget+1):
            skip = dp[i-1][b]

            dp[i][b] = skip

            if campaign.cost <= b:
                take = campaign.expected_return + dp[i-1][b-campaign.cost]

                if take>skip:
                    dp[i][b] = take

    
    # TODO 4: walk backward through the table to reconstruct selections.
    # Include a campaign only if dp[i][b] > dp[i - 1][b].

    selected = []

    total_cost = 0

    remainining_budget = budget

    for i in range(n, 0 , -1):
        if dp[i][remainining_budget] > dp[i-1][remainining_budget]:
            campaign = campaigns[i-1]

            selected.append(campaign.campaign_id)
            total_cost+=campaign.cost
            remainining_budget-=campaign.cost

    selected.reverse()

    total_return = dp[n][budget]

    # TODO 5: restore input order and return an OptimizationResult.
    order = OptimizationResult(selected_ids=selected, total_cost=total_cost, total_return=total_return)

    return order
