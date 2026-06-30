# Inbox — Unprocessed Sweep Data

Drop raw sweep notes here. The AI agent reads these files and aggregates them into `data/inventory.json`.

## Formats

Plain text (`.txt`), markdown (`.md`), or JSON (`.json`).

## Example: sweep note

```
Building: Chevron HQ
Floor: 3
Area: East Lobby

Photo: IMG_4521.heic — "Snake plant, ceramic pot, near reception desk"
Photo: IMG_4522.heic — "Fiddle leaf fig, large planter, window corner"

Notes: Both look healthy. Vendor tagged last month.
```

## Example: JSON batch

```json
{
  "sweep_date": "2026-06-30",
  "building": "Chevron HQ",
  "floor": "3",
  "entries": [
    {
      "photos": ["IMG_4521.heic"],
      "caption": "Snake plant, ceramic pot, near reception desk",
      "plant_species": "Snake Plant",
      "pot_type": "Ceramic",
      "pot_size": "Medium"
    }
  ]
}
```

After processing, the agent moves or marks files as processed (e.g. rename to `processed/2026-06-30-sweep.txt`).
