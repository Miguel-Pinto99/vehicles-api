from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Specification
from .serializer import SpecificationSerializer


class SpecificationsListAPIView(APIView):
    serializer_class = SpecificationSerializer

    def get(self, request: Request) -> Response:
        serializer = SpecificationSerializer(Specification.objects.all(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SpecificationsDetailAPIView(APIView):
    serializer_class = SpecificationSerializer

    def get(self, request: Request, pk: str) -> Response:
        specification = Specification.objects.filter(pk=pk).first()
        if specification is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = SpecificationSerializer(specification)
        return Response(serializer.data, status=status.HTTP_200_OK)
