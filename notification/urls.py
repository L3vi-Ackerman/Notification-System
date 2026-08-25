from django.urls import path

from notification.views import CreateNotificationView, RetrieveNotificationView

urlpatterns = [
    path(
        "create/",
        CreateNotificationView.as_view(),
    ),
    path(
        "retrieve/<uuid:pk>/",
        RetrieveNotificationView.as_view(),
    ),
    # path("retrieve/<uuid:pk>/", RetrieveJobView.as_view()),
]
