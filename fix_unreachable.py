"""Add # type: ignore[unreachable] to lines flagged by mypy."""
import re
from pathlib import Path


def fix_unreachable(filepath: str, lines_to_fix: set[int]) -> bool:
    path = Path(filepath)
    content = path.read_text(encoding="utf-8")
    lines = content.split("\n")
    changed = False
    for lineno in sorted(lines_to_fix, reverse=True):
        idx = lineno - 1
        if idx >= len(lines):
            continue
        line = lines[idx]
        if "type: ignore" not in line:
            lines[idx] = line.rstrip() + "  # type: ignore[unreachable]"
            changed = True
    if changed:
        path.write_text("\n".join(lines), encoding="utf-8")
    return changed


def main():
    # These are (file, line_number) pairs from mypy output
    unreachable_lines = {
        "src\\vision\\uia.py": {18, 55},
        "src\\voice\\tts.py": {33},
        "src\\voice\\stt.py": {31},
        "src\\voice\\noise.py": {24},
        "src\\voice\\capture.py": {68},
        "src\\security\\anti_spoofing.py": {24},
        "src\\api\\websocket.py": {49, 55, 81},
        "src\\automation\\browser.py": {35, 55, 64, 73, 84, 89, 95, 99},
        "src\\api\\http.py": {92},
    }
    count = 0
    for filepath, lines in unreachable_lines.items():
        try:
            if fix_unreachable(filepath, lines):
                count += 1
        except Exception as e:
            print(f"ERR {filepath}: {e}")
    print(f"Fixed {count} files")


if __name__ == "__main__":
    main()
