"""Automated mypy --strict fixer for common patterns."""

import ast
import re
import sys
from pathlib import Path


def fix_file(filepath: str) -> int:
    """Fix common mypy issues in a file. Returns number of changes."""
    path = Path(filepath)
    if not path.exists():
        return 0
    content = path.read_text(encoding="utf-8")
    original = content
    lines = content.split("\n")

    # 1. Add `# type: ignore[unreachable]` after `raise ImportError` in import guards
    new_lines = []
    for i, line in enumerate(lines):
        new_lines.append(line)
        if re.search(r"raise\s+ImportError", line):
            # Check if there's already a type: ignore on this line
            if "type: ignore" not in line:
                lines[i] = line + "  # type: ignore[unreachable]"

    content = "\n".join(lines)

    # 2. Parse and fix AST-level issues
    try:
        tree = ast.parse(content)
    except SyntaxError:
        return 0

    fixer = MyPyFixer(content)
    fixer.visit(tree)
    content = fixer.result

    if content != original:
        path.write_text(content, encoding="utf-8")
        return 1
    return 0


class MyPyFixer(ast.NodeTransformer):
    def __init__(self, source: str):
        self.source = source
        self.lines = source.split("\n")
        self.result = source
        self.modified = set()

    def _add_type_ignore(self, lineno: int, code: str):
        """Add type: ignore comment to line if not present."""
        idx = lineno - 1
        if idx in self.modified:
            return
        line = self.lines[idx]
        if f"# type: ignore[{code}]" not in line and "# type: ignore" not in line:
            # Check if this is inside a comment
            if "#" not in line.split('"')[0] if '"' in line else "#" not in line:
                self.lines[idx] = line.rstrip() + f"  # type: ignore[{code}]"
                self.modified.add(idx)

    def visit_FunctionDef(self, node):
        # Add -> None for __init__ and functions without return annotation
        if node.name == "__init__" and node.returns is None:
            self._add_return_type(node, "None")
        elif node.name == "__new__" and node.returns is None:
            self._add_return_type(node, "object")
        return self.generic_visit(node)

    def _add_return_type(self, node, type_str: str):
        """Add return type annotation to function."""
        # Find the def line and add -> type_str
        for i in range(node.lineno - 1, len(self.lines)):
            line = self.lines[i]
            if line.strip().startswith("def ") or "def " in line:
                if "->" not in line and line.strip().endswith(":"):
                    # Add return type before the colon
                    indent = len(line) - len(line.lstrip())
                    new_line = line[: len(line) - 1].rstrip() + f" -> {type_str}:"
                    self.lines[i] = new_line
                    self.modified.add(i)
                    return
                elif "->" not in line:
                    # Multi-line def - find the line with the colon
                    continue
                else:
                    return


def main():
    src_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("src")
    changes = 0
    for path in sorted(src_dir.rglob("*.py")):
        if "__pycache__" in str(path):
            continue
        try:
            changes += fix_file(str(path))
        except Exception as e:
            print(f"Error processing {path}: {e}", file=sys.stderr)
    print(f"Fixed {changes} files")


if __name__ == "__main__":
    main()
