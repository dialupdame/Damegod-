# Contributing

## Who Contributes

This project is primarily maintained by a Workplace Experience Coordinator (WEC) working with an AI agent in Cursor. Code changes are optional — most day-to-day work is updating `data/inventory.json` through agent conversations.

## Data-First Workflow

1. Add sweep notes to `data/inbox/` or describe findings in chat.
2. The agent aggregates data into `data/inventory.json`.
3. Run validation before committing data changes:
   ```bash
   plant-inventory validate
   ```

## Committing Data Changes

When committing inventory updates:

- Include meaningful commit messages: `Add 12 plants from Building 50 Floor 3 sweep`
- Always commit `data/inventory.json` and `data/id_sequence.json` together
- Do not commit large photo binaries unless explicitly needed — reference filenames instead

## Code Changes

### Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Tests

```bash
pytest
```

### Style

- Match existing module structure and naming
- Keep changes minimal and focused
- JSON is the primary data store; SQLite is secondary/future

## Plant ID Policy

- Never reuse or renumber Plant IDs
- Increment `data/id_sequence.json` when adding plants
- Mark removed plants as `status: "Removed"` instead of deleting records

## Questions

For sweep-specific questions (building names, vendor info, species IDs), ask the WEC — don't guess critical location data.
