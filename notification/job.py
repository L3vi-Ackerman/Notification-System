from django_rq import get_connection, job
from django.db.models import F
from django.utils import timezone
from rq import Queue, Retry
from rq.job import Job
from rq.registry import FailedJobRegistry

from base.constants import MAX_RETRIES
from base.helpers import LoggerHelper, LogType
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
    LoggerHelper.log(
        type=LogType.INFO,
        date=str(timezone.localdate()),
        action="[cron] Cron Job action started",
    )

    redis = get_connection()

    queue = Queue(connection=redis)

    registry = FailedJobRegistry(queue=queue)

    job_ids = registry.get_job_ids()

    if len(job_ids) == 0:
        LoggerHelper.log(
            type=LogType.INFO,
            date=str(timezone.localdate()),
            action="[cron] No failed jobs in the registry. So terminating cron execution",
        )

        return

    for job_id in job_ids:
        job = Job.fetch(job_id, connection=redis)

        notification_id = job.args[0]

        notification = Notification.objects.get(id=notification_id)

        if not notification:
            registry.remove(job)

        if notification.retry_count >= MAX_RETRIES:
            LoggerHelper.log(
                type=LogType.INFO,
                date=str(timezone.localdate()),
                action=f"[cron] Notification: {notification} exceeded max retries",
            )

            registry.remove(job)

            continue

        Notification.objects.filter(id=notification_id).update(
            retry_count=F("retry_count") + 1
        )

        LoggerHelper.log(
            type=LogType.INFO,
            date=str(timezone.localdate()),
            action=f"[cron] Notification: {notification_id} requeued (attempt {notification.retry_count + 1}).",
        )

        send_notification.delay(notification.id)
        registry.remove(job)

    NotificationRedisService().flush_results()
