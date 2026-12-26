# Package installation order

One function, one DFS helper. Aim for 15 minutes.

Fill in `dfs` in `package_manager.py`. No classes, setup, or external packages.

Input: a dictionary mapping package names to dependency lists, plus a target.
Output: the packages needed by that target, with dependencies first.

```python
dependencies = {
    "app": ["api", "ui"],
    "api": ["core"],
    "ui": ["core"],
    "core": [],
}
# installation_order(dependencies, "app")
# ['core', 'api', 'ui', 'app']
```

Rules:

- Visit dependencies in their listed order. No alphabetical sorting.
- Append a package only after its dependencies.
- Include each package once, including the target.
- Raise ValueError for missing packages or cycles reachable from the target.
- Ignore unrelated packages, even if they contain errors.
- Do not change the input dictionary or lists.
- Assume string names and lists of string dependencies. No extra field validation.

Use two sets: `visiting` tracks the current recursion path (cycle detection);
`visited` tracks completed packages (avoids repeating work).

From this folder:

```powershell
python demo.py
python -m unittest -v
```

The starter intentionally raises NotImplementedError until you fill in dfs.
Target time: O(V + E); extra space: O(V), for the reachable graph.
