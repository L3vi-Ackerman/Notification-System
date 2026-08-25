from django_rq import job
from notification.service import NotificationService


@job
def send_notification(topic: str, message: str):
    NotificationService(topic=topic, message=message).start()
