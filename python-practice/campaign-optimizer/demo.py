from optimizer import Campaign, optimize_campaigns


if __name__ == "__main__":
    campaigns = [
        Campaign("email", 3, 5),
        Campaign("search", 4, 6),
        Campaign("social", 2, 3),
    ]
    result = optimize_campaigns(campaigns, budget=6)
    print(result)
    # Expected: selected_ids=['search', 'social'], total_cost=6, total_return=9
