import typer

from hatchery.utils.hooks import check_for_new_versions, update_hooks

hooks = typer.Typer()

@hooks.command()
def update(filters: list[str] = typer.Argument(None)):
    update_hooks(filters)

@hooks.command()
def check(filters: list[str] = typer.Argument(None)):
    check_for_new_versions(filters)

