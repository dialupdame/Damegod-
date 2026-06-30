"""Basic tests for plant inventory core logic."""

from pathlib import Path

import pytest

from plant_inventory.database.connection import get_connection
from plant_inventory.database.repository import PlantRepository
from plant_inventory.export.exporters import export_csv, export_json
from plant_inventory.inventory.models import PlantStatus
from plant_inventory.inventory.service import InventoryService


@pytest.fixture
def service(tmp_path: Path) -> InventoryService:
    db_path = tmp_path / "test.db"
    conn = get_connection(db_path)
    repo = PlantRepository(conn)
    upload_dir = tmp_path / "uploads"
    return InventoryService(repo, upload_dir=upload_dir)


def test_plant_id_sequence(service: InventoryService) -> None:
    p1 = service.create_plant(building="Building A", floor="1")
    p2 = service.create_plant(building="Building A", floor="2")
    assert p1.plant_id == "PLT-0001"
    assert p2.plant_id == "PLT-0002"


def test_plant_id_never_reused(service: InventoryService) -> None:
    p1 = service.create_plant(building="A")
    service.delete_plant(p1.plant_id)
    p2 = service.create_plant(building="B")
    assert p2.plant_id == "PLT-0002"


def test_update_plant(service: InventoryService) -> None:
    plant = service.create_plant(building="Old", floor="1")
    plant.building = "New"
    plant.status = PlantStatus.MOVED
    updated = service.update_plant(plant)
    assert updated.building == "New"
    assert updated.status == PlantStatus.MOVED


def test_dashboard_stats(service: InventoryService) -> None:
    service.create_plant(building="Chevron HQ", floor="3")
    service.create_plant(building="Chevron HQ", floor="4")
    stats = service.dashboard()
    assert stats["total_plants"] == 2
    assert stats["by_building"]["Chevron HQ"] == 2


def test_export_json(service: InventoryService, tmp_path: Path) -> None:
    service.create_plant(building="A", plant_species="Ficus")
    out = tmp_path / "export.json"
    export_json(service.list_plants(), out)
    assert out.exists()
    assert "PLT-0001" in out.read_text()


def test_export_csv(service: InventoryService, tmp_path: Path) -> None:
    service.create_plant(building="A")
    out = tmp_path / "export.csv"
    export_csv(service.list_plants(), out)
    text = out.read_text()
    assert "plant_id" in text
    assert "PLT-0001" in text
