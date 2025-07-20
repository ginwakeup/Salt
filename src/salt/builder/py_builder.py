import glob
import pathlib
import subprocess
import sys

import build
import typer

from pex.bin.pex import main as pex_main
from loguru import logger


def build_pex(pyproject_path: pathlib.Path):
    """Given the path to a python project, builds it into a .pex file using pex."""
    pyproject_file = pyproject_path / "pyproject.toml"
    if not pyproject_file.exists():
        logger.error(f"Error: No pyproject.toml found at {pyproject_file}")
        raise typer.Exit(code=1)

    build_output = (pyproject_path / "build").resolve()
    pyproject_path = pyproject_path.resolve()
    dist_location = pyproject_path / "dist"

    logger.info(f"Building project: {pyproject_path} to: {build_output}")

    builder = build.ProjectBuilder(pyproject_path)
    builder.build('wheel', output_directory=dist_location)

    logger.info(f"Building {pyproject_path} project into executable...")
    wheel = glob.glob(f"{str(dist_location)}/**/*.whl", recursive=True).pop()

    sys.argv = [
        "pex",
        f"{wheel}",
        "-o",
        f"{build_output}/main.pex",
        "-m",
        f"{pyproject_path.name}.main:main",
    ]

    pex_main()