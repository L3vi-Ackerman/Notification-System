import requests
from django.conf import settings
from django.utils import timezone
from base.helpers import LoggerHelper, LogType

from notification.choices.status import NotificationStatus
from notification.models import Notification


class NotificationService:
    def __init__(self, notification: Notification):
        self.notification = notification

    def _update_status(self, status: NotificationStatus, **extra_fields):
        self.notification.status = status

        for field, value in extra_fields.items():
            setattr(self.notification, field, value)

        self.notification.save(update_fields=["status", *extra_fields.keys()])

    def _send_notification(self):
        response = requests.post(
            f"{settings.NTFY_URL}/{self.notification.topic}",
            data=self.notification.message,
        )

        response.raise_for_status()

    def run(self) -> None:
        self._update_status(NotificationStatus.PROCESSING)

        try:
            self._send_notification()

            LoggerHelper.log(
                type=LogType.INFO,
                date=str(timezone.localdate()),
                action=f"Notification: {self.notification.id} sent",
            )

        except Exception as exc:
            self._update_status(
                NotificationStatus.FAILED,
                error=str(exc),
                failed_at=timezone.now(),
            )

            LoggerHelper.log(
                type=LogType.ERROR,
                date=str(timezone.localdate()),
                action=f"Failed to send notification: {self.notification.id}",
            )

            return

        self._update_status(
            NotificationStatus.SENT,
            sent_at=timezone.now(),
        )
