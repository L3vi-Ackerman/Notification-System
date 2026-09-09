from django.core.management import BaseCommand

from notification.service.topic import AddTopicService


class Command(BaseCommand):
    help = "Seeds Topic"

    def handle(self, *args, **options):
        _add_topic_service = AddTopicService()
        print("Adding topic...")
        _add_topic_service.start()
