#!/usr/bin/env python3
import ast
import os
import sys
from pathlib import Path

MAX_MODULE_LINES = 800
MAX_CLASSES = 10
MAX_FUNCTIONS = 20
MAX_DIRECTORY_DEPTH = 4
MAX_MODULES_PER_PACKAGE = 15

ROOT = Path.cwd()


def count_classes_and_functions(tree):
    classes = sum(isinstance(node, ast.ClassDef) for node in ast.walk(tree))
    functions = sum(isinstance(node, ast.FunctionDef) for node in ast.walk(tree))
    return classes, functions


def check_module(path: Path):
    errors = []
    text = path.read_text()
    lines = text.count("\n") + 1

    if lines > MAX_MODULE_LINES:
        errors.append(f"{path}: exceeds max module size ({lines} > {MAX_MODULE_LINES})")

    tree = ast.parse(text)
    classes, functions = count_classes_and_functions(tree)

    if classes > MAX_CLASSES:
        errors.append(f"{path}: too many classes ({classes} > {MAX_CLASSES})")

    if functions > MAX_FUNCTIONS:
        errors.append(f"{path}: too many functions ({functions} > {MAX_FUNCTIONS})")

    return errors


def check_directory_depth(path: Path):
    depth = len(path.relative_to(ROOT).parts)
    if depth > MAX_DIRECTORY_DEPTH:
        return [f"{path}: exceeds max directory depth ({depth} > {MAX_DIRECTORY_DEPTH})"]
    return []


def check_package_module_count(path: Path):
    modules = [p for p in path.iterdir() if p.suffix == ".py"]
    if len(modules) > MAX_MODULES_PER_PACKAGE:
        return [
            f"{path}: too many modules ({len(modules)} > {MAX_MODULES_PER_PACKAGE})"
        ]
    return []


def main():
    errors = []

    for path in ROOT.rglob("*.py"):
        if path.name.startswith("."):
            continue

        errors.extend(check_module(path))
        errors.extend(check_directory_depth(path.parent))

        if path.parent.is_dir():
            errors.extend(check_package_module_count(path.parent))

    if errors:
        print("\n❌ Structure violations detected:")
        for e in errors:
            print(" -", e)
        sys.exit(1)

    print("✔ Structure checks passed.")
    return 0


if __name__ == "__main__":
    main()
