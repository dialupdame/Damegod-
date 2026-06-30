#!/usr/bin/env python3
"""Show the next available Plant ID without allocating it."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from plant_inventory.json_store.store import JsonInventoryStore


def main() -> None:
    store = JsonInventoryStore()
    seq = store.load_sequence()
    number = int(seq["next_number"])
    print(f"Next Plant ID: PLT-{number:04d}")


if __name__ == "__main__":
    main()
