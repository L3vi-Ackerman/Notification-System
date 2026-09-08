from django.utils import timezone
from rest_framework.generics import CreateAPIView

from base.helpers import LoggerHelper, LogType
from notification.helper import IdempotentCreateMixin
from notification.job import send_notification
from notification.models import IdempotencyRecord
from notification.serializers import BatchCreateNotificationSerializer


class BatchCreateNotificationView(
    IdempotentCreateMixin,
    CreateAPIView,
):
    serializer_class = BatchCreateNotificationSerializer

    def perform_create(self, serializer):
        notifications = serializer.save()

        if self._idempotency_key:
            IdempotencyRecord.objects.create(
                key=self._idempotency_key,
                notification_ids=[n.id for n in notifications],
            )

        LoggerHelper.log(
            type=LogType.INFO,
            date=str(timezone.localdate()),
            action=f"Batch created {len(notifications)} notifications",
        )

        for notification in notifications:
            send_notification.delay(notification.id)

        self._created_notifications = notifications
