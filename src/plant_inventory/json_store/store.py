"""Read/write plant inventory as JSON files."""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from plant_inventory.inventory.models import Plant, PlantPhoto, PlantStatus

DEFAULT_INVENTORY_PATH = Path("data/inventory.json")
DEFAULT_SEQUENCE_PATH = Path("data/id_sequence.json")


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _empty_inventory() -> dict[str, Any]:
    return {
        "version": "0.1.0",
        "last_updated": _now_iso(),
        "plants": [],
    }


def _empty_sequence() -> dict[str, Any]:
    return {"next_number": 1}


class JsonInventoryStore:
    """Agent-friendly JSON persistence for the plant inventory."""

    def __init__(
        self,
        inventory_path: Path | None = None,
        sequence_path: Path | None = None,
    ) -> None:
        self.inventory_path = inventory_path or DEFAULT_INVENTORY_PATH
        self.sequence_path = sequence_path or DEFAULT_SEQUENCE_PATH

    def load_inventory(self) -> dict[str, Any]:
        if not self.inventory_path.exists():
            return _empty_inventory()
        return json.loads(self.inventory_path.read_text(encoding="utf-8"))

    def save_inventory(self, data: dict[str, Any]) -> None:
        data["last_updated"] = _now_iso()
        self.inventory_path.parent.mkdir(parents=True, exist_ok=True)
        self.inventory_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    def load_sequence(self) -> dict[str, Any]:
        if not self.sequence_path.exists():
            return _empty_sequence()
        return json.loads(self.sequence_path.read_text(encoding="utf-8"))

    def save_sequence(self, data: dict[str, Any]) -> None:
        self.sequence_path.parent.mkdir(parents=True, exist_ok=True)
        self.sequence_path.write_text(
            json.dumps(data, indent=2) + "\n",
            encoding="utf-8",
        )

    def allocate_plant_id(self) -> str:
        seq = self.load_sequence()
        number = int(seq["next_number"])
        seq["next_number"] = number + 1
        self.save_sequence(seq)
        return f"PLT-{number:04d}"

    def list_plants(self) -> list[Plant]:
        data = self.load_inventory()
        return [Plant.from_dict(p) for p in data.get("plants", [])]

    def get_plant(self, plant_id: str) -> Plant | None:
        for plant in self.list_plants():
            if plant.plant_id == plant_id.upper():
                return plant
        return None

    def add_plant(self, plant: Plant | dict[str, Any]) -> Plant:
        if isinstance(plant, dict):
            if "plant_id" not in plant or not plant["plant_id"]:
                plant["plant_id"] = self.allocate_plant_id()
            now = _now_iso()
            plant.setdefault("date_added", now)
            plant.setdefault("last_updated", now)
            plant.setdefault("status", PlantStatus.ACTIVE.value)
            plant.setdefault("quantity", 1)
            plant.setdefault("photos", [])
            plant_obj = Plant.from_dict(plant)
        else:
            plant_obj = plant
            if not plant_obj.plant_id:
                plant_obj.plant_id = self.allocate_plant_id()
            now = _now_iso()
            if not plant_obj.date_added:
                plant_obj.date_added = now
            plant_obj.last_updated = now

        data = self.load_inventory()
        plants = data.setdefault("plants", [])

        if any(p["plant_id"] == plant_obj.plant_id for p in plants):
            raise ValueError(f"Plant ID already exists: {plant_obj.plant_id}")

        plants.append(plant_obj.to_dict())
        self.save_inventory(data)
        self._sync_sequence_after_id(plant_obj.plant_id)
        return plant_obj

    def _sync_sequence_after_id(self, plant_id: str) -> None:
        """Ensure id_sequence stays ahead of manually assigned IDs."""
        if not plant_id.startswith("PLT-"):
            return
        try:
            num = int(plant_id.split("-")[1]) + 1
        except (IndexError, ValueError):
            return
        seq = self.load_sequence()
        if num > int(seq["next_number"]):
            seq["next_number"] = num
            self.save_sequence(seq)

    def update_plant(self, plant: Plant) -> Plant:
        data = self.load_inventory()
        plants = data.get("plants", [])
        for i, p in enumerate(plants):
            if p["plant_id"] == plant.plant_id:
                plant.last_updated = _now_iso()
                plants[i] = plant.to_dict()
                self.save_inventory(data)
                return plant
        raise ValueError(f"Plant not found: {plant.plant_id}")

    def validate(self) -> list[str]:
        """Return a list of validation errors (empty = valid)."""
        errors: list[str] = []
        data = self.load_inventory()
        plants = data.get("plants", [])
        seen_ids: set[str] = set()

        for i, p in enumerate(plants):
            prefix = f"plants[{i}]"
            pid = p.get("plant_id", "")
            if not pid:
                errors.append(f"{prefix}: missing plant_id")
            elif pid in seen_ids:
                errors.append(f"{prefix}: duplicate plant_id {pid}")
            else:
                seen_ids.add(pid)

            if not pid.startswith("PLT-"):
                errors.append(f"{prefix}: invalid plant_id format (expected PLT-NNNN)")

            qty = p.get("quantity", 1)
            if not isinstance(qty, int) or qty < 1:
                errors.append(f"{prefix}: quantity must be a positive integer")

            status = p.get("status", "Active")
            valid_statuses = {s.value for s in PlantStatus}
            if status not in valid_statuses:
                errors.append(f"{prefix}: invalid status '{status}'")

        seq = self.load_sequence()
        next_num = int(seq.get("next_number", 1))
        max_id = 0
        for p in plants:
            pid = p.get("plant_id", "")
            if pid.startswith("PLT-"):
                try:
                    max_id = max(max_id, int(pid.split("-")[1]))
                except (IndexError, ValueError):
                    pass
        if next_num <= max_id:
            errors.append(
                f"id_sequence next_number ({next_num}) should be > highest issued ID ({max_id})"
            )

        return errors

    def dashboard(self) -> dict[str, Any]:
        plants = self.list_plants()
        by_building = Counter(p.building or "(unspecified)" for p in plants)
        by_floor = Counter(p.floor or "(unspecified)" for p in plants)
        recently_added = sorted(plants, key=lambda p: p.date_added, reverse=True)[:10]
        missing_photos = [p for p in plants if not p.photos]

        return {
            "total_plants": len(plants),
            "by_building": dict(by_building.most_common()),
            "by_floor": dict(by_floor.most_common()),
            "recently_added": recently_added,
            "missing_photos": missing_photos,
        }
