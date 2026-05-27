import typer
from .hooks import hooks
from hatchery.generator.generate import generate_project
from hatchery.utils.logging import log

app = typer.Typer()
app.add_typer(hooks, name="hooks")

@app.command()
def make(name: str):
    log.info(f"Creating project '{name}'...")
    generate_project(name)
    log.success(f"Project '{name}' created.")