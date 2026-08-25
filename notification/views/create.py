from notification.models import Notification
from notification.serializers import CreateNotificationSerializer
from rest_framework.generics import CreateAPIView

from notification.service import NotificationService


class CreateNotificationView(CreateAPIView):
    queryset = Notification.objects.all()
    serializer_class = CreateNotificationSerializer

    def create(self, request, *args, **kwargs):

        NotificationService(**request.data).start()

        return super().create(request, *args, **kwargs)
