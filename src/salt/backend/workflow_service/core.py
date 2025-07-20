import os
import glob

import grpc

from pathlib import Path

from salt.backend.workflow_service.workflow_pb2 import WorkflowBinaryChunk
from salt.backend.workflow_service.workflow_pb2_grpc import WorkflowStub

from loguru import logger


def register_workflow(path: Path):
    """Given a path to a python or C# project, will take care of uploading its artifact to the backend workflow service."""
    def request_generator(file_path: Path):
        with open(file_path, "rb") as f:
            chunk_size = 1024 * 1024  # 1MB
            first = True
            while chunk := f.read(chunk_size):
                yield WorkflowBinaryChunk(
                    workflow_id="test",
                    chunk=chunk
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

        response = WorkflowStub(channel=channel).PostWorkflow(request_generator(pex.pop()))
        print(response.message)