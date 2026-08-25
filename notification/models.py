from base.models import AbstractBaseModel
from django.db import models
from notification.choices.status import NotificationStatus


class Notification(AbstractBaseModel):
    topic = models.CharField(max_length=255)

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=NotificationStatus.NOTIFICATION_STATUS,
        default=NotificationStatus.PENDING,
    )

    sent_at = models.DateTimeField(null=True, blank=True)

    failed_at = models.DateTimeField(null=True, blank=True)

    error = models.TextField(blank=True)

    def __str__(self):
        return f"{self.id} - {self.status}"
