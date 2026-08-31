from django_rq import job
from rq import Retry

from notification.service import NotificationService


@job("default", retry=Retry(max=3, interval=15))
def send_notification(notification) -> None:
    service = NotificationService(notification=notification)
    service.run()
