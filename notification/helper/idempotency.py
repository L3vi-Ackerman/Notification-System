from django.db import IntegrityError, transaction
from uuid import UUID
from rest_framework.response import Response
from rest_framework import status

from notification.models import IdempotencyRecord


class IdempotentCreateMixin:
    _created_notifications = None

    def _is_valid_uuid(self, uuid, version=4) -> bool:
        try:
            _uuid = UUID(uuid, version=version)
        except ValueError:
            return False
        return str(_uuid) == uuid

    def _build_response(
        self,
        notification_ids: list,
        http_status: int,
        isIdempotent: bool,
    ):
        match len(notification_ids):
            case length if length > 1:
                return Response(
                    {
                        "status": "queued",
                        "count": len(notification_ids),
                        "idempotent_replay": isIdempotent,
                    },
                    status=http_status,
                )
            case _:
                return Response(
                    {
                        "status": "queued",
                        "idempotent_replay": isIdempotent,
                    },
                    status=http_status,
                )

    def _get_notification_ids(self, result):
        match result:
            case list():
                return [n.id for n in result]
            case _:
                return [result.id]

    def _validate_idempotency_key(self, key: str):
        if self._idempotency_key is None:
            return Response(
                {
                    "request_header": "Missing X-Idempotency-Key request header",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not self._is_valid_uuid(self._idempotency_key):
            return Response(
                {"request_header": "Improper X-Idempotency-Key request header format"},
                status=status.HTTP_400_BAD_REQUEST,
            )

    def create(self, request, *args, **kwargs):
        self._created_notifications = None
        self._idempotency_key = request.headers.get("X-Idempotency-Key")

        self._validate_idempotency_key(self._idempotency_key)

        record = IdempotencyRecord.objects.filter(
            key=self._idempotency_key,
        ).first()

        if record:
            return self._build_response(
                notification_ids=record.notification_ids,
                http_status=status.HTTP_200_OK,
                isIdempotent=True,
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
                isIdempotent=False,
            )

        notification_ids = self._get_notification_ids(self._created_notifications)

        return self._build_response(
            notification_ids=notification_ids,
            http_status=status.HTTP_201_CREATED,
            isIdempotent=False,
        )
