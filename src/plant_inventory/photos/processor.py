"""Extract metadata from plant photos and store copies."""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import exifread
from PIL import Image

try:
    import pillow_heif

    pillow_heif.register_heif_opener()
except ImportError:
    pass

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tiff", ".tif"}


@dataclass
class PhotoMetadata:
    source_path: Path
    filename: str
    stored_path: str = ""
    timestamp: str | None = None
    caption: str = ""
    gps_lat: float | None = None
    gps_lon: float | None = None
    suggested_location: str = ""
    raw_tags: dict[str, str] = field(default_factory=dict)


def _ratio_to_float(value: exifread.IfdTag | None) -> float | None:
    if value is None:
        return None
    try:
        return float(value.values[0]) / float(value.values[1])
    except (AttributeError, IndexError, TypeError, ZeroDivisionError):
        try:
            return float(value)
        except (TypeError, ValueError):
            return None


def _dms_to_decimal(dms: exifread.IfdTag, ref: exifread.IfdTag | None) -> float | None:
    try:
        degrees = _ratio_to_float(dms.values[0])
        minutes = _ratio_to_float(dms.values[1])
        seconds = _ratio_to_float(dms.values[2])
        if degrees is None or minutes is None or seconds is None:
            return None
        decimal = degrees + minutes / 60 + seconds / 3600
        if ref and str(ref).upper() in {"S", "W"}:
            decimal = -decimal
        return round(decimal, 6)
    except (AttributeError, IndexError, TypeError):
        return None


def _parse_caption_from_tags(tags: dict) -> str:
    """Extract iPhone photo description / caption from EXIF tags."""
    candidates = [
        "Image ImageDescription",
        "EXIF UserComment",
        "Image XPComment",
        "Image XPSubject",
        "Image XPKeywords",
    ]
    for key in candidates:
        if key in tags:
            text = str(tags[key]).strip()
            if text:
                return text
    return ""


def _parse_location_hint(caption: str) -> str:
    """Try to pull a location hint from a caption like 'Floor 3, Lobby'."""
    if not caption:
        return ""
    # Common patterns: "Building A / Floor 2 / East Wing"
    parts = re.split(r"[/|,;]", caption)
    if len(parts) >= 2:
        return parts[-1].strip()
    return caption.strip()


def extract_metadata(source: Path) -> PhotoMetadata:
    """Extract timestamp, caption, and GPS from a photo file."""
    source = source.resolve()
    meta = PhotoMetadata(source_path=source, filename=source.name)

    with open(source, "rb") as f:
        tags = exifread.process_file(f, details=False)
        meta.raw_tags = {k: str(v) for k, v in tags.items()}

        date_tag = tags.get("EXIF DateTimeOriginal") or tags.get("Image DateTime")
        if date_tag:
            try:
                dt = datetime.strptime(str(date_tag), "%Y:%m:%d %H:%M:%S")
                meta.timestamp = dt.replace(tzinfo=timezone.utc).isoformat()
            except ValueError:
                meta.timestamp = str(date_tag)

        meta.caption = _parse_caption_from_tags(tags)
        meta.suggested_location = _parse_location_hint(meta.caption)

        if "GPS GPSLatitude" in tags and "GPS GPSLongitude" in tags:
            meta.gps_lat = _dms_to_decimal(
                tags["GPS GPSLatitude"], tags.get("GPS GPSLatitudeRef")
            )
            meta.gps_lon = _dms_to_decimal(
                tags["GPS GPSLongitude"], tags.get("GPS GPSLongitudeRef")
            )

    # Fallback: read basic info via Pillow if no timestamp
    if not meta.timestamp:
        try:
            with Image.open(source) as img:
                exif = img.getexif()
                if exif:
                    desc = exif.get(270)  # ImageDescription
                    if desc and not meta.caption:
                        meta.caption = str(desc)
                        meta.suggested_location = _parse_location_hint(meta.caption)
        except OSError:
            pass

    return meta


def store_photo(source: Path, plant_id: str, upload_dir: Path) -> PhotoMetadata:
    """Copy photo to managed storage and return metadata with stored path."""
    meta = extract_metadata(source)
    dest_dir = upload_dir / plant_id
    dest_dir.mkdir(parents=True, exist_ok=True)

    dest = dest_dir / source.name
    counter = 1
    while dest.exists():
        dest = dest_dir / f"{source.stem}_{counter}{source.suffix}"
        counter += 1

    shutil.copy2(source, dest)
    meta.stored_path = str(dest)
    return meta


def scan_photo_directory(directory: Path) -> list[PhotoMetadata]:
    """Find all supported photos in a directory."""
    directory = directory.resolve()
    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    results: list[PhotoMetadata] = []
    for path in sorted(directory.iterdir()):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            results.append(extract_metadata(path))
    return results
