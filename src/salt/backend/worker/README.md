# Workflow Workers
The worker component takes care of consuming jobs from rabbitmq queues.

A worker can be initialized to a specific queue, to consume one or more types of Workflows.

On a simple setup, users should not worry about changing the default `workflows` queue.

The `workflow` queue can be changed to write custom workers and separate workflows in different queues.

## Overview 
By default, Salt workers simply consume from the `workflows` queue and pick up workflows to execute.

In Salt, a workflow is a self-contained packaged binary that only needs to be executed, with no further setup.
Once it's executed, the workflow/tasks code can achieve different behaviors through Salt framework.

For example, different tasks can be routed to different queues and picked by different task-workers.

Salt framework exposes base classes to re-implement your custom Task Worker in both Python and C#.

## Atomic Task Execution
Thanks to Salt framework, users can define Tasks with decorators that will make them assignable to remote workers.
This means that while a Workflow is executed on a specific worker, the worker only takes care of running Salt framework
code behind the Task definition, and might not execute the actual code.

For example, a workflow might contain 3 tasks:
```python
# This task is executed locally, on the same Worker that picked up the workflow.
@salt.task.local
def my_local_task


# This task is executed remotely, by any worker that is listening to queue "remote-queue-name"
@salt.task.remote("remote-queue-name")
def my_kafka_task


# A task which execution logic depends on the previously executed one. The result of the previous task must also contain
# an object that specifies the execution type and metadata this task.
@salt.task.dynamic
def my_dynamic_task
```

Only the first one will be executed on the Worker that picked the workflow, while the others will be distributed.
