#!/usr/bin/env python3
# pylint: disable=duplicate-code
import ast
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path

COVERAGE_THRESHOLD = 90
EXCLUDED_PATH_PARTS = {
    ".git",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "hatchery.egg-info",
}


def read_python_source(path: Path) -> str:
    """Read a Python source file using UTF-8 encoding."""
    return path.read_text(encoding="utf-8")


def is_excluded_path(path: Path) -> bool:
    """Return True when the file path belongs to tooling or virtualenv directories."""
    return any(part in EXCLUDED_PATH_PARTS for part in path.parts)


def find_todo_comments(path: Path) -> list[str]:
    """Return TODO marker matches from Python comment tokens in a file."""
    source = read_python_source(path)
    matches: list[str] = []
    todo_pattern = re.compile(r"#\s*TODO(?:\s*[:(\[]|\s+\w)", re.IGNORECASE)

    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT and todo_pattern.search(token.string):
            matches.append(f"{path}:{token.start[0]} - {token.string.strip()}")

    return matches


def _node_imports_module(node: ast.AST, modules: list[str]) -> bool:
    """Return True if a single AST node imports any of the given module names."""
    if isinstance(node, ast.Import):
        names = [alias.name for alias in node.names]
        return any(m == n or m.startswith(n + ".") for m in modules for n in names)
    if isinstance(node, ast.ImportFrom) and node.module:
        return any(node.module == m or node.module.startswith(m + ".") for m in modules)
    return False


def _test_file_imports_modules(test_file: Path, modules: list[str]) -> bool:
    """Return True if a test file imports any of the given module names."""
    try:
        tree = ast.parse(read_python_source(test_file))
    except (SyntaxError, UnicodeDecodeError):
        return False
    return any(_node_imports_module(node, modules) for node in ast.walk(tree))


def find_imported_tests(modules: list[str]) -> list[str]:
    """Return a list of test files that import any of the given modules."""
    test_files = list(Path("tests").rglob("test_*.py"))
    return [str(tf) for tf in test_files if _test_file_imports_modules(tf, modules)]


def to_module_name(path: Path) -> str:
    """Convert a file path to a Python module name."""
    try:
        rel = path.relative_to(Path.cwd())
    except ValueError:
        rel = path
    return ".".join(rel.with_suffix("").parts)


def run_tests(test_files: list[str]) -> tuple[int, str]:
    """Run pytest and return the exit code and combined output."""
    cmd = ["pytest", "--maxfail=1", "--disable-warnings", "-q", *test_files]
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    return result.returncode, result.stdout


def run_coverage(test_files: list[str]) -> tuple[int, str]:
    """Run coverage and return the total percentage and report output."""
    result = subprocess.run(
        ["coverage", "run", "-m", "pytest", *test_files],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=True,
    )
    if result.returncode != 0:
        return 0, result.stdout

    report = subprocess.run(
        ["coverage", "report"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    for line in report.stdout.splitlines():
        if "TOTAL" in line:
            return int(line.split()[-1].replace("%", "")), report.stdout
    return 0, report.stdout


def check_todos() -> list[str]:
    """Scan repository Python files for TODO comments."""
    todos: list[str] = []
    for path in Path.cwd().rglob("*.py"):
        if is_excluded_path(path):
            continue
        try:
            todos.extend(find_todo_comments(path))
        except UnicodeDecodeError as exc:
            print(
                f"Error: Could not read {path} with UTF-8 encoding: {exc}. "
                "Save source files as UTF-8."
            )
            raise
    return todos


def _resolve_test_files(modules: list[str]) -> list[str]:
    """Return the set of test files to run for the given modules."""
    if not modules:
        return ["tests"]
    matched = find_imported_tests(modules)
    if not matched:
        print("No matching tests found; running full test suite.")
        return ["tests"]
    return matched


def _enforce_no_todos() -> None:
    """Print TODO locations and exit with code 1 if any are found."""
    todos = check_todos()
    if todos:
        print("TODOs found:")
        for t in todos:
            print(t)
        sys.exit(1)


def _enforce_tests_pass(test_files: list[str]) -> None:
    """Run tests and exit with code 1 if any fail."""
    code, output = run_tests(test_files)
    if code != 0:
        print("Tests failed:")
        print(output)
        sys.exit(1)


def _enforce_coverage(test_files: list[str]) -> None:
    """Run coverage and exit with code 1 if below the threshold."""
    if not test_files:
        return
    pct, cov_output = run_coverage(test_files)
    if pct < COVERAGE_THRESHOLD:
        print(f"Coverage too low: {pct}% < {COVERAGE_THRESHOLD}%")
        print(cov_output)
        sys.exit(1)


def main() -> None:
    """Enforce that all tests pass, coverage is above threshold, and no TODOs remain."""
    files = [
        Path(f)
        for f in sys.argv[1:]
        if Path(f).suffix == ".py" and ".hooks" not in f and Path(f).is_file()
    ]

    if files:
        modules = [to_module_name(f) for f in files if f.exists()]
        test_files = _resolve_test_files(modules)

        _enforce_no_todos()
        _enforce_tests_pass(test_files)
        _enforce_coverage(test_files)

    print("Tests, coverage, and TODO checks passed.")


if __name__ == "__main__":
    main()
