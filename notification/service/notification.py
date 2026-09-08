import requests
from django.conf import settings as S
from django.utils import timezone
from base.constants import REQUEST_TIMEOUT
from base.helpers import LoggerHelper, LogType
from notification.choices import NotificationStatus
from notification.models import Notification
from notification.rate_limiter import TokenBucketRateLimiter
from notification.service.redis import NotificationRedisService


_session = requests.Session()

_ntfy_rate_limiter = TokenBucketRateLimiter(
    name="ntfy",
    capacity=S.NTFY_RATE_LIMIT_CAPACITY,
    refill_rate=S.NTFY_RATE_LIMIT_PER_SECOND,
)


class NotificationService:
    def __init__(self, notification: Notification):
        self.notification = notification
        self.redis_service = NotificationRedisService()

    def _send_notification(self):
        _ntfy_rate_limiter.acquire()

        response = _session.post(
            f"{S.NTFY_URL}/{self.notification.topic}",
            data=self.notification.message,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

    def run(self) -> None:
        try:
            self._send_notification()

            result = {
                "id": self.notification.id,
                "status": NotificationStatus.SENT,
                "sent_at": timezone.now().isoformat(),
            }

            LoggerHelper.log(
                type=LogType.INFO,
                date=str(timezone.localdate()),
                action=f"Notification: {self.notification.id} sent",
            )

            self.redis_service.push_result(result)

        except Exception as exc:
            result = {
                "id": self.notification.id,
                "status": NotificationStatus.FAILED,
                "error": str(exc),
                "failed_at": timezone.now().isoformat(),
            }

            LoggerHelper.log(
                type=LogType.ERROR,
                date=str(timezone.localdate()),
                action=f"Failed to send notification: {self.notification.id}",
            )

            self.redis_service.push_result(result)

            raise
