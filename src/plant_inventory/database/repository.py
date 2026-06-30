"""Plant and photo persistence."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from typing import Any

from plant_inventory.inventory.models import Plant, PlantPhoto, PlantStatus


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _row_to_plant(row: sqlite3.Row, photos: list[PlantPhoto]) -> Plant:
    return Plant(
        plant_id=row["plant_id"],
        building=row["building"],
        floor=row["floor"],
        area=row["area"],
        detailed_location=row["detailed_location"],
        plant_species=row["plant_species"],
        pot_type=row["pot_type"],
        pot_size=row["pot_size"],
        quantity=row["quantity"],
        status=PlantStatus(row["status"]),
        notes=row["notes"],
        date_added=row["date_added"],
        last_updated=row["last_updated"],
        photos=photos,
    )


def _row_to_photo(row: sqlite3.Row) -> PlantPhoto:
    return PlantPhoto(
        id=row["id"],
        plant_id=row["plant_id"],
        filename=row["filename"],
        stored_path=row["stored_path"],
        timestamp=row["timestamp"],
        caption=row["caption"] or "",
        gps_lat=row["gps_lat"],
        gps_lon=row["gps_lon"],
    )


class PlantRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def allocate_plant_id(self) -> str:
        cursor = self._conn.execute(
            "UPDATE id_sequence SET next_number = next_number + 1 WHERE id = 1 RETURNING next_number - 1"
        )
        row = cursor.fetchone()
        if row is None:
            raise RuntimeError("Failed to allocate plant ID")
        number = row[0]
        return f"PLT-{number:04d}"

    def create(self, plant: Plant) -> Plant:
        now = _now_iso()
        if not plant.date_added:
            plant.date_added = now
        plant.last_updated = now

        self._conn.execute(
            """
            INSERT INTO plants (
                plant_id, building, floor, area, detailed_location,
                plant_species, pot_type, pot_size, quantity, status,
                notes, date_added, last_updated
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                plant.plant_id,
                plant.building,
                plant.floor,
                plant.area,
                plant.detailed_location,
                plant.plant_species,
                plant.pot_type,
                plant.pot_size,
                plant.quantity,
                plant.status.value,
                plant.notes,
                plant.date_added,
                plant.last_updated,
            ),
        )
        for photo in plant.photos:
            self._insert_photo(plant.plant_id, photo)
        self._conn.commit()
        return self.get(plant.plant_id)  # type: ignore[return-value]

    def _insert_photo(self, plant_id: str, photo: PlantPhoto) -> None:
        cursor = self._conn.execute(
            """
            INSERT INTO plant_photos (
                plant_id, filename, stored_path, timestamp, caption, gps_lat, gps_lon
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                plant_id,
                photo.filename,
                photo.stored_path,
                photo.timestamp,
                photo.caption,
                photo.gps_lat,
                photo.gps_lon,
            ),
        )
        photo.id = cursor.lastrowid

    def update(self, plant: Plant) -> Plant:
        plant.last_updated = _now_iso()
        self._conn.execute(
            """
            UPDATE plants SET
                building = ?, floor = ?, area = ?, detailed_location = ?,
                plant_species = ?, pot_type = ?, pot_size = ?, quantity = ?,
                status = ?, notes = ?, last_updated = ?
            WHERE plant_id = ?
            """,
            (
                plant.building,
                plant.floor,
                plant.area,
                plant.detailed_location,
                plant.plant_species,
                plant.pot_type,
                plant.pot_size,
                plant.quantity,
                plant.status.value,
                plant.notes,
                plant.last_updated,
                plant.plant_id,
            ),
        )
        self._conn.commit()
        return self.get(plant.plant_id)  # type: ignore[return-value]

    def add_photo(self, plant_id: str, photo: PlantPhoto) -> PlantPhoto:
        self._insert_photo(plant_id, photo)
        self._conn.execute(
            "UPDATE plants SET last_updated = ? WHERE plant_id = ?",
            (_now_iso(), plant_id),
        )
        self._conn.commit()
        return photo

    def get(self, plant_id: str) -> Plant | None:
        row = self._conn.execute(
            "SELECT * FROM plants WHERE plant_id = ?", (plant_id,)
        ).fetchone()
        if row is None:
            return None
        photos = self._get_photos(plant_id)
        return _row_to_plant(row, photos)

    def _get_photos(self, plant_id: str) -> list[PlantPhoto]:
        rows = self._conn.execute(
            "SELECT * FROM plant_photos WHERE plant_id = ? ORDER BY id",
            (plant_id,),
        ).fetchall()
        return [_row_to_photo(r) for r in rows]

    def list_all(self, order_by: str = "plant_id") -> list[Plant]:
        allowed = {"plant_id", "date_added", "last_updated", "building", "floor"}
        if order_by not in allowed:
            order_by = "plant_id"
        rows = self._conn.execute(
            f"SELECT * FROM plants ORDER BY {order_by}"
        ).fetchall()
        return [_row_to_plant(r, self._get_photos(r["plant_id"])) for r in rows]

    def delete(self, plant_id: str) -> bool:
        self._conn.execute("DELETE FROM plant_photos WHERE plant_id = ?", (plant_id,))
        cursor = self._conn.execute(
            "DELETE FROM plants WHERE plant_id = ?", (plant_id,)
        )
        self._conn.commit()
        return cursor.rowcount > 0

    def dashboard_stats(self) -> dict[str, Any]:
        total = self._conn.execute("SELECT COUNT(*) FROM plants").fetchone()[0]
        by_building = dict(
            self._conn.execute(
                "SELECT building, COUNT(*) FROM plants GROUP BY building ORDER BY COUNT(*) DESC"
            ).fetchall()
        )
        by_floor = dict(
            self._conn.execute(
                "SELECT floor, COUNT(*) FROM plants GROUP BY floor ORDER BY COUNT(*) DESC"
            ).fetchall()
        )
        recently_added = [
            _row_to_plant(r, self._get_photos(r["plant_id"]))
            for r in self._conn.execute(
                "SELECT * FROM plants ORDER BY date_added DESC LIMIT 10"
            ).fetchall()
        ]
        missing_photos = [
            _row_to_plant(r, [])
            for r in self._conn.execute(
                """
                SELECT p.* FROM plants p
                LEFT JOIN plant_photos ph ON p.plant_id = ph.plant_id
                GROUP BY p.plant_id
                HAVING COUNT(ph.id) = 0
                ORDER BY p.plant_id
                """
            ).fetchall()
        ]
        return {
            "total_plants": total,
            "by_building": by_building,
            "by_floor": by_floor,
            "recently_added": recently_added,
            "missing_photos": missing_photos,
        }
