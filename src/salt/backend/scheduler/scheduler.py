"""The scheduler component takes care of iterating through workflows and eventually trigger them."""

import time
import json

from datetime import timedelta

import redis

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger

from salt import settings

from loguru import logger


def parse_interval(value: str) -> timedelta:
    unit = value[-1]
    amount = int(value[:-1])
    if unit == 's':
        return timedelta(seconds=amount)
    elif unit == 'm':
        return timedelta(minutes=amount)
    elif unit == 'h':
        return timedelta(hours=amount)
    else:
        raise ValueError(f"Unknown time unit in interval: {value}")


class Scheduler:
    def __init__(self):
        self._redis = redis.Redis(
            host=settings.redis_settings.redis_url,
            port=settings.redis_settings.redis_port,
            db=settings.redis_settings.redis_workflow_db,
        )

    def loop(self):
        sched = BackgroundScheduler()
        sched.start()

        logger.info("Scanning Redis for active workflows...")
        for key in self._redis.scan_iter(f"*"):
            workflow_json = self._redis.get(key)
            if not workflow_json:
                continue

            workflow_data = json.loads(workflow_json)
            if workflow_data.get("paused"):
                continue

            self.schedule_workflow(sched, workflow_data)

        try:
            while True:
                time.sleep(5)  # Keep main thread alive
        except (KeyboardInterrupt, SystemExit):
            logger.info("Shutting down scheduler...")
            sched.shutdown()

    def trigger_workflow(self, workflow_data):
        print(f"[{workflow_data['workflow_id']}] Triggering workflow v{workflow_data['version']}")
        # TODO
        # the trigger happens by posting a message to a rabbitmq topic consumed by a worker.
        # Once the job has been picked by a worker, the workflow binary is executed, running the user code.
        # The handling of KILL signal (e.g. to stop the workflow) is handled using Kafka.
        # Once the job is picked by a worker, the worker starts a Kafka consumer on a Topic named after the workflow.
        # This topic can be used to send messages such as KILL signals by the scheduler, to interrupt jobs.

    def schedule_workflow(self, scheduler, workflow_data):
        schedule = workflow_data.get("schedule", {})
        workflow_id = workflow_data["workflow_id"]

        if schedule.get("type") == "interval":
            interval = parse_interval(schedule["every"])
            scheduler.add_job(
                func=self.trigger_workflow,
                trigger=IntervalTrigger(seconds=interval.total_seconds()),
                id=workflow_data.get("id"),
                args=[workflow_data],
                replace_existing=True
            )
        elif schedule.get("type") == "cron":
            scheduler.add_job(
                func=self.trigger_workflow,
                trigger=CronTrigger.from_crontab(schedule["cron"]),
                id=workflow_data.get("id"),
                args=[workflow_data],
                replace_existing=True
            )
        else:
            print(f"Unknown schedule type for workflow {workflow_id}")
