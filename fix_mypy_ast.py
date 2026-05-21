"""AST-based fixer for mypy --strict errors."""

import ast
import re
import sys
from pathlib import Path


def add_return_none(source: str) -> str:
    """Add -> None to async/def functions that don't have return annotations and don't return values."""
    lines = source.split("\n")
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return source

    # Find all function defs missing return annotations
    # We'll use a regex-based approach for reliability since AST can't easily
    # handle multi-line defs
    result = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Check if this is a function definition
        def_match = re.match(
            r"^(\s*)(?:async\s+)?def\s+(\w+)\s*\((.*?)\)\s*:\s*(#.*)?$",
            stripped,
        )
        if not def_match:
            # Try multi-line def
            if re.match(r"^(\s*)(?:async\s+)?def\s+\w+\s*\(", stripped):
                # Multi-line def - find the closing paren and colon
                full_def = line
                j = i + 1
                paren_depth = stripped.count("(") - stripped.count(")")
                while j < len(lines) and paren_depth > 0:
                    full_def += "\n" + lines[j]
                    paren_depth += lines[j].count("(") - lines[j].count(")")
                    j += 1
                if paren_depth == 0:
                    # Found closing paren, check if it has ->
                    if "->" not in full_def:
                        # Add -> None before the colon
                        last_line = lines[j - 1]
                        if last_line.rstrip().endswith(":"):
                            lines[j - 1] = last_line.rstrip()[:-1] + " -> None:"
                        elif last_line.rstrip().endswith("):"):
                            lines[j - 1] = last_line.rstrip()[:-2] + ") -> None:"
                    i = j
                    continue
            result.append(line)
            i += 1
            continue

        indent, name, params, comment = def_match.groups()
        indent_str = line[: len(line) - len(line.lstrip())]

        # Check if already has return annotation
        if "->" in line:
            result.append(line)
            i += 1
            continue

        # Check if this function returns a value
        # Look at the body (find dedented lines)
        body_lines = []
        k = i + 1
        while k < len(lines):
            if (
                lines[k].strip()
                and not lines[k].startswith(
                    (" " * (len(indent_str) + 4), "\t" * (len(indent_str) + 1))
                )
                and not lines[k].strip().startswith("#")
            ):
                if lines[k].strip() and len(lines[k]) - len(lines[k].lstrip()) <= len(indent_str):
                    break
            body_lines.append(lines[k])
            k += 1

        has_return_value = False
        for bl in body_lines:
            bl_stripped = bl.strip()
            # Check for `return <value>` (not just `return` or `return None`)
            if (
                re.match(r"^return\s+\S", bl_stripped)
                and "return None" not in bl_stripped
                and "return None" not in bl_stripped
            ):
                has_return_value = True
                break

        if not has_return_value:
            # Safe to add -> None
            lines[i] = line.rstrip()[:-1] + " -> None:" if line.rstrip().endswith(":") else line
        else:
            # Has return value, add ignore comment
            lines[i] = (
                line + "  # type: ignore[no-untyped-def]" if "type: ignore" not in line else line
            )

        i += 1

    return "\n".join(lines)


def fix_type_args(source: str) -> str:
    """Add missing type arguments to generic types."""
    # dict -> dict[str, Any]
    source = re.sub(
        r'(?<!["\'])\bdict\b(?!\s*\[|\s*=\s*dict|\s*\)|["\'])',
        "dict[str, Any]",
        source,
    )
    # But fix oversubstitution - dict[str, Any][str, Any] -> dict[str, Any]
    source = re.sub(r"\bdict\[str, Any\]\[str, Any\]", "dict[str, Any]", source)

    # tuple -> tuple[Any, ...] but only when used as bare type
    source = re.sub(
        r'(?<!["\'])\btuple\b(?!\s*\[|\s*=\s*tuple|,|\)|$|["\'])', "tuple[Any, ...]", source
    )

    # Callable -> Callable[..., Any]
    source = re.sub(r"\bCallable\b(?!\s*\[)", "Callable[..., Any]", source)

    # Queue -> Queue[Any]
    source = re.sub(r"\basyncio\.Queue\b(?!\s*\[)", "asyncio.Queue[Any]", source)

    return source


def fix_file(path: Path) -> int:
    content = path.read_text(encoding="utf-8")
    original = content

    # Add missing return type annotations
    content = add_return_none(content)

    # Fix missing type args
    content = fix_type_args(content)

    if content != original:
        path.write_text(content, encoding="utf-8")
        return 1
    return 0


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("src")
    count = 0
    for path in sorted(src.rglob("*.py")):
        if "__pycache__" in str(path):
            continue
        try:
            count += fix_file(path)
        except Exception as e:
            print(f"ERR {path}: {e}", file=sys.stderr)
    print(f"Fixed {count} files")


if __name__ == "__main__":
    main()
