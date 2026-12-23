"""Store vehicle specifications taken from the RDW (Dutch vehicle registry)."""

import logging
import re
from typing import Any

import requests

from vehicles_api.services.http_client import HTTPClient
from vehicles_api.specifications.models import Specification
from vehicles_api.vehicles.models import Vehicle

logger = logging.getLogger(__name__)

RDW_BASE_URL = "https://opendata.rdw.nl/resource/"
# RDW publishes the fuel type in a separate dataset from the vehicle itself.
VEHICLE_DATASET = "m9d7-ebf2.json"
FUEL_DATASET = "8ys7-d773.json"


def update_specifications(vehicle: Vehicle) -> None:
    """Create or update the specifications of a vehicle from the RDW records.

    The vehicle is kept even when the RDW is unreachable or does not know the
    plate, so registering a vehicle never depends on the external service.
    """
    # The RDW indexes plates in upper case without dashes or spaces.
    plate = re.sub(r"[^A-Z0-9]", "", vehicle.plate.upper())
    if not plate:
        logger.warning("Plate %r cannot be looked up in the RDW", vehicle.plate)
        return

    try:
        record = fetch_record(VEHICLE_DATASET, plate)
        if not record:
            logger.info("The RDW has no vehicle with plate %s", plate)
            return
        fuel_record = fetch_record(FUEL_DATASET, plate)
    except (requests.RequestException, ValueError):
        logger.warning(
            "RDW lookup failed; specifications of %s were not updated",
            plate,
            exc_info=True,
        )
        return

    Specification.objects.update_or_create(
        vehicle=vehicle,
        defaults=parse_specifications(record, fuel_record),
    )


def fetch_record(dataset: str, plate: str) -> dict[str, Any]:
    """Return the first RDW record for the plate, or an empty dict."""
    records = HTTPClient(RDW_BASE_URL).get(dataset, params={"kenteken": plate})
    if not isinstance(records, list):
        msg = f"Unexpected RDW response for dataset {dataset}"
        raise ValueError(msg)  # noqa: TRY004
    return records[0] if records else {}


def parse_specifications(
    record: dict[str, Any],
    fuel_record: dict[str, Any],
) -> dict[str, Any]:
    """Map RDW fields to model fields, leaving out the ones the RDW lacks."""
    # Dates come as YYYYMMDD; only the year is stored.
    first_admission = record.get("datum_eerste_toelating", "")
    specifications = {
        "brand": record.get("merk"),
        "model": record.get("handelsbenaming"),
        "first_registry": int(first_admission[:4]) if first_admission else None,
        "fuel": fuel_record.get("brandstof_omschrijving"),
        "color": record.get("eerste_kleur"),
    }
    return {field: value for field, value in specifications.items() if value}
