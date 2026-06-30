#!/usr/bin/env python3
"""Extract metadata from photos in the photos/ directory."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from plant_inventory.photos.processor import scan_photo_directory


def main() -> None:
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("photos")
    photos = scan_photo_directory(directory)
    if not photos:
        print(f"No photos found in {directory}")
        return

    print(f"Found {len(photos)} photo(s) in {directory}\n")
    for meta in photos:
        print(f"File:      {meta.filename}")
        print(f"Timestamp: {meta.timestamp or '(none)'}")
        print(f"Caption:   {meta.caption or '(none)'}")
        print(f"Location:  {meta.suggested_location or '(none)'}")
        if meta.gps_lat and meta.gps_lon:
            print(f"GPS:       {meta.gps_lat}, {meta.gps_lon}")
        print()


if __name__ == "__main__":
    main()
