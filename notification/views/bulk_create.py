from rest_framework.generics import CreateAPIView
from notification.serializers import BatchCreateNotificationSerializer
from base.helpers import LogType, LoggerHelper
from rest_framework.response import Response
from django.utils import timezone
from notification.job import send_notification
from rest_framework import status


class BatchCreateNotificationView(CreateAPIView):
    serializer_class = BatchCreateNotificationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        notifications = serializer.save()  # calls .create(), returns list[Notification]

        LoggerHelper.log(
            type=LogType.INFO,
            date=str(timezone.localdate()),
            action=f"Batch created {len(notifications)} notifications",
        )

        for notification in notifications:
            send_notification.delay(notification.id)

        return Response(
            {
                "status": "queued",
                "count": len(notifications),
            },
            status=status.HTTP_201_CREATED,
        )
