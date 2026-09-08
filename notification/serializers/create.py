from rest_framework import serializers
from notification.models import Notification


class CreateNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification

        fields = (
            "id",
            "topic",
            "message",
        )

        read_only_fields = ("id",)
