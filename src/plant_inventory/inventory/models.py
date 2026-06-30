"""Plant domain models."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class PlantStatus(str, Enum):
    ACTIVE = "Active"
    NEEDS_REVIEW = "Needs Review"
    MISSING = "Missing"
    MOVED = "Moved"
    REMOVED = "Removed"


@dataclass
class PlantPhoto:
    filename: str
    stored_path: str
    timestamp: str | None = None
    caption: str = ""
    gps_lat: float | None = None
    gps_lon: float | None = None
    id: int | None = None
    plant_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "plant_id": self.plant_id,
            "filename": self.filename,
            "stored_path": self.stored_path,
            "timestamp": self.timestamp,
            "caption": self.caption,
            "gps_lat": self.gps_lat,
            "gps_lon": self.gps_lon,
        }


@dataclass
class Plant:
    plant_id: str
    building: str = ""
    floor: str = ""
    area: str = ""
    detailed_location: str = ""
    plant_species: str = ""
    pot_type: str = ""
    pot_size: str = ""
    quantity: int = 1
    status: PlantStatus = PlantStatus.ACTIVE
    notes: str = ""
    date_added: str = ""
    last_updated: str = ""
    photos: list[PlantPhoto] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "plant_id": self.plant_id,
            "building": self.building,
            "floor": self.floor,
            "area": self.area,
            "detailed_location": self.detailed_location,
            "plant_species": self.plant_species,
            "pot_type": self.pot_type,
            "pot_size": self.pot_size,
            "quantity": self.quantity,
            "status": self.status.value,
            "notes": self.notes,
            "date_added": self.date_added,
            "last_updated": self.last_updated,
            "photos": [p.to_dict() for p in self.photos],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Plant:
        photos = [
            PlantPhoto(
                filename=p.get("filename", ""),
                stored_path=p.get("stored_path", ""),
                timestamp=p.get("timestamp"),
                caption=p.get("caption", ""),
                gps_lat=p.get("gps_lat"),
                gps_lon=p.get("gps_lon"),
                id=p.get("id"),
                plant_id=p.get("plant_id"),
            )
            for p in data.get("photos", [])
        ]
        return cls(
            plant_id=data["plant_id"],
            building=data.get("building", ""),
            floor=data.get("floor", ""),
            area=data.get("area", ""),
            detailed_location=data.get("detailed_location", ""),
            plant_species=data.get("plant_species", ""),
            pot_type=data.get("pot_type", ""),
            pot_size=data.get("pot_size", ""),
            quantity=int(data.get("quantity", 1)),
            status=PlantStatus(data.get("status", PlantStatus.ACTIVE.value)),
            notes=data.get("notes", ""),
            date_added=data.get("date_added", ""),
            last_updated=data.get("last_updated", ""),
            photos=photos,
        )
