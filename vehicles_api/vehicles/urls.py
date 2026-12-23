from django.urls import path

from .views import VehicleDetailAPIView
from .views import VehicleListAPIView

urlpatterns = [
    path("Vehicles/", VehicleListAPIView.as_view(), name="vehicle-list-create"),
    path("Vehicles/<str:pk>/", VehicleDetailAPIView.as_view(), name="vehicle-detail"),
]
