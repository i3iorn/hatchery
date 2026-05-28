#!/usr/bin/env python3
import ast
import sys
from pathlib import Path

# Define forbidden import rules
FORBIDDEN = {
    "domain": ["infrastructure", "adapters"],
    "application": ["infrastructure"],
}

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


def get_layer(path: Path) -> str | None:
    """Return the architecture layer name for a path, or None if not in a layer."""
    parts = path.parts
    for layer in FORBIDDEN:
        if layer in parts:
            return layer
    return None


def _extract_import_names(node: ast.Import | ast.ImportFrom) -> list[str]:
    """Extract imported module names from an import AST node."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    return [node.module] if node.module else []


def _violation_messages(path: Path, layer: str, names: list[str]) -> list[str]:
    """Return architecture violation messages for a list of imported names."""
    messages = []
    for name in names:
        for forbidden in FORBIDDEN[layer]:
            if name.startswith(forbidden):
                messages.append(
                    f"{path}: {layer} layer cannot import {forbidden} ({name})"
                )
    return messages


def check_imports(path: Path) -> list[str]:
    """Return architecture violation messages for all imports in a Python file."""
    layer = get_layer(path)
    if not layer:
        return []
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError):
        return []
    errors: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            errors.extend(_violation_messages(path, layer, _extract_import_names(node)))
    return errors


def main() -> None:
    """Scan source files and exit with code 1 on architecture violations."""
    errors: list[str] = []
    for path in ROOT.rglob("*.py"):
        if is_excluded_path(path):
            continue
        errors.extend(check_imports(path))

    if errors:
        print("Architecture violations detected:")
        for e in errors:
            print(e)
        sys.exit(1)

    print("Architecture boundaries respected.")


if __name__ == "__main__":
    main()
