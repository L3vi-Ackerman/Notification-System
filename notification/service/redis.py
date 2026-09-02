from django_rq import get_connection
import json

from rest_framework.fields import parse_datetime

from base.constants import (
    RESULT_QUEUE_KEY as RQK,
    BATCH_SIZE,
)
from notification.choices.status import NotificationStatus
from notification.models import Notification


class NotificationRedisService:
    def __init__(self) -> None:
        self.redis = get_connection()

    def push_result(self, result: dict) -> None:
        self.redis.rpush(RQK, json.dumps(result, default=str))

    def _get_cached_data(self) -> list[dict]:
        pipe = self.redis.pipeline()

        pipe.lrange(RQK, 0, BATCH_SIZE - 1)
        pipe.ltrim(RQK, BATCH_SIZE, -1)

        items, _ = pipe.execute()

        return [json.loads(item) for item in items]

    def flush_results(self) -> None:
        items = self._get_cached_data()

        if not items:
            return

        sent, failed = [], []

        for item in items:
            if item["status"] == NotificationStatus.SENT:
                sent.append(
                    Notification(
                        id=item["id"],
                        status=item["status"],
                        sent_at=parse_datetime(item["sent_at"]),
                    )
                )
            else:
                failed.append(
                    Notification(
                        id=item["id"],
                        status=item["status"],
                        error=item["error"],
                        failed_at=parse_datetime(item["failed_at"]),
                    )
                )

        if sent:
            Notification.objects.bulk_update(
                sent,
                ["status", "sent_at"],
                BATCH_SIZE,
            )
        if failed:
            Notification.objects.bulk_update(
                failed,
                ["status", "error", "failed_at"],
                BATCH_SIZE,
            )
