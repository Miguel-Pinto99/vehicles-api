from typing import Any

from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from .models import Vehicle


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = "__all__"

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        # Form submissions send "" for an omitted plate, and "" is the model default.
        if not attrs.get("plate"):
            attrs.pop("plate", None)
        if self.instance is None:
            if "plate" not in attrs:
                raise serializers.ValidationError(
                    {"plate": _("This field is required.")},
                )
        elif attrs.get("plate", self.instance.plate) != self.instance.plate:
            # Saving a new primary key would create a second vehicle.
            raise serializers.ValidationError(
                {"plate": _("The plate of a vehicle cannot be changed.")},
            )
        return attrs
