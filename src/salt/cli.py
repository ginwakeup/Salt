import sys

import typer

from pathlib import Path

from pex.bin.pex import main as pex_main


app = typer.Typer(help="Salt - Portable Python task scheduler builder")


@app.command()
def main(
    project_path: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True, readable=True,
                                       help="Path to the Python project directory (containing pyproject.toml)")
):
    pyproject_file = project_path / "pyproject.toml"
    if not pyproject_file.exists():
        typer.echo(f"Error: No pyproject.toml found at {pyproject_file}")
        raise typer.Exit(code=1)

    build_output = (pyproject_file.parent / "build").absolute()
    typer.echo(f"Building project into executable...")

    sys.argv = [
        "pex",
        "requests",  # example requirement
        "-o", f"{build_output}/main.pex",
        "-e", f"{project_path.name}.main:main"
    ]

    pex_main()
    typer.echo(f"Build succeeded! Executable generated -> {project_path}/main.pex.")


if __name__ == "__main__":
    app()
