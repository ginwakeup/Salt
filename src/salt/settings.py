import redis
import boto3
import pika
from botocore import client

from typing import Optional

from pydantic import computed_field
from pydantic_settings import BaseSettings


class Redis(BaseSettings):
    redis_url: Optional[str] = "localhost"
    redis_port: Optional[int] = "6379"
    redis_workflow_db: Optional[int] = 0

    @computed_field(return_type=redis.Redis)
    def redis_client(self):
        return redis.Redis(
            host=self.redis_url,
            port=self.redis_port,
            db=self.redis_workflow_db,
        )


class RabbitSettings(BaseSettings):
    rabbit_url: Optional[str] = "localhost"
    rabbit_port: Optional[int] = "5672"
    rabbit_user: Optional[str] = "admin"
    rabbit_password: Optional[str] = "admin"

    @computed_field(return_type=pika.BlockingConnection)
    def rabbit_client(self):
        pika.BlockingConnection(
            pika.ConnectionParameters(
                host=self.rabbit_url,
                credentials=pika.PlainCredentials(
                    self.rabbit_user,
                    self.rabbit_password,
                ),
            )
        )

class S3Settings(BaseSettings):
    s3_endpoint_url: Optional[str] = "http://localhost:9000"
    s3_aws_access_key_id: Optional[str] = "miniadmin"
    s3_aws_secret_access_key: Optional[str] = "miniadmin"

    @computed_field(return_type=client.BaseClient)
    def s3_client(self):
        return boto3.client(
            "s3",
            endpoint_url=self.s3_endpoint_url,
            aws_access_key_id=self.s3_aws_access_key_id,
            aws_secret_access_key=self.s3_aws_secret_access_key,
        )

class WorkflowServiceSettings(BaseSettings):
    workflow_service_url: Optional[str] = "localhost"
    workflow_service_port: Optional[str] = "50051"


redis_settings = Redis()
rabbit_settings = RabbitSettings()
s3_settings = S3Settings()
workflow_service_settings = WorkflowServiceSettings()
