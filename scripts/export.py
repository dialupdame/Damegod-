#!/usr/bin/env python3
"""Export inventory to CSV or JSON."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from plant_inventory.export.exporters import export_csv, export_json
from plant_inventory.json_store.store import JsonInventoryStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Export plant inventory")
    parser.add_argument("format", choices=["csv", "json"])
    parser.add_argument("-o", "--output", required=True, help="Output file path")
    args = parser.parse_args()

    store = JsonInventoryStore()
    plants = store.list_plants()
    output = Path(args.output)

    if args.format == "csv":
        path = export_csv(plants, output)
    else:
        path = export_json(plants, output)

    print(f"Exported {len(plants)} plant(s) to {path}")


if __name__ == "__main__":
    main()
