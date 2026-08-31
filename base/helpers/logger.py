import logging
from enum import Enum

logger = logging.getLogger(__name__)


class LogType(Enum):
    INFO = "INFO"
    ERROR = "ERROR"


class LoggerHelper:
    @staticmethod
    def log(type: LogType, date: str, action: str) -> None:
        logger.info(f"[{type.value}] [{date}] | {action}")
