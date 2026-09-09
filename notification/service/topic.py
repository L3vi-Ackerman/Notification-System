from django.db import transaction

from notification.models.topic import Topic
from notification.choices.topic import TopicChoices


class AddTopicService:
    @transaction.atomic
    def start(self):
        self._run()

    def _run(self):
        self._add_topic()

    def _add_topic(self):
        for _, choice in enumerate(TopicChoices):
            Topic.objects.get_or_create(
                name=choice,
            )

            print(f"{choice} added successfully!")
