from drf_spectacular.utils import OpenApiResponse
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from vehicles_api.specifications.persistence import update_specifications

from .models import Vehicle
from .serializers import VehicleSerializer


class VehicleListAPIView(APIView):
    serializer_class = VehicleSerializer

    def get(self, request: Request) -> Response:
        serializer = VehicleSerializer(Vehicle.objects.all(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        responses={
            201: VehicleSerializer,
            400: OpenApiResponse(description="Bad Request"),
        }
    )
    def post(self, request: Request) -> Response:
        serializer = VehicleSerializer(data=request.data)
        if serializer.is_valid():
            vehicle = serializer.save()
            update_specifications(vehicle)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VehicleDetailAPIView(APIView):
    serializer_class = VehicleSerializer

    def get_object(self, pk: str) -> Vehicle | None:
        return Vehicle.objects.filter(pk=pk).first()

    def get(self, request: Request, pk: str) -> Response:
        vehicle = self.get_object(pk)
        if vehicle is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(VehicleSerializer(vehicle).data)

    @extend_schema(
        responses={
            200: VehicleSerializer,
            400: OpenApiResponse(description="Bad Request"),
        }
    )
    def put(self, request: Request, pk: str) -> Response:
        vehicle = self.get_object(pk)
        if vehicle is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = VehicleSerializer(vehicle, data=request.data)
        if serializer.is_valid():
            update_specifications(serializer.save())
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request: Request, pk: str) -> Response:
        vehicle = self.get_object(pk)
        if vehicle is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        vehicle.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
