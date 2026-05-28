#!/usr/bin/env python3
import ast
import sys
from pathlib import Path

MAX_MODULE_LINES = 800
MAX_CLASSES = 10
MAX_FUNCTIONS = 20
MAX_DIRECTORY_DEPTH = 5
MAX_MODULES_PER_PACKAGE = 15

ROOT = Path.cwd()
EXCLUDED_PATH_PARTS = {
    ".git",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "hatchery.egg-info",
}


def is_excluded_path(path: Path) -> bool:
    """Return True when the file path belongs to tooling or virtualenv directories."""
    return any(part in EXCLUDED_PATH_PARTS for part in path.parts)


def count_classes_and_functions(tree: ast.AST) -> tuple[int, int]:
    """Return the number of class and function definitions in an AST tree."""
    classes = sum(isinstance(node, ast.ClassDef) for node in ast.walk(tree))
    functions = sum(isinstance(node, ast.FunctionDef) for node in ast.walk(tree))
    return classes, functions


def check_module(path: Path) -> list[str]:
    """Return a list of structure violation messages for a Python module file."""
    errors = []
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, FileNotFoundError) as exc:
        errors.append(f"{path}: failed to read file ({exc})")
        return errors

    lines = text.count("\n") + 1
    if lines > MAX_MODULE_LINES:
        errors.append(f"{path}: exceeds max module size ({lines} > {MAX_MODULE_LINES})")

    try:
        tree = ast.parse(text)
    except SyntaxError:
        return errors

    classes, functions = count_classes_and_functions(tree)

    if classes > MAX_CLASSES:
        errors.append(f"{path}: too many classes ({classes} > {MAX_CLASSES})")

    if functions > MAX_FUNCTIONS:
        errors.append(f"{path}: too many functions ({functions} > {MAX_FUNCTIONS})")

    return errors


def check_directory_depth(path: Path) -> list[str]:
    """Return a list of structure violation messages for a Python directory depth."""
    try:
        depth = len(path.relative_to(ROOT).parts)
    except ValueError:
        return []
    if depth > MAX_DIRECTORY_DEPTH:
        return [
            f"{path}: exceeds max directory depth ({depth} > {MAX_DIRECTORY_DEPTH})"
        ]
    return []


def check_package_module_count(path: Path) -> list[str]:
    """Return a list of structure violation messages for a Python package module."""
    if not path.is_dir():
        return []
    modules = [p for p in path.iterdir() if p.suffix == ".py"]
    if len(modules) > MAX_MODULES_PER_PACKAGE:
        return [
            f"{path}: too many modules ({len(modules)} > {MAX_MODULES_PER_PACKAGE})"
        ]
    return []


def main() -> int:
    """Entry point for structure checks."""
    errors = []

    # Pre-commit passes filenames as arguments
    filenames = [Path(f) for f in sys.argv[1:]]

    # If no files passed → success (pre-commit standard)
    if not filenames:
        print("Structure checks passed.")
        return 0

    for path in filenames:
        if not path.exists():
            continue
        if path.suffix != ".py":
            continue
        if is_excluded_path(path):
            continue

        errors.extend(check_module(path))
        errors.extend(check_directory_depth(path.parent))
        errors.extend(check_package_module_count(path.parent))

    if errors:
        print("Structure violations detected:")
        for e in errors:
            print(e)
        sys.exit(1)

    print("Structure checks passed.")
    return 0


if __name__ == "__main__":
    main()
