import os
import json

try:
    import yaml
except ImportError:
    yaml = None


def build_tree(path, ignore=None):
    """Recursively build a dictionary of directory structure."""
    if ignore is None:
        ignore = {
            ".git",
            ".idea",
            "__pycache__",
            ".venv",
            ".mypy_cache",
            ".pytest_cache",
            "node_modules",
            ".DS_Store",
            "infra",
        }

    tree = {}
    for entry in sorted(os.listdir(path)):
        if entry in ignore:
            continue
        full_path = os.path.join(path, entry)
        if os.path.isdir(full_path):
            tree[entry] = build_tree(full_path, ignore)
        else:
            tree.setdefault("__files__", []).append(entry)
    return tree


if __name__ == "__main__":
    # Determine paths relative to project root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, os.pardir))
    docs_dir = os.path.join(project_root, "documentations")

    os.makedirs(docs_dir, exist_ok=True)

    # Build the tree starting from the project root
    structure = build_tree(project_root)

    # Export to YAML (if PyYAML installed)
    yaml_path = os.path.join(docs_dir, "project_structure.yaml")
    json_path = os.path.join(docs_dir, "project_structure.json")

    if yaml:
        with open(yaml_path, "w", encoding="utf-8") as f:
            yaml.dump(structure, f, allow_unicode=True, sort_keys=False)
        print(f"✅ YAML structure exported to: {yaml_path}")

    # Always export JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(structure, f, indent=2, ensure_ascii=False)
    print(f"✅ JSON structure exported to: {json_path}")
