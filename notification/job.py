from django_rq import get_connection, job
from django.db.models import F, query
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
            "id",
            "topic",
            "message",
        ).get(id=notification_id)

    except Notification.DoesNotExist:
        return

    NotificationService(notification=notification).run()


def flush_notification_results_job():
    LoggerHelper.log(
        type=LogType.INFO,
        date=str(timezone.localdate()),
        action="[cron] Flushing notification results",
    )

    NotificationRedisService().flush_results()


def retry_notification_job():

    LoggerHelper.log(
        type=LogType.INFO,
        date=str(timezone.localdate()),
        action="[cron] Retry job started",
    )

    redis = get_connection()
    queue = Queue(connection=redis)
    registry = FailedJobRegistry(queue=queue)

    job_ids = registry.get_job_ids()

    if len(job_ids) == 0:
        LoggerHelper.log(
            type=LogType.INFO,
            date=str(timezone.localdate()),
            action="[cron] No failed jobs in the registry",
        )

        return

    for id in job_ids:
        rq_job = Job.fetch(id, connection=redis)
        notification_id = rq_job.args[0]

        try:
            notification = Notification.objects.get(id=notification_id)
        except Notification.DoesNotExist:
            registry.remove(rq_job)
            continue

        if notification.retry_count >= MAX_RETRIES:
            LoggerHelper.log(
                type=LogType.INFO,
                date=str(timezone.localdate()),
                action=f"[cron] Notification: {notification_id} exceeded max retries",
            )
            registry.remove(rq_job)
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
        registry.remove(rq_job)
