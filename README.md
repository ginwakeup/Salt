# Salt
Salt is a Task Scheduler system with a difference.

You can write dags and tasks in your favourite language (between the supported ones), with a set of unique dependencies, 
and build them with Salt framework.

After building the tasks, Salt can schedule them in isolated contexts that have all the dependencies needed to run.

## Why Salt over Airflow
Airflow dependency management is complex. Due to the Pythonic structure, it enforces you to use Python and take care
of dependencies, docker images and environments, most of the times leading to complex and clashing environments
that lead to a lot of work to keep organized.

Salt removes all of this. Your DAG is self-contained with its dependencies and does not need anything but Salt framework
to execute.

## Getting Started
Salt development requires `pdm` Python Package manager to be installed.

Install the project in editable mode:

>`pip install -e .[dev]`


## Core Concepts
### DAGs and Tasks
DAGs and Tasks are defined in user packages using Salt framework.

Salt Framework exposes bindings for Python to let users build tasks and dags. 
The tasks and dags are built into a one-file package using `nuitka` and then simply executed by Salt.

The scheduling logic is completely detached from the task/dag logic and is configured on the side through the Web UI.

When Salt executes the compiled tasks and dags, the underlying framework automatically communicates with Salt backend
to register the DAG and link it to its configuration, so it can be scheduled by the scheduler.

To register a DAG module, user publishes it using Salt commands. 

TODO
The publishing process is yet to be defined.

## Feature Considerations
* Allow cycles and loops in DAGs
* Add validation features for data computed by tasks, not just task success/failure. 
* Allow DAGs to change their shape at run-time. Each Task is pushed only at the moment of execution, and never pre-parsed.
  * This allow for DAGs to change depending on data computed during execution.
* Provide a solid data driven & event driven integration/approach

## Architecture Notes
[Dev's Code: graph.py / graph.cs]
    → Developer writes code in Python or C# using Salt framework to define Workflows and Tasks.
    ↓
[Salt Build Tool - Python]
    → Builds PEX/.exe/Docker/.zip
    → Uploads binary + metadata
    → Registers task type/version/schema
[Salt Build Tool - C#]
    ↓
[Task Registry + Metadata DB]
    ↓
[Scheduler]
    → Event/Data change triggers workflows or task runs.
    → Queues task (task type + binary ref + input data)
        Queuing happens by publishing ready-to-be-picked tasks on a table (e.g. a Redis backend or any resource that can be locked to avoid race conditions)
        Workers lock a task and execute it, finally storing returned data in the backend database so the scheduler can access it.
        Q. how do inputs work for first queued task?
    ↓
[Generic Worker Fleet (K8s / Celery)]
    → Locks and picks task on Tasks page
    → Pull task binary from task resource
        Caching is vital here so binary is not pulled every time.
    → Runs it (e.g., `./task.bin --input <args-id>`)
        Args are stored in a backend resource such as Redis. The Task framework automatically pulls these and passes it to code.
        XCOM similar approach? A lot of problems with serialization especially with custom types.
    → Reports status/output