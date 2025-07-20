"""The workflow registry class exposes utilities to manage Workflows in the workflow table."""
import redis

from salt.backend.workflow_service import workflow_pb2

from google.protobuf.json_format import MessageToDict


class WorkflowRegistry:
    def __init__(self):
        self._redis = redis.Redis(host="localhost", port=6379, db=0)

    def register_workflow(self, workflow: workflow_pb2.Workflow):
        """This method registers a user uploaded workflow in the backend registry."""
        wf_dict = MessageToDict(workflow, preserving_proto_field_name=True)
        wf_dict.pop("chunk")

        key = f"workflow:{workflow.workflow_id}:{workflow.version}"
        self._redis.hset(key, mapping=wf_dict)

        # Optional: Index by owner or active
        if not workflow.paused:
            self._redis.sadd("workflow:active", key)
        if workflow.owner:
            self._redis.sadd(f"workflow:owner:{workflow.owner}", key)
