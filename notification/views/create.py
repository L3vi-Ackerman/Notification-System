from django.utils import timezone
from rest_framework.response import Response

from base.helpers.logger import LogType
from notification.models import Notification
from notification.serializers import CreateNotificationSerializer
from rest_framework.generics import CreateAPIView
from notification.job import send_notification

from base.helpers import LoggerHelper


class CreateNotificationView(CreateAPIView):
    queryset = Notification.objects.all()
    serializer_class = CreateNotificationSerializer
    throttle_scope = "create-notification"

    def perform_create(self, serializer):
        notification = serializer.save()

        LoggerHelper.log(
            type=LogType.INFO,
            date=str(timezone.localdate()),
            action=f"Notification: {notification.id} created",
        )

        send_notification.delay(notification.id)

    def create(self, request, *args, **kwargs):
        super().create(request, *args, **kwargs)

        return Response({"status": "queued"})
