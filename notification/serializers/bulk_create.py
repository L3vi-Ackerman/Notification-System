from rest_framework import serializers
from base.constants import BATCH_SIZE
from notification.models import Notification
from notification.serializers.create import CreateNotificationSerializer


class BatchCreateNotificationSerializer(serializers.Serializer):
    notifications = CreateNotificationSerializer(many=True)

    def validate_notifications(self, value):
        match len(value):
            case 0:
                raise serializers.ValidationError(
                    {"notifications": "List cannot be empty."}
                )
            case length if length > BATCH_SIZE:
                raise serializers.ValidationError(
                    {
                        "notifications": f"Cannot create more than {BATCH_SIZE} notifications per request"
                    }
                )
            case _:
                return value

    def create(self, validated_data):
        items = validated_data["notifications"]

        notifications = [
            Notification(
                topic=item["topic"],
                message=item["message"],
            )
            for item in items
        ]

        return Notification.objects.bulk_create(notifications)
