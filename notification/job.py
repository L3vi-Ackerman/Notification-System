from django_rq import job
from rq import Retry
from redis import Redis
from rq import Queue
from rq.job import Job
from rq.registry import FailedJobRegistry
from notification.service import NotificationService


@job("default", retry=Retry(max=3, interval=15))
def send_notification(notification) -> None:
    service = NotificationService(notification=notification)
    service.run()


def scheduled_notification_job():
    redis = Redis(port=6378, password="redis-password-dev")
    queue = Queue(connection=redis)
    registry = FailedJobRegistry(queue=queue)

    job_ids = registry.get_job_ids()

    for job_id in job_ids:
        job = Job.fetch(job_id, connection=redis)
        notification = job.args[0]

        send_notification.delay(notification)
