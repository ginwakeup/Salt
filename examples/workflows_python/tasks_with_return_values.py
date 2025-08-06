"""This module shows a Workflow with Tasks that return values."""
from salt.framework import workflow, task


class ExampleWorkflow(workflow.Workflow):
    @task.task
    def my_first_task(self):
        print("Hello!")

    @task.task
    def my_second_task(self):
        print("World!")

    def graph(self):
        self.my_first_task >> self.my_second_task


def main():
    ExampleWorkflow().run()


if __name__ == "__main__":
    ExampleWorkflow().run()
