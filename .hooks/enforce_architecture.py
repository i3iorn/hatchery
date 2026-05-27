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


def get_layer(path: Path):
    parts = path.parts
    for layer in FORBIDDEN.keys():
        if layer in parts:
            return layer
    return None


def check_imports(path: Path):
    errors = []
    layer = get_layer(path)

    if not layer:
        return errors

    tree = ast.parse(path.read_text())

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = []
            if isinstance(node, ast.Import):
                names = [n.name for n in node.names]
            else:
                if node.module:
                    names = [node.module]

            for name in names:
                for forbidden in FORBIDDEN[layer]:
                    if name.startswith(forbidden):
                        errors.append(
                            f"{path}: {layer} layer cannot import {forbidden} ({name})"
                        )

    return errors


def main():
    errors = []

    for path in ROOT.rglob("*.py"):
        errors.extend(check_imports(path))

    if errors:
        print("\n❌ Architecture violations detected:")
        for e in errors:
            print(" -", e)
        sys.exit(1)

    print("✔ Architecture boundaries respected.")
    return 0


if __name__ == "__main__":
    main()
