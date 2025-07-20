from typing import Callable


class Task:
    def __init__(self, name: str, func: Callable[[], None]):
        self.name = name
        self.func = func

    def run(self):
        print(f"Running task: {self.name}")
        self.func()
