"""
Future mapping module — interactive floor maps (Phase 4+).

Planned capabilities:
- Floor plan image upload and calibration
- Pin plants to map coordinates
- Building/floor navigation
- QR code linking to plant records

This module is a placeholder. No implementation in Phase 1.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class MapPin:
    """Placeholder for a plant location on a floor map."""

    plant_id: str
    floor_map_id: str
    x_percent: float
    y_percent: float


class FloorMapService:
    """Placeholder service for future floor map integration."""

    def list_maps(self) -> list:
        raise NotImplementedError("Floor maps are planned for Phase 4.")

    def pin_plant(self, pin: MapPin) -> None:
        raise NotImplementedError("Floor maps are planned for Phase 4.")
