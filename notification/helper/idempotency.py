from django.db import IntegrityError, transaction
from rest_framework.response import Response
from rest_framework import status

from notification.models import IdempotencyRecord


class IdempotentCreateMixin:
    _created_notifications = None

    def _build_response(self, notification_ids: list, http_status: int):
        match len(notification_ids):
            case length if length > 1:
                return Response(
                    {
                        "status": "queued",
                        "count": len(notification_ids),
                        "idempotent_replay": True,
                    },
                    status=http_status,
                )
            case _:
                return Response(
                    {
                        "status": "queued",
                        "idempotent_replay": True,
                    },
                    status=http_status,
                )

    def _get_notification_ids(self, result):
        match result:
            case list():
                return [n.id for n in result]
            case _:
                return [result.id]

    def create(self, request, *args, **kwargs):
        self._idempotency_key = request.headers.get("Idempotency-Key")
        self._created_notifications = None

        if self._idempotency_key:
            record = IdempotencyRecord.objects.filter(
                key=self._idempotency_key,
            ).first()

            if record:
                return self._build_response(
                    notification_ids=record.notification_ids,
                    http_status=status.HTTP_200_OK,
                )

        serializer = self.get_serializer(data=request.data)  # type: ignore
        serializer.is_valid(raise_exception=True)

        try:
            with transaction.atomic():
                self.perform_create(serializer)  # type: ignore

        except IntegrityError:
            record = IdempotencyRecord.objects.get(
                key=self._idempotency_key,
            )

            return self._build_response(
                notification_ids=record.notification_ids,
                http_status=status.HTTP_200_OK,
            )

        notification_ids = self._get_notification_ids(self._created_notifications)

        return self._build_response(
            notification_ids=notification_ids,
            http_status=status.HTTP_201_CREATED,
        )
