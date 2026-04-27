from pathlib import Path

IGNORE_DIRS = {".venv", ".git", "__pycache__"}

def generate_tree(path: Path, prefix: str = ""):
    """Recursively generates a tree structure of the given directory."""
    lines = []
    entries = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))

    for i, entry in enumerate(entries):
        if entry.name in IGNORE_DIRS:
            continue

        connector = "├── " if i < len(entries) - 1 else "└── "
        lines.append(f"{prefix}{connector}{entry.name}")

        if entry.is_dir():
            extension = "│   " if i < len(entries) - 1 else "    "
            lines.extend(generate_tree(entry, prefix + extension))
    return lines


root = Path.cwd()
tree_lines = generate_tree(root)

with open("tree.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(tree_lines)) 