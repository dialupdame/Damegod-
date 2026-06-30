"""CLI utilities for agent-driven plant inventory management."""

from __future__ import annotations

import argparse
import json
import sys

from plant_inventory.export.exporters import export_csv, export_json
from plant_inventory.json_store.store import JsonInventoryStore
from plant_inventory.photos.processor import scan_photo_directory


def _store() -> JsonInventoryStore:
    return JsonInventoryStore()


def cmd_validate(_: argparse.Namespace) -> None:
    errors = _store().validate()
    if errors:
        print("Validation FAILED:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)
    count = len(_store().list_plants())
    print(f"Validation OK — {count} plant(s)")


def cmd_dashboard(_: argparse.Namespace) -> None:
    stats = _store().dashboard()
    print("\n=== Plant Inventory Dashboard ===\n")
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


def cmd_export(args: argparse.Namespace) -> None:
    from pathlib import Path

    store = _store()
    plants = store.list_plants()
    output = Path(args.output)
    if args.format == "csv":
        path = export_csv(plants, output)
    else:
        path = export_json(plants, output)
    print(f"Exported {len(plants)} plant(s) to {path}")


def cmd_next_id(_: argparse.Namespace) -> None:
    seq = _store().load_sequence()
    number = int(seq["next_number"])
    print(f"Next Plant ID: PLT-{number:04d}")


def cmd_list(args: argparse.Namespace) -> None:
    plants = _store().list_plants()
    if not plants:
        print("No plants in inventory.")
        return
    if args.format == "json":
        print(json.dumps([p.to_dict() for p in plants], indent=2))
        return
    print(f"\n{'ID':<10} {'Building':<15} {'Floor':<8} {'Area':<15} {'Species':<20} {'Status':<12} {'Photos'}")
    print("-" * 95)
    for p in plants:
        print(
            f"{p.plant_id:<10} {p.building:<15} {p.floor:<8} {p.area:<15} "
            f"{p.plant_species:<20} {p.status.value:<12} {len(p.photos)}"
        )
    print(f"\nTotal: {len(plants)} plant(s)")


def cmd_show(args: argparse.Namespace) -> None:
    plant = _store().get_plant(args.plant_id)
    if plant is None:
        print(f"Plant not found: {args.plant_id}")
        sys.exit(1)
    print(json.dumps(plant.to_dict(), indent=2))


def cmd_extract(args: argparse.Namespace) -> None:
    from pathlib import Path

    directory = Path(args.directory)
    photos = scan_photo_directory(directory)
    if not photos:
        print(f"No photos found in {directory}")
        return
    print(f"Found {len(photos)} photo(s) in {directory}\n")
    for meta in photos:
        entry = {
            "filename": meta.filename,
            "timestamp": meta.timestamp,
            "caption": meta.caption,
            "suggested_location": meta.suggested_location,
            "gps_lat": meta.gps_lat,
            "gps_lon": meta.gps_lon,
        }
        print(json.dumps(entry, indent=2))
        print()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="plant-inventory",
        description="Chevron Plant Inventory — data utilities for agent aggregation",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate", help="Validate inventory JSON").set_defaults(func=cmd_validate)
    sub.add_parser("dashboard", help="Show inventory statistics").set_defaults(func=cmd_dashboard)
    sub.add_parser("next-id", help="Show next available Plant ID").set_defaults(func=cmd_next_id)

    p_list = sub.add_parser("list", help="List all plants")
    p_list.add_argument("--format", choices=["table", "json"], default="table")
    p_list.set_defaults(func=cmd_list)

    p_show = sub.add_parser("show", help="Show one plant as JSON")
    p_show.add_argument("plant_id")
    p_show.set_defaults(func=cmd_show)

    p_export = sub.add_parser("export", help="Export to CSV or JSON")
    p_export.add_argument("format", choices=["csv", "json"])
    p_export.add_argument("-o", "--output", required=True)
    p_export.set_defaults(func=cmd_export)

    p_extract = sub.add_parser("extract-photos", help="Extract metadata from photos")
    p_extract.add_argument("directory", nargs="?", default="photos")
    p_extract.set_defaults(func=cmd_extract)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
