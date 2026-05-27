import typer
from .generator.generate import generate_project
from .utils.logging import log
from .utils.update import check_for_new_versions

app = typer.Typer()

@app.command()
def make(name: str):
    log.info(f"Creating project '{name}'...")
    generate_project(name)
    log.success(f"Project '{name}' created.")

@app.command()
def update_hooks(filters: list[str] = typer.Argument(None)):
    from .utils.update import update_hooks
    update_hooks(filters)

@app.command()
def check_hooks(filters: list[str] = typer.Argument(None)):
    check_for_new_versions(filters)

