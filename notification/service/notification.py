import os

import requests


class NotificationService:
    def __init__(
        self,
        topic: str,
        message: str,
    ):
        self.topic = topic
        self.message = message

    def start(self) -> None:
        self._send_notification()

    def _send_notification(self):
        print("notification sent")

        response = requests.post(
            f"{os.getenv('NTFY_URL')}/{self.topic}",
            data=self.message,
        )

        response.raise_for_status()
