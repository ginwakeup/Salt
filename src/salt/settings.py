from typing import Optional

from pydantic_settings import BaseSettings


class Redis(BaseSettings):
    redis_url: Optional[str] = "localhost"
    redis_port: Optional[int] = "6379"
    redis_workflow_db: Optional[int] = 0


redis_settings = Redis()
