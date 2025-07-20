import typer
import grpc

from pathlib import Path

from salt.builder import py_builder
from salt.utils.grpc import codegen

app = typer.Typer()


@app.command()
def build(
    path: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=False,
        dir_okay=True,
        readable=True,
        help="Path to the Python project directory (containing pyproject.toml)",
    )
):
    py_builder.build_pex(path)


@app.command()
def generate_server_code(
    proto_path: Path = typer.Argument(
        ..., exists=True, file_okay=False, dir_okay=True, readable=True
    ),
    output_dir: Path = typer.Argument(
        ..., exists=False, file_okay=False, dir_okay=True, readable=True
    ),
):
    """Generates gRPC code."""
    codegen.generate_code(proto_path, output_dir)


@app.command()
def workflow_service():
    """Starts the workflow service."""
    from salt.backend.workflow_service import workflow_service

    workflow_service.serve()


@app.command()
def register_workflow(
    path: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=True,
        dir_okay=True,
        readable=True,
        help="Path to the project directory (e.g. containing pyproject.toml)",
    )
):
    """Given a path to a Project (.csproj or pyproject.toml), it builds and registers it to the Workflow Server."""
    from salt.backend.workflow_service.workflow_pb2 import WorkflowBinaryChunk
    from salt.backend.workflow_service.workflow_pb2_grpc import WorkflowStub

    def request_generator(file_path: pathlib.Path):
        with open(file_path, "rb") as f:
            chunk_size = 1024 * 1024  # 1MB
            first = True
            while chunk := f.read(chunk_size):
                yield WorkflowBinaryChunk(
                    workflow_id="test",
                    chunk=chunk
                )
                first = False

    with grpc.insecure_channel('localhost:50051') as channel:
        response = WorkflowStub(channel=channel).PostWorkflow(request_generator(path))
        print(response.message)


if __name__ == '__main__':
    import pathlib

    register_workflow(pathlib.Path(r"/Users/Iacopo/Documents/PyCharm/Salt/Salt/examples/python-dag/build/main.pex"))