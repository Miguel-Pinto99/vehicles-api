from http import HTTPStatus

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from vehicles_api.owners.models import Owner
from vehicles_api.specifications.models import Specification
from vehicles_api.vehicles.models import Vehicle

pytestmark = pytest.mark.django_db


def test_specifications_are_listed_and_read_by_plate():
    owner = Owner.objects.create(name="Test", age=30)
    vehicle = Vehicle.objects.create(plate="TEST01", owner=owner)
    Specification.objects.create(vehicle=vehicle, brand="TESTBRAND")
    client = APIClient()

    listed = client.get(reverse("Specifications-list-create"))
    assert [item["vehicle"] for item in listed.data] == ["TEST01"]

    detail = client.get(reverse("Specifications-detail", args=["TEST01"]))
    assert detail.data["brand"] == "TESTBRAND"

    missing = client.get(reverse("Specifications-detail", args=["NONE"]))
    assert missing.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize("url_name", ["swagger-ui", "api-schema", "home"])
def test_documentation_pages_render(url_name):
    assert APIClient().get(reverse(url_name)).status_code == HTTPStatus.OK
