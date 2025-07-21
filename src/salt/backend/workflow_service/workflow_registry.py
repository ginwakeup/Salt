"""The workflow registry class exposes utilities to manage Workflows in the workflow table."""
import io

import redis
import boto3

from salt.backend.workflow_service import workflow_pb2

from google.protobuf.json_format import MessageToDict

from loguru import logger


MIN_PART_SIZE = 5 * 1024 * 1024  # 5MB


class WorkflowRegistry:
    def __init__(self):
        self._redis = redis.Redis(host="localhost", port=6379, db=0)
        self._s3 = boto3.client(
            "s3",
            endpoint_url="http://localhost:9000",  # or http://minio:9000 in docker-compose
            aws_access_key_id="miniadmin",
            aws_secret_access_key="miniadmin"
        )
        
    def register_workflow(self, request_iterator):
        """This method registers a user uploaded workflow in the backend registry."""
        first_chunk: workflow_pb2.Workflow = next(request_iterator)
        version = first_chunk.version or "unknown"
        key = f"{first_chunk.workflow_id}/{version}/workflow.pex"

        # Wrap iterator so we can prepend the first message
        def prepend_first():
            yield first_chunk
            yield from request_iterator

        wf_dict = MessageToDict(first_chunk, preserving_proto_field_name=True)
        wf_dict.pop("chunk")

        self._redis.hset(key, mapping=wf_dict)
        logger.info("Workflow registered in the backend.")

        if not first_chunk.paused:
            self._redis.sadd("workflow:active", key)
        if first_chunk.owner:
            self._redis.sadd(f"workflow:owner:{first_chunk.owner}", key)

        self.multipart_upload(key, prepend_first())

    def multipart_upload(self, key, request_iterator):
        upload_id = self._s3.create_multipart_upload(Bucket="workflows", Key=key)['UploadId']
        parts = []
        part_number = 1
        buffer = io.BytesIO()

        try:
            for request in request_iterator:
                buffer.write(request.chunk)

                if buffer.tell() >= MIN_PART_SIZE:
                    buffer.seek(0)
                    response = self._s3.upload_part(
                        Bucket="workflows",
                        Key=key,
                        PartNumber=part_number,
                        UploadId=upload_id,
                        Body=buffer
                    )
                    parts.append({"PartNumber": part_number, "ETag": response["ETag"]})
                    part_number += 1
                    buffer = io.BytesIO()

            # Final chunk
            if buffer.tell() > 0:
                buffer.seek(0)
                response = self._s3.upload_part(
                    Bucket="workflows",
                    Key=key,
                    PartNumber=part_number,
                    UploadId=upload_id,
                    Body=buffer
                )
                parts.append({"PartNumber": part_number, "ETag": response["ETag"]})

            # Complete upload
            self._s3.complete_multipart_upload(
                Bucket="workflows",
                Key=key,
                UploadId=upload_id,
                MultipartUpload={"Parts": parts}
            )
            print("✅ Upload successful")

        except Exception as e:
            print("❌ Upload failed, aborting:", e)
            self._s3.abort_multipart_upload(Bucket="workflows", Key=key, UploadId=upload_id)
            raise
