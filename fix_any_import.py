"""Add 'from typing import Any' to files that use 'Any' but don't import it."""

import re
from pathlib import Path


def add_any_import(filepath: str) -> bool:
    path = Path(filepath)
    content = path.read_text(encoding="utf-8")
    if "Any" not in content:
        return False
    if "from typing import Any" in content:
        return False
    if "from typing import" in content:
        # Add Any to existing typing import
        content = re.sub(
            r"^(from typing import )(.*)$",
            lambda m: f"{m.group(1)}{m.group(2)}, Any" if "Any" not in m.group(2) else m.group(0),
            content,
            count=1,
            flags=re.MULTILINE,
        )
        path.write_text(content, encoding="utf-8")
        return True
    # Add new import after existing imports
    lines = content.split("\n")
    insert_at = 0
    for i, line in enumerate(lines):
        if line.startswith("import ") or line.startswith("from "):
            insert_at = i + 1
    lines.insert(insert_at, "from typing import Any")
    path.write_text("\n".join(lines), encoding="utf-8")
    return True


def main():
    src = Path("src")
    count = 0
    for path in sorted(src.rglob("*.py")):
        if "__pycache__" in str(path):
            continue
        try:
            if add_any_import(str(path)):
                count += 1
        except Exception as e:
            print(f"ERR {path}: {e}")
    print(f"Fixed {count} files")


if __name__ == "__main__":
    main()
