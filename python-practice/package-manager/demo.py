from package_manager import installation_order


if __name__ == "__main__":
    dependencies = {
        "app": ["api", "ui"],
        "api": ["core"],
        "ui": ["core"],
        "core": [],
    }
    print(installation_order(dependencies, "app"))
    # Expected: ['core', 'api', 'ui', 'app']
