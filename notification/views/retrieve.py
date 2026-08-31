from rest_framework.generics import RetrieveAPIView

from notification.models import Notification
from notification.serializers.retrieve import RetrieveNotificationSerializer


class RetrieveNotificationView(RetrieveAPIView):
    serializer_class = RetrieveNotificationSerializer

    queryset = Notification.objects.all()
