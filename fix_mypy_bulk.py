"""Bulk fixer for common mypy --strict errors."""

import re
from pathlib import Path


def fix_file(path: Path) -> int:
    content = path.read_text(encoding="utf-8")
    original = content
    lines = content.split("\n")
    changed = False

    # 1. Fix `raise ImportError(...)` -> add `# type: ignore[unreachable]`
    new_lines = []
    for line in lines:
        if re.search(r"raise\s+ImportError", line) and "type: ignore" not in line:
            line = line.rstrip() + "  # type: ignore[unreachable]"
            changed = True
        new_lines.append(line)
    lines = new_lines

    # 2. Fix `import somemodule` for known untyped libs -> add `# type: ignore[import-untyped]`
    # Check each import line
    for i, line in enumerate(lines):
        m = re.match(
            r"^(import\s+(pywinauto|onnxruntime|sounddevice|pygetwindow|pyautogui|aiosqlite|playwright|pynput))",
            line,
        )
        if m and "type: ignore" not in line:
            lines[i] = line.rstrip() + "  # type: ignore[import-untyped]"
            changed = True
        m2 = re.match(
            r"^(from\s+(pywinauto|onnxruntime|sounddevice|pygetwindow|pyautogui|aiosqlite|playwright|pynput)\s+import)",
            line,
        )
        if m2 and "type: ignore" not in line:
            lines[i] = line.rstrip() + "  # type: ignore[import-untyped]"
            changed = True

    # 3. Fix `def __init__(...)` without `-> None`
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("def __init__") and "->" not in stripped:
            # Find the colon at end and add -> None
            if stripped.endswith(":"):
                indent = line[: len(line) - len(line.lstrip())]
                lines[i] = indent + stripped[:-1] + " -> None:"
                changed = True

    content = "\n".join(lines)
    if content != original:
        path.write_text(content, encoding="utf-8")
        return 1
    return 0


def main():
    src = Path("src")
    count = 0
    for path in sorted(src.rglob("*.py")):
        if "__pycache__" in str(path):
            continue
        try:
            count += fix_file(path)
        except Exception as e:
            print(f"ERR {path}: {e}")
    print(f"Fixed {count} files")


if __name__ == "__main__":
    main()
