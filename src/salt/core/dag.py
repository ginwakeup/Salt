from salt.core.task import Task

from collections import defaultdict, deque
from typing import Dict, List, Set


class DAG:
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.dependencies: Dict[str, Set[str]] = defaultdict(set)
        self.reverse_deps: Dict[str, Set[str]] = defaultdict(set)

    def add_task(self, task: Task, depends_on: List[str] = []):
        if task.name in self.tasks:
            raise ValueError(f"Task {task.name} already exists")

        self.tasks[task.name] = task
        for dep in depends_on:
            self.dependencies[task.name].add(dep)
            self.reverse_deps[dep].add(task.name)

    def topological_sort(self) -> List[str]:
        in_degree = {task: len(self.dependencies[task]) for task in self.tasks}
        queue = deque([task for task in self.tasks if in_degree[task] == 0])
        ordered = []

        while queue:
            current = queue.popleft()
            ordered.append(current)

            for neighbor in self.reverse_deps[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(ordered) != len(self.tasks):
            raise RuntimeError("Cycle detected in task DAG!")

        return ordered

    def run(self):
        for task_name in self.topological_sort():
            self.tasks[task_name].run()
