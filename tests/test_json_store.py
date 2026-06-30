"""Tests for JSON-first inventory store."""

from pathlib import Path

import pytest

from plant_inventory.export.exporters import export_csv, export_json
from plant_inventory.inventory.models import PlantStatus
from plant_inventory.json_store.store import JsonInventoryStore


@pytest.fixture
def store(tmp_path: Path) -> JsonInventoryStore:
    return JsonInventoryStore(
        inventory_path=tmp_path / "inventory.json",
        sequence_path=tmp_path / "id_sequence.json",
    )


def test_plant_id_sequence(store: JsonInventoryStore) -> None:
    p1 = store.add_plant({"building": "HQ", "floor": "1"})
    p2 = store.add_plant({"building": "HQ", "floor": "2"})
    assert p1.plant_id == "PLT-0001"
    assert p2.plant_id == "PLT-0002"


def test_plant_id_never_reused(store: JsonInventoryStore) -> None:
    p1 = store.add_plant({"building": "A"})
    data = store.load_inventory()
    data["plants"] = [p for p in data["plants"] if p["plant_id"] != p1.plant_id]
    store.save_inventory(data)
    p2 = store.add_plant({"building": "B"})
    assert p2.plant_id == "PLT-0002"


def test_manual_id_bumps_sequence(store: JsonInventoryStore) -> None:
    store.add_plant({"plant_id": "PLT-0010", "building": "HQ"})
    seq = store.load_sequence()
    assert seq["next_number"] == 11


def test_validate_passes(store: JsonInventoryStore) -> None:
    store.add_plant({"building": "HQ", "plant_species": "Ficus"})
    assert store.validate() == []


def test_dashboard(store: JsonInventoryStore) -> None:
    store.add_plant({"building": "Chevron HQ", "floor": "3"})
    store.add_plant({"building": "Chevron HQ", "floor": "4"})
    stats = store.dashboard()
    assert stats["total_plants"] == 2
    assert stats["by_building"]["Chevron HQ"] == 2


def test_export(store: JsonInventoryStore, tmp_path: Path) -> None:
    store.add_plant({"building": "A", "plant_species": "Ficus", "status": PlantStatus.ACTIVE.value})
    plants = store.list_plants()
    json_out = tmp_path / "out.json"
    csv_out = tmp_path / "out.csv"
    export_json(plants, json_out)
    export_csv(plants, csv_out)
    assert "PLT-0001" in json_out.read_text()
    assert "PLT-0001" in csv_out.read_text()
