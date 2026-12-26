"""15-minute DFS exercise. Fill in dfs; no classes or dependencies needed."""


def installation_order(
    dependencies: dict[str, list[str]],
    target: str,
) -> list[str]:
    """Dependencies first, each package once, in listed DFS order.

    Raise ValueError for reachable missing packages or cycles.
    Ignore unrelated packages. Do not modify the input.
    """
    visiting = set()  # Packages on the current recursion path.
    visited = set()   # Fully processed packages.
    order = []

    def dfs(package: str) -> None:
        # TODO 1: missing package -> raise ValueError.
        if package not in dependencies.keys():
            raise ValueError
        # TODO 2: already visited -> return.
        if package in visited:
            return
        # TODO 3: currently visiting -> raise ValueError (cycle).
        if package in visiting:
            raise ValueError
        # TODO 4: add package to visiting.
        visiting.add(package)
        # TODO 5: call dfs for each dependency, in listed order.
        for dependency in dependencies[package]:
            dfs(dependency)
        # TODO 6: remove from visiting and add to visited.
        visiting.remove(package)
        visited.add(package)
        # TODO 7: append package to order AFTER its dependencies.
        order.append(package)

    dfs(target)
    return order
