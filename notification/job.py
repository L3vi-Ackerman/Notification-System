from django_rq import job
from django.utils import timezone
from notification.models import Notification
from notification.service import NotificationService
from notification.choices.status import NotificationStatus


@job
def send_notification(notification_id: str):
    notification = Notification.objects.get(id=notification_id)

    notification.status = NotificationStatus.PROCESSING

    notification.save(update_fields=["status"])

    try:
        NotificationService(
            topic=notification.topic,
            message=notification.message,
        ).start()

        notification.status = NotificationStatus.SENT
        notification.sent_at = timezone.now()

        notification.save(
            update_fields=[
                "status",
                "sent_at",
            ]
        )

    except Exception as exc:
        notification.status = NotificationStatus.FAILED
        notification.error = str(exc)
        notification.failed_at = timezone.now()

        notification.save(
            update_fields=[
                "status",
                "error",
                "failed_at",
            ]
        )
