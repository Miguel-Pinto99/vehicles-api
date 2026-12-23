from drf_spectacular.utils import OpenApiResponse
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Owner
from .serializers import OwnerSerializer


class OwnerListAPIView(APIView):
    serializer_class = OwnerSerializer

    def get(self, request: Request) -> Response:
        serializer = OwnerSerializer(Owner.objects.all(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        responses={
            201: OwnerSerializer,
            400: OpenApiResponse(description="Bad Request"),
        }
    )
    def post(self, request: Request) -> Response:
        serializer = OwnerSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OwnerDetailAPIView(APIView):
    serializer_class = OwnerSerializer

    def get_object(self, pk: int) -> Owner | None:
        return Owner.objects.filter(pk=pk).first()

    def get(self, request: Request, pk: int) -> Response:
        owner = self.get_object(pk)
        if owner is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(OwnerSerializer(owner).data)

    @extend_schema(
        responses={
            200: OwnerSerializer,
            400: OpenApiResponse(description="Bad Request"),
        }
    )
    def put(self, request: Request, pk: int) -> Response:
        owner = self.get_object(pk)
        if owner is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = OwnerSerializer(owner, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request: Request, pk: int) -> Response:
        owner = self.get_object(pk)
        if owner is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        owner.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
