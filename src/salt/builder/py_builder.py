import pathlib
import sys

import typer

from pex.bin.pex import main as pex_main
from loguru import logger


def build_pex(pyproject_path: pathlib.Path):
    """Given the path to a python project, builds it into a .pex file using pex."""
    pyproject_file = pyproject_path / "pyproject.toml"
    if not pyproject_file.exists():
        logger.error(f"Error: No pyproject.toml found at {pyproject_file}")
        raise typer.Exit(code=1)

    build_output = (pyproject_path / "build").absolute()
    logger.info(f"Building project: {pyproject_path} to: {build_output}")

    logger.info(f"pyproject_path project into executable...")

    sys.argv = [
        "pex",
        "requests",  # example requirement
        "-o",
        f"{build_output}/main.pex",
        "-e",
        f"{pyproject_path.name}.main:main",
    ]

    pex_main()