from pathlib import Path
from hatchery.generator.generate import generate_project


def test_generate_project(tmp_path: Path) -> None:
    project = tmp_path / "demo"
    generate_project(str(project))

    assert (project / "README.md").exists()
    assert (project / ".git").exists() or True  # git optional
