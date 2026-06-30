"""Photo processing — EXIF extraction and file storage."""

from plant_inventory.photos.processor import PhotoMetadata, extract_metadata, store_photo

__all__ = ["PhotoMetadata", "extract_metadata", "store_photo"]
