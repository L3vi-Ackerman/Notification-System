from django_rq import job

from notification.service import NotificationService


@job
def send_notification(notification) -> None:
    service = NotificationService(notification=notification)
    service.run()

