import requests
from django.conf import settings


class NotificationService:
    def __init__(
        self,
        topic: str,
        message: str,
    ):
        self.topic = topic
        self.message = message

    def start(self) -> None:
        self._send()

    def _send(self):
        response = requests.post(
            f"{settings.NTFY_URL}/{self.topic}",
            data=self.message,
        )

        response.raise_for_status()
