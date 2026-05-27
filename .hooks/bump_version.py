#!/usr/bin/env python3
import re
from pathlib import Path

version_file = Path("hatchery/__version__.py")
text = version_file.read_text()

match = re.search(r"__version__ = \"(\d+)\.(\d+)\.(\d+)\"", text)
major, minor, patch = map(int, match.groups())
patch += 1

new_version = f'__version__ = "{major}.{minor}.{patch}"\n'
version_file.write_text(new_version)
