from base.models import AbstractBaseModel
from django.db import models
from notification.choices.status import NotificationStatus
from notification.models.topic import Topic


class Notification(AbstractBaseModel):
    topic = models.ForeignKey(
        Topic,
        db_index=True,
        on_delete=models.CASCADE,
        related_name="topic",
    )

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=NotificationStatus.choices,
        default=NotificationStatus.PENDING,
    )

    sent_at = models.DateTimeField(null=True, blank=True)

    failed_at = models.DateTimeField(null=True, blank=True)

    error = models.TextField(blank=True)

    retry_count = models.PositiveBigIntegerField(default=0)

    def __str__(self):
        return f"{self.id} - {self.status}"
