from notification.models import Notification
from notification.serializers import CreateNotificationSerializer
from rest_framework.generics import CreateAPIView
from notification.job import send_notification


class CreateNotificationView(CreateAPIView):
    queryset = Notification.objects.all()
    serializer_class = CreateNotificationSerializer

    def create(self, request, *args, **kwargs):

        send_notification.delay(**request.data)

        return super().create(request, *args, **kwargs)
