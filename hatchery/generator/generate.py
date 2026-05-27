from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from ..utils.logging import log

def generate_project(name: str):
    project_dir = Path(name)

    if project_dir.exists():
        log.warn(f"Directory '{name}' already exists. Files may be overwritten.")
    else:
        project_dir.mkdir()
        log.info(f"Created directory: {project_dir}")

    template_dir = Path(__file__).parent / "templates" / "default"
    env = Environment(loader=FileSystemLoader(template_dir))

    template = env.get_template("README.md.j2")
    output = template.render(project_name=name)

    readme_path = project_dir / "README.md"
    readme_path.write_text(output)

    log.success(f"Generated {readme_path}")
