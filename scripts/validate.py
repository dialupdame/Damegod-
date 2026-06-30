#!/usr/bin/env python3
"""Validate inventory JSON files."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from plant_inventory.json_store.store import JsonInventoryStore


def main() -> None:
    store = JsonInventoryStore()
    errors = store.validate()
    if errors:
        print("Validation FAILED:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)
    plants = store.list_plants()
    print(f"Validation OK — {len(plants)} plant(s)")


if __name__ == "__main__":
    main()
