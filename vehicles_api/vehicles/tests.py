from http import HTTPStatus
from unittest.mock import Mock

import pytest
import requests
from django.urls import reverse
from rest_framework.test import APIClient

from vehicles_api.owners.models import Owner
from vehicles_api.specifications.models import Specification
from vehicles_api.vehicles.models import Vehicle

pytestmark = pytest.mark.django_db

PLATE = "te-st-01"
# Made-up records in the shape of the two RDW datasets.
VEHICLE_RECORD = {
    "merk": "TESTBRAND",
    "handelsbenaming": "TESTMODEL",
    "datum_eerste_toelating": "20150312",
    "eerste_kleur": "BLUE",
}
FUEL_RECORD = {"brandstof_omschrijving": "Electric"}


@pytest.fixture
def rdw(monkeypatch):
    """Replace the network call, so no test reaches the real RDW."""

    def respond(url, params, timeout):
        record = FUEL_RECORD if "8ys7-d773" in url else VEHICLE_RECORD
        return Mock(json=Mock(return_value=[record]))

    fake = Mock(side_effect=respond)
    monkeypatch.setattr(requests, "get", fake)
    return fake


@pytest.fixture
def owner():
    return Owner.objects.create(name="Test", age=30)


def create_vehicle(owner, **overrides):
    data = {"plate": PLATE, "type": "CAR", "owner": owner.pk, **overrides}
    return APIClient().post(reverse("vehicle-list-create"), data)


def test_create_stores_rdw_specifications(rdw, owner):
    assert create_vehicle(owner).status_code == HTTPStatus.CREATED

    specification = Specification.objects.get(pk=PLATE)
    assert specification.brand == "TESTBRAND"
    assert specification.model == "TESTMODEL"
    assert specification.first_registry == 2015  # noqa: PLR2004
    assert specification.fuel == "Electric"
    assert specification.color == "BLUE"
    assert rdw.call_args.kwargs["params"] == {"kenteken": "TEST01"}
    assert rdw.call_args.kwargs["timeout"] > 0


@pytest.mark.parametrize(
    "failure",
    [
        requests.ConnectionError("offline"),
        requests.Timeout("slow"),
        ValueError("not JSON"),
    ],
)
def test_create_succeeds_when_rdw_is_unreachable(rdw, owner, caplog, failure):
    rdw.side_effect = failure

    assert create_vehicle(owner).status_code == HTTPStatus.CREATED
    assert Vehicle.objects.filter(pk=PLATE).exists()
    assert not Specification.objects.exists()
    assert "RDW lookup failed" in caplog.text


def test_create_succeeds_when_rdw_has_no_record(rdw, owner):
    rdw.side_effect = None
    rdw.return_value = Mock(json=Mock(return_value=[]))

    assert create_vehicle(owner).status_code == HTTPStatus.CREATED
    assert not Specification.objects.exists()


def test_create_requires_plate(rdw, owner):
    response = APIClient().post(reverse("vehicle-list-create"), {"owner": owner.pk})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert not Vehicle.objects.exists()


@pytest.mark.parametrize("body_format", ["multipart", "json"])
def test_read_update_delete(rdw, owner, body_format):
    create_vehicle(owner)
    client = APIClient()
    url = reverse("vehicle-detail", args=[PLATE])

    assert client.get(url).data["plate"] == PLATE
    body = {"type": "TRUCK", "owner": owner.pk}
    updated = client.put(url, body, format=body_format)
    assert updated.data["type"] == "TRUCK"
    assert client.delete(url).status_code == HTTPStatus.NO_CONTENT
    assert client.get(url).status_code == HTTPStatus.NOT_FOUND
    assert not Specification.objects.exists()


def test_update_keeps_specifications_when_rdw_is_unreachable(rdw, owner):
    create_vehicle(owner)
    rdw.side_effect = requests.ConnectionError("offline")

    url = reverse("vehicle-detail", args=[PLATE])
    response = APIClient().put(url, {"type": "TRUCK", "owner": owner.pk})

    assert response.status_code == HTTPStatus.OK
    assert Specification.objects.get(pk=PLATE).brand == "TESTBRAND"


def test_plate_cannot_be_changed(rdw, owner):
    create_vehicle(owner)

    url = reverse("vehicle-detail", args=[PLATE])
    response = APIClient().put(url, {"plate": "OTHER", "owner": owner.pk})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert Vehicle.objects.count() == 1
