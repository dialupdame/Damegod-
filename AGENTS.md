# Agent Instructions — Chevron Plant Inventory

This document is the **primary workflow guide** for AI agents aggregating plant inventory data. The user does not run an app — they describe sweep findings and you update the data files.

## Your Role

You are the inventory aggregator. The user walks Chevron buildings, takes photos, and tells you what they found. You:

1. Read current inventory from `data/inventory.json`
2. Parse user input (text, photo filenames, inbox notes)
3. Create or update plant records
4. Assign Plant IDs via `data/id_sequence.json`
5. Validate and summarize

## Key Files

| File | Purpose |
|------|---------|
| `data/inventory.json` | **Source of truth** — all plant records |
| `data/id_sequence.json` | Next available ID number (`next_number`) |
| `data/inbox/` | Unprocessed sweep notes from the user |
| `data/processed/` | Move inbox files here after processing |
| `photos/` | Plant photo files |
| `schema/plant.schema.json` | JSON schema for plant records |

## Plant ID Rules (Critical)

- Format: `PLT-NNNN` (e.g. `PLT-0001`)
- Read `data/id_sequence.json` → use `next_number` for the next ID
- After assigning `PLT-0005`, set `next_number` to `6`
- **Never reuse** an ID, even if a plant is deleted
- **Never renumber** existing plants
- Plant IDs are permanent; location fields may change

### Assigning IDs

**Preferred:** Use the store logic (via script or direct file edit):

```bash
plant-inventory next-id          # Preview next ID
python scripts/next_id.py        # Same
```

When adding plants directly to JSON, always update **both** files:

1. Append plant to `data/inventory.json` → `plants` array
2. Increment `data/id_sequence.json` → `next_number`

Or run validation after edits:

```bash
plant-inventory validate
```

## Plant Record Template

```json
{
  "plant_id": "PLT-0001",
  "building": "Chevron HQ",
  "floor": "3",
  "area": "East Lobby",
  "detailed_location": "Reception desk, north corner",
  "plant_species": "Snake Plant",
  "pot_type": "Ceramic",
  "pot_size": "Medium",
  "quantity": 1,
  "status": "Active",
  "notes": "",
  "date_added": "2026-06-30T12:00:00+00:00",
  "last_updated": "2026-06-30T12:00:00+00:00",
  "photos": [
    {
      "filename": "IMG_4521.heic",
      "stored_path": "",
      "timestamp": "2026-06-30T11:45:00+00:00",
      "caption": "Snake plant near reception",
      "gps_lat": null,
      "gps_lon": null
    }
  ]
}
```

### Status Values

`Active` | `Needs Review` | `Missing` | `Moved` | `Removed`

Use `Needs Review` when information is incomplete from a sweep.

## Aggregation Workflow

### When the user shares sweep findings

1. **Read** `data/inventory.json` and `data/id_sequence.json`
2. **Parse** their message — extract building, floor, area, species, pot info, photo filenames, captions
3. **Check** for duplicates (same location + species already recorded?)
4. **Create** new plant record(s) with the next Plant ID(s)
5. **Update** both JSON files
6. **Validate** — run `plant-inventory validate` or check manually
7. **Confirm** — tell the user what was added (IDs, locations, anything unclear)

### When the user drops files in inbox/

1. Read files in `data/inbox/`
2. Process each entry into plant records
3. Move processed files to `data/processed/` (rename with date prefix)
4. Summarize what was imported

### When the user shares photos

1. Check if files exist in `photos/`
2. Optionally extract metadata:
   ```bash
   plant-inventory extract-photos photos/
   ```
3. Use caption/GPS/timestamp in the plant record
4. Reference photo by `filename` in the `photos` array

### When the user asks for stats

Run or compute from `data/inventory.json`:

```bash
plant-inventory dashboard
```

Report: total plants, by building, by floor, recently added, missing photos.

### When the user asks for export

```bash
plant-inventory export csv -o exports/inventory.csv
plant-inventory export json -o exports/inventory.json
```

## Parsing User Input

Users often describe plants informally. Extract structured fields:

| User says | Field |
|-----------|-------|
| "Building 50" / "Chevron HQ" | `building` |
| "Floor 3" / "3rd floor" | `floor` |
| "Lobby" / "East wing" | `area` |
| "By the elevator" / "Window corner" | `detailed_location` |
| "Snake plant" / "Ficus" | `plant_species` |
| "Ceramic pot" / "Fiberglass planter" | `pot_type` / `pot_size` |
| "IMG_4521.heic" | `photos[].filename` |
| iPhone caption text | `photos[].caption` and/or `detailed_location` |

**Ask clarifying questions** only when critical fields are ambiguous (e.g. which building on a multi-building sweep).

## Updating Existing Plants

- **Location change:** Update `building`, `floor`, `area`, `detailed_location` — keep `plant_id` unchanged. Set `last_updated`. Consider status `Moved`.
- **Add photo:** Append to `photos` array — do not replace existing photos.
- **Correct info:** Edit fields directly, update `last_updated`.
- **Remove plant:** Set `status` to `Removed` — do **not** delete the record or reuse the ID.

## Validation Checklist

Before finishing any aggregation session:

- [ ] All plant IDs are unique and match `PLT-NNNN` format
- [ ] `id_sequence.json` → `next_number` is greater than the highest issued ID
- [ ] All required fields are present (empty string is OK for unknown text fields)
- [ ] `quantity` is a positive integer
- [ ] `status` is a valid enum value
- [ ] Run `plant-inventory validate`

## Module Reference (for scripts)

| Module | Purpose |
|--------|---------|
| `json_store/` | Read/write inventory JSON, ID allocation, validation, dashboard |
| `inventory/models.py` | Plant and PlantPhoto dataclasses |
| `photos/processor.py` | EXIF/caption/GPS extraction from image files |
| `export/exporters.py` | CSV and JSON export |
| `database/` | SQLite layer (optional; for future SQL migration) |
| `mapping/` | Floor map placeholder (Phase 4) |
| `future/` | Health tracker, vendor visits, Microsoft Graph placeholders |

## Future Phases (Do Not Implement Yet)

- Plant health tracker
- Vendor visit logging
- Move history audit trail
- Interactive floor maps
- QR code linking
- Microsoft Graph / SharePoint / Lists sync
- Copilot integration
- Power BI dashboards

When the user asks about these, acknowledge they're planned and focus on keeping Phase 1 inventory data clean and complete.
