"""SQLite connection and schema initialization."""

from __future__ import annotations

import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path("data/plants.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS id_sequence (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    next_number INTEGER NOT NULL DEFAULT 1
);

INSERT OR IGNORE INTO id_sequence (id, next_number) VALUES (1, 1);

CREATE TABLE IF NOT EXISTS plants (
    plant_id TEXT PRIMARY KEY,
    building TEXT NOT NULL DEFAULT '',
    floor TEXT NOT NULL DEFAULT '',
    area TEXT NOT NULL DEFAULT '',
    detailed_location TEXT NOT NULL DEFAULT '',
    plant_species TEXT NOT NULL DEFAULT '',
    pot_type TEXT NOT NULL DEFAULT '',
    pot_size TEXT NOT NULL DEFAULT '',
    quantity INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'Active',
    notes TEXT NOT NULL DEFAULT '',
    date_added TEXT NOT NULL,
    last_updated TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS plant_photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plant_id TEXT NOT NULL,
    filename TEXT NOT NULL,
    stored_path TEXT NOT NULL,
    timestamp TEXT,
    caption TEXT NOT NULL DEFAULT '',
    gps_lat REAL,
    gps_lon REAL,
    FOREIGN KEY (plant_id) REFERENCES plants(plant_id)
);

CREATE INDEX IF NOT EXISTS idx_plants_building ON plants(building);
CREATE INDEX IF NOT EXISTS idx_plants_floor ON plants(floor);
CREATE INDEX IF NOT EXISTS idx_plants_status ON plants(status);
CREATE INDEX IF NOT EXISTS idx_photos_plant_id ON plant_photos(plant_id);
"""


def get_db_path() -> Path:
    return DEFAULT_DB_PATH


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn
