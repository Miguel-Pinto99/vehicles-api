from http import HTTPStatus

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from vehicles_api.owners.models import Owner

pytestmark = pytest.mark.django_db


def test_owner_create_read_update_delete():
    client = APIClient()
    created = client.post(reverse("owner-list-create"), {"name": "Test", "age": 30})
    assert created.status_code == HTTPStatus.CREATED
    url = reverse("owner-detail", args=[created.data["id"]])

    assert client.get(url).data["name"] == "Test"
    updated = client.put(url, {"name": "Test Two", "age": 31})
    assert updated.data["name"] == "Test Two"
    assert client.delete(url).status_code == HTTPStatus.NO_CONTENT
    assert client.get(url).status_code == HTTPStatus.NOT_FOUND
    assert not Owner.objects.exists()


def test_owner_rejects_invalid_data():
    response = APIClient().post(reverse("owner-list-create"), {"name": "Test"})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert "age" in response.data
