# Chevron Plant Inventory System

A **data-first** plant inventory for Chevron building sweeps. There is no app — you work with an AI agent (Cursor) to aggregate sweep data into structured JSON files.

## How It Works

1. Walk the building and take photos (add captions/locations in iPhone Photos if helpful).
2. Drop photos in `photos/` and raw notes in `data/inbox/`.
3. Tell the agent what you found — paste descriptions, reference photo filenames, or share sweep notes.
4. The agent updates `data/inventory.json`, assigns Plant IDs, and validates the data.
5. Export to CSV or JSON when you need reports.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Check inventory stats
plant-inventory dashboard

# Validate data integrity
plant-inventory validate

# Export
plant-inventory export csv -o exports/inventory.csv
plant-inventory export json -o exports/inventory.json
```

## Project Structure

```
├── AGENTS.md              # Instructions for AI agents (primary workflow)
├── CONTRIBUTING.md
├── data/
│   ├── inventory.json     # Main inventory (source of truth)
│   ├── id_sequence.json   # Next Plant ID counter
│   ├── inbox/             # Drop unprocessed sweep notes here
│   └── processed/         # Processed inbox files
├── photos/                # Plant photos
├── exports/               # Generated CSV/JSON exports
├── schema/
│   └── plant.schema.json
├── scripts/               # Standalone utility scripts
└── src/plant_inventory/   # Core logic modules
    ├── json_store/        # JSON read/write (primary)
    ├── inventory/         # Domain models
    ├── photos/            # EXIF metadata extraction
    ├── export/            # CSV/JSON export
    ├── database/          # SQLite (optional, for future migration)
    ├── mapping/           # Floor maps (Phase 4 placeholder)
    └── future/            # Roadmap placeholders
```

## Required Fields (per plant)

| Field | Description |
|-------|-------------|
| Plant ID | Permanent ID: `PLT-0001`, never reused |
| Building | Building name |
| Floor | Floor number or name |
| Area | Zone within floor |
| Detailed Location | Specific spot |
| Plant Species | e.g. Snake Plant, Fiddle Leaf Fig |
| Pot Type | e.g. Ceramic, Fiberglass |
| Pot Size | e.g. Small, Medium, Large |
| Quantity | Number of plants in this record |
| Status | Active, Needs Review, Missing, Moved, Removed |
| Photo(s) | Filename, timestamp, caption, GPS |
| Notes | Free text |
| Date Added | ISO timestamp |
| Last Updated | ISO timestamp |

## Plant ID Rules

- Format: `PLT-0001`, `PLT-0002`, …
- **Never reuse** IDs, even if a plant is removed.
- **Never renumber** existing IDs.
- Plants move; locations change; **Plant IDs never change**.

## Phase Roadmap

| Phase | Feature | Status |
|-------|---------|--------|
| 1 | Plant inventory (JSON + agent aggregation) | **Current** |
| 2 | Plant health tracker | Planned |
| 3 | Vendor visits, move history | Planned |
| 4 | Interactive floor maps, QR codes | Planned |
| 5 | Microsoft Graph, SharePoint, Power BI | Planned |

## Export

```bash
plant-inventory export csv -o exports/inventory.csv
plant-inventory export json -o exports/inventory.json
```

Excel export is planned for a future phase.

## License

MIT
