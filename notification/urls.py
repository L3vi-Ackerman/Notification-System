from django.urls import path

from notification.views import (
    BatchCreateNotificationView,
    CreateNotificationView,
    RetrieveNotificationView,
)

urlpatterns = [
    path(
        "create/",
        CreateNotificationView.as_view(),
    ),
    path(
        "retrieve/<uuid:pk>/",
        RetrieveNotificationView.as_view(),
    ),
    path(
        "bulk-create/",
        BatchCreateNotificationView.as_view(),
    ),
]
