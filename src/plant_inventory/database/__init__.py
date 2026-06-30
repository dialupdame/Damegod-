"""Database layer — SQLite persistence with migration-ready schema."""

from plant_inventory.database.connection import get_connection, get_db_path
from plant_inventory.database.repository import PlantRepository

__all__ = ["get_connection", "get_db_path", "PlantRepository"]
