"""Inventory business logic — Plant ID assignment and CRUD orchestration."""

from __future__ import annotations

from pathlib import Path

from plant_inventory.database.repository import PlantRepository
from plant_inventory.inventory.models import Plant, PlantPhoto, PlantStatus
from plant_inventory.photos.processor import PhotoMetadata, store_photo


class InventoryService:
    """Orchestrates plant creation, updates, and photo attachment."""

    def __init__(self, repo: PlantRepository, upload_dir: Path | None = None) -> None:
        self._repo = repo
        self._upload_dir = upload_dir or Path("data/uploads")

    def create_plant(
        self,
        *,
        building: str = "",
        floor: str = "",
        area: str = "",
        detailed_location: str = "",
        plant_species: str = "",
        pot_type: str = "",
        pot_size: str = "",
        quantity: int = 1,
        status: PlantStatus = PlantStatus.ACTIVE,
        notes: str = "",
        photo_paths: list[Path] | None = None,
    ) -> Plant:
        plant_id = self._repo.allocate_plant_id()
        plant = Plant(
            plant_id=plant_id,
            building=building,
            floor=floor,
            area=area,
            detailed_location=detailed_location,
            plant_species=plant_species,
            pot_type=pot_type,
            pot_size=pot_size,
            quantity=quantity,
            status=status,
            notes=notes,
        )

        if photo_paths:
            for path in photo_paths:
                meta = store_photo(path, plant_id, self._upload_dir)
                plant.photos.append(self._photo_from_metadata(meta))

        return self._repo.create(plant)

    def create_from_metadata(
        self,
        metadata: PhotoMetadata,
        *,
        building: str = "",
        floor: str = "",
        area: str = "",
        plant_species: str = "",
        pot_type: str = "",
        pot_size: str = "",
        quantity: int = 1,
        status: PlantStatus = PlantStatus.NEEDS_REVIEW,
        notes: str = "",
    ) -> Plant:
        """Create a plant from extracted photo metadata."""
        detailed_location = metadata.caption or metadata.suggested_location
        return self.create_plant(
            building=building,
            floor=floor,
            area=area,
            detailed_location=detailed_location,
            plant_species=plant_species,
            pot_type=pot_type,
            pot_size=pot_size,
            quantity=quantity,
            status=status,
            notes=notes,
            photo_paths=[metadata.source_path] if metadata.source_path else None,
        )

    def update_plant(self, plant: Plant) -> Plant:
        return self._repo.update(plant)

    def get_plant(self, plant_id: str) -> Plant | None:
        return self._repo.get(plant_id)

    def list_plants(self) -> list[Plant]:
        return self._repo.list_all()

    def delete_plant(self, plant_id: str) -> bool:
        return self._repo.delete(plant_id)

    def add_photos(self, plant_id: str, photo_paths: list[Path]) -> Plant:
        plant = self._repo.get(plant_id)
        if plant is None:
            raise ValueError(f"Plant not found: {plant_id}")
        for path in photo_paths:
            meta = store_photo(path, plant_id, self._upload_dir)
            self._repo.add_photo(plant_id, self._photo_from_metadata(meta))
        updated = self._repo.get(plant_id)
        if updated is None:
            raise RuntimeError(f"Plant disappeared after update: {plant_id}")
        return updated

    def dashboard(self) -> dict:
        return self._repo.dashboard_stats()

    @staticmethod
    def _photo_from_metadata(meta: PhotoMetadata) -> PlantPhoto:
        return PlantPhoto(
            filename=meta.filename,
            stored_path=meta.stored_path,
            timestamp=meta.timestamp,
            caption=meta.caption,
            gps_lat=meta.gps_lat,
            gps_lon=meta.gps_lon,
        )
