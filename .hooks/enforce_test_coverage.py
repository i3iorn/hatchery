#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

COVERAGE_THRESHOLD = 90


def run_tests():
    result = subprocess.run(
        ["pytest", "--maxfail=1", "--disable-warnings", "-q"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    return result.returncode, result.stdout


def run_coverage():
    result = subprocess.run(
        ["coverage", "run", "-m", "pytest"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if result.returncode != 0:
        return 0, result.stdout

    report = subprocess.run(
        ["coverage", "report"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    for line in report.stdout.splitlines():
        if "TOTAL" in line:
            pct = int(line.split()[-1].replace("%", ""))
            return pct, report.stdout

    return 0, report.stdout


def check_todos():
    todos = []
    for path in Path.cwd().rglob("*.py"):
        for i, line in enumerate(path.read_text().splitlines(), start=1):
            if "TODO" in line:
                todos.append(f"{path}:{i} - {line.strip()}")
    return todos


def main():
    # Check TODOs
    todos = check_todos()
    if todos:
        print("❌ TODOs found:")
        for t in todos:
            print(" -", t)
        sys.exit(1)

    # Run tests
    code, output = run_tests()
    if code != 0:
        print("❌ Tests failed:")
        print(output)
        sys.exit(1)

    # Coverage
    pct, cov_output = run_coverage()
    if pct < COVERAGE_THRESHOLD:
        print(f"❌ Coverage too low: {pct}% < {COVERAGE_THRESHOLD}%")
        print(cov_output)
        sys.exit(1)

    print("✔ Tests, coverage, and TODO checks passed.")
    return 0


if __name__ == "__main__":
    main()
