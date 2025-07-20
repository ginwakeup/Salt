import glob

import grpc

from pathlib import Path

from salt.backend.workflow_service.workflow_pb2 import Workflow
from salt.backend.workflow_service.workflow_pb2_grpc import WorkflowServiceStub

from loguru import logger


def register_workflow(path: Path):
    """Given a path to a python or C# project, will take care of uploading its artifact to the backend workflow service."""
    def request_generator(file_path: Path):
        with open(file_path, "rb") as f:
            chunk_size = 1024 * 1024  # 1MB
            first = True
            while chunk := f.read(chunk_size):
                yield Workflow(
                    workflow_id="test",
                    chunk=chunk,
                    owner="meself" # TODO this info should be extracted from a metadata file
                )
                first = False

    # Ensure the build folder exists and contains either a valid executable or pex file.

    # TODO support remote server
    # TODO support different kind of projects
    logger.info(f"Making sure the build folder exists...")
    pex = glob.glob(f"{str(path)}/**/*.pex", recursive=True)
    if not pex:
        raise Exception("No build artifacts found! Make sure you build your project first using `salt build <path>`.")

    with grpc.insecure_channel("localhost:50051") as channel:
        response = WorkflowServiceStub(channel=channel).RegisterWorkflow(request_generator(pex.pop()))
        logger.info(response.message)