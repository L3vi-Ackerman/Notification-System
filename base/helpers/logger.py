import logging

from django.utils import timezone

from base.choices import LogType

logger = logging.getLogger(__name__)


class LoggerHelper:
    @staticmethod
    def log(type: LogType, action: str) -> None:
        formatted_datetime = timezone.now().strftime("%Y-%m-%d | %H:%M:%S")

        logger.info(f"[{type.value}] [{formatted_datetime}] | {action}")
