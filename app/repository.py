from __future__ import annotations

from typing import Dict, Any, Tuple

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db import SessionLocal
from app.models import Car


def _apply_updates(car: Car, data: Dict[str, Any]) -> bool:
    """Update car fields. Returns True if any field changed."""
    changed = False

    # Always update these if we have meaningful values
    for field in ("title", "price_usd", "odometer", "car_number", "car_vin"):
        if field in data and data[field] not in (None, "", 0):
            new_val = data[field]
            old_val = getattr(car, field)
            if new_val != old_val:
                setattr(car, field, new_val)
                changed = True

    # Fill only if empty in DB
    for field in ("username", "phone_number", "image_url", "images_count"):
        new_val = data.get(field)
        old_val = getattr(car, field)
        if old_val in (None, "") and new_val not in (None, ""):
            setattr(car, field, new_val)
            changed = True

    # Last seen timestamp
    if data.get("datetime_found"):
        if data["datetime_found"] != car.datetime_found:
            car.datetime_found = data["datetime_found"]
            changed = True

    return changed


def upsert_car(data: dict) -> Tuple[str, bool]:
    """
    Insert new car or update existing.
    Returns (status, changed):
      - status: "saved" | "updated" | "exists"
      - changed: True if DB was modified
    """
    session = SessionLocal()
    try:
        car = session.execute(select(Car).where(Car.url == data["url"])).scalar_one_or_none()

        if car is None:
            session.add(Car(**data))
            session.commit()
            return "saved", True

        changed = _apply_updates(car, data)
        if changed:
            session.commit()
            return "updated", True

        return "exists", False

    except IntegrityError:
        session.rollback()
        return "exists", False
    finally:
        session.close()
