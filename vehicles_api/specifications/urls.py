from django.urls import path

from .views import SpecificationDetailAPIView
from .views import SpecificationListAPIView

urlpatterns = [
    path(
        "Specifications/",
        SpecificationListAPIView.as_view(),
        name="specification-list",
    ),
    path(
        "Specifications/<str:pk>/",
        SpecificationDetailAPIView.as_view(),
        name="specification-detail",
    ),
]
