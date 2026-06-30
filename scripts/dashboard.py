#!/usr/bin/env python3
"""Print inventory dashboard statistics."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from plant_inventory.json_store.store import JsonInventoryStore


def main() -> None:
    store = JsonInventoryStore()
    stats = store.dashboard()

    print("=== Plant Inventory Dashboard ===\n")
    print(f"Total Plants: {stats['total_plants']}")

    print("\nPlants by Building:")
    for building, count in stats["by_building"].items():
        print(f"  {building}: {count}")

    print("\nPlants by Floor:")
    for floor, count in stats["by_floor"].items():
        print(f"  {floor}: {count}")

    print("\nRecently Added:")
    for p in stats["recently_added"][:5]:
        loc = " / ".join(filter(None, [p.building, p.floor, p.area]))
        print(f"  {p.plant_id} — {loc} ({p.date_added})")

    print("\nPlants Missing Photos:")
    if stats["missing_photos"]:
        for p in stats["missing_photos"]:
            print(f"  {p.plant_id} — {p.detailed_location or p.area or '(no location)'}")
    else:
        print("  (none)")


if __name__ == "__main__":
    main()
