"""Project generation workflow for Hatchery."""

from __future__ import annotations

import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, TemplateError

from hatchery.exceptions import (
    ErrorCode,
    ProjectNameError,
    TemplateRenderError,
)
from hatchery.utils.filesystem import write_file
from hatchery.utils.git import init_repo
from hatchery.utils.logging import log
from hatchery.utils.precommit import install_hooks
from hatchery.utils.venv import create_venv

_PROJECT_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_\-]+$")


def _validate_project_name(name: str) -> str:
    """Validate the project name and return it if valid.

    Args:
        name: Proposed project name.

    Returns:
        The validated project name.

    Raises:
        ProjectNameError: If the name is invalid.

    """
    if not name:
        raise ProjectNameError(
            {ErrorCode.INVALID_PROJECT_NAME, ErrorCode.EMPTY_VALUE},
            {
                "detail": "Project name cannot be empty.",
                "project_name": name,
            },
        )

    if not _PROJECT_NAME_PATTERN.fullmatch(name):
        raise ProjectNameError(
            {ErrorCode.INVALID_PROJECT_NAME, ErrorCode.INVALID_CHARACTERS},
            {
                "detail": (
                    "Project name may only contain letters, digits, underscores, and "
                    "hyphens."
                ),
                "project_name": name,
                "pattern": _PROJECT_NAME_PATTERN.pattern,
            },
        )

    return name


def generate_project(
    name: str,
    *,
    git: bool = True,
    hooks: bool = True,
    venv: bool = False,
) -> None:
    """Generate the project files and optionally set up git, hooks, and venv."""
    project_dir = Path(name)
    project_name = _validate_project_name(project_dir.name)
    project_dir.mkdir(exist_ok=True)

    template_dir = Path(__file__).parent / "templates" / "default"
    env = Environment(loader=FileSystemLoader(template_dir), autoescape=True)

    for template_path in template_dir.rglob("*.j2"):
        rel = template_path.relative_to(template_dir)
        target = project_dir / rel.with_suffix("")
        try:
            template = env.get_template(rel.as_posix())
            content = template.render(project_name=project_name)
        except TemplateError as exc:
            raise TemplateRenderError(
                {ErrorCode.TEMPLATE_RENDER_FAILED},
                {
                    "detail": "Failed to render project template.",
                    "template": str(rel),
                    "project_name": project_name,
                    "error": str(exc),
                },
            ) from exc
        write_file(target, content)

    if git:
        init_repo(project_dir)
        log.success("Initialized git repository.")

    if hooks:
        install_hooks(project_dir)
        log.success("Installed pre-commit hooks.")

    if venv:
        create_venv(project_dir)
        log.success("Created virtual environment.")

    log.success(f"Project '{project_name}' created successfully.")
