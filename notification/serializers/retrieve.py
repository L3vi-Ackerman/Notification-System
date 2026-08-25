from rest_framework import serializers
from notification.models import Notification


class RetrieveNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = (
            "id",
            "topic",
            "message",
            "status",
            "sent_at",
            "created_at",
        )
