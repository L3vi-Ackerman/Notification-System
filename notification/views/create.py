from django.utils import timezone
from rest_framework.generics import CreateAPIView

from base.helpers import LoggerHelper
from base.helpers.logger import LogType
from notification.helper import IdempotentCreateMixin
from notification.job import send_notification
from notification.models import IdempotencyRecord, Notification
from notification.serializers import CreateNotificationSerializer


class CreateNotificationView(
    IdempotentCreateMixin,
    CreateAPIView,
):
    queryset = Notification.objects.all()
    serializer_class = CreateNotificationSerializer
    throttle_scope = "create-notification"

    def perform_create(self, serializer):
        notification = serializer.save()

        if self._idempotency_key:
            IdempotencyRecord.objects.create(
                key=self._idempotency_key,
                notification_ids=[notification.id],
            )

        LoggerHelper.log(
            type=LogType.INFO,
            date=str(timezone.localdate()),
            action=f"Notification: {notification.id} created",
        )

        send_notification.delay(notification.id)

        self._created_notifications = notification
