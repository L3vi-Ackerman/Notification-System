from django.db import models

from base.models.base import AbstractBaseModel


class IdempotencyRecord(AbstractBaseModel):
    key = models.UUIDField(unique=True)

    notification_ids = models.JSONField(default=list)

    created_at = models.DateTimeField(auto_now_add=True)
