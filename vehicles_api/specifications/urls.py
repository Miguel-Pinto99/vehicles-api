from django.urls import path

from .views import SpecificationsDetailAPIView
from .views import SpecificationsListAPIView

urlpatterns = [
    path(
        "Specifications/",
        SpecificationsListAPIView.as_view(),
        name="Specifications-list-create",
    ),
    path(
        "Specifications/<str:pk>/",
        SpecificationsDetailAPIView.as_view(),
        name="Specifications-detail",
    ),
]
