"""Export plant inventory to CSV and JSON."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from plant_inventory.inventory.models import Plant

PLANT_FIELDS = [
    "plant_id",
    "building",
    "floor",
    "area",
    "detailed_location",
    "plant_species",
    "pot_type",
    "pot_size",
    "quantity",
    "status",
    "notes",
    "date_added",
    "last_updated",
    "photo_count",
    "photo_filenames",
]


def export_json(plants: list[Plant], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "export_format": "chevron-plant-inventory",
        "version": "0.1.0",
        "plant_count": len(plants),
        "plants": [p.to_dict() for p in plants],
    }
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path


def export_csv(plants: list[Plant], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=PLANT_FIELDS)
        writer.writeheader()
        for plant in plants:
            writer.writerow(
                {
                    "plant_id": plant.plant_id,
                    "building": plant.building,
                    "floor": plant.floor,
                    "area": plant.area,
                    "detailed_location": plant.detailed_location,
                    "plant_species": plant.plant_species,
                    "pot_type": plant.pot_type,
                    "pot_size": plant.pot_size,
                    "quantity": plant.quantity,
                    "status": plant.status.value,
                    "notes": plant.notes,
                    "date_added": plant.date_added,
                    "last_updated": plant.last_updated,
                    "photo_count": len(plant.photos),
                    "photo_filenames": "; ".join(p.filename for p in plant.photos),
                }
            )
    return output_path


def export_excel(plants: list[Plant], output_path: Path) -> Path:
    """Placeholder for future Excel export (Phase 2+)."""
    raise NotImplementedError(
        "Excel export is planned for a future phase. Use CSV or JSON for now."
    )
