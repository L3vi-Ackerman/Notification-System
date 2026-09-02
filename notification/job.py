from django_rq import get_connection, job
from rq import Queue, Retry
from rq.job import Job
from rq.registry import FailedJobRegistry

from notification.models import Notification
from notification.service import NotificationService
from notification.service.redis import NotificationRedisService


@job(
    "default",
    retry=Retry(max=3, interval=15),
    result_ttl=0,
)
def send_notification(notification_id: str) -> None:
    try:
        notification = Notification.objects.only(
            "topic",
            "message",
        ).get(id=notification_id)

    except Notification.DoesNotExist:
        return

    NotificationService(notification=notification).run()


def scheduled_notification_job():
    redis = get_connection()

    queue = Queue(connection=redis)

    registry = FailedJobRegistry(queue=queue)

    job_ids = registry.get_job_ids()

    for job_id in job_ids:
        job = Job.fetch(job_id, connection=redis)
        notification = job.args[0]

        send_notification.delay(notification.id)

    NotificationRedisService().flush_results()
