"""Remove unused # type: ignore comments from specific files."""

import re
from pathlib import Path

files_to_lines = {
    "src\\core\\import_guard.py": 59,
    "src\\adaptation\\strategy_store.py": 25,
    "src\\api\\websocket.py": [50, 56, 82],
    "src\\core\\database.py": 4,
    "src\\automation\\browser.py": [37, 57, 66, 75, 86, 91, 97, 101],
    "src\\api\\http.py": 95,
}


def remove_ignore_at_line(filepath: str, lineno: int) -> bool:
    path = Path(filepath)
    content = path.read_text(encoding="utf-8")
    lines = content.split("\n")
    idx = lineno - 1
    if idx >= len(lines):
        return False
    old_line = lines[idx]
    new_line = re.sub(r"\s*# type: ignore\[[^\]]*\](?:  # noqa: E501)?\s*", "", old_line)
    new_line = re.sub(r"\s{2,}", " ", new_line).strip()
    if new_line != old_line:
        lines[idx] = new_line
        path.write_text("\n".join(lines), encoding="utf-8")
        return True
    return False


def main():
    for filepath in files_to_lines:
        lines = files_to_lines[filepath]
        if isinstance(lines, int):
            lines = [lines]
        for lineno in reversed(sorted(lines)):
            try:
                remove_ignore_at_line(filepath, lineno)
            except Exception as e:
                print(f"ERR {filepath}:{lineno}: {e}")


if __name__ == "__main__":
    main()
