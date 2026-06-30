# Damegod-# Chevron Plant Inventory System

We are starting this project from scratch.

The goal is to build a mobile-first plant inventory system that I can use while walking Chevron buildings.

I am a Workplace Experience Coordinator (WEC) and perform regular building sweeps.

The inventory will eventually support:

- Complete plant inventory
- Plant health audits
- Vendor coordination
- Plant moves
- Floor maps
- Reporting
- Microsoft integration

However, DO NOT build everything immediately.

Build this project in phases.

---

## Phase 1 (Current Priority)

Create a simple but scalable plant inventory.

The application must work well on my iPhone through Cursor.

The workflow should be:

1. I walk the building.
2. I take photos of plants.
3. I add a caption/location using the iPhone photo description.
4. I upload or select those photos.
5. The app extracts the metadata.
6. The app lets me verify/edit the information.
7. The app assigns a Plant ID.
8. The inventory is automatically updated.

---

## Required Fields

Plant ID

Building

Floor

Area

Detailed Location

Plant Species

Pot Type

Pot Size

Quantity

Status

Photo

Notes

Date Added

Last Updated

---

## Plant ID Rules

Generate IDs like:

PLT-0001

PLT-0002

PLT-0003

Never reuse IDs.

Never renumber IDs.

Plants move.

Locations change.

Plant IDs never change.

---

## Mobile UX

Optimize entirely for iPhone.

Large buttons.

Minimal typing.

Support camera uploads.

Support multiple photos.

Easy editing while walking.

Offline friendly if possible.

---

## Data Storage

For now use JSON or SQLite.

Design the data layer so it can later migrate to:

- Microsoft Lists
- SharePoint
- SQL
- CSV Export

---

## Photos

Every plant should support multiple photos.

Store:

Photo filename

Timestamp

Caption

GPS if available

---

## Dashboard

Simple statistics:

Total Plants

Plants by Building

Plants by Floor

Recently Added

Plants Missing Photos

---

## Export

Support:

CSV

JSON

Future Excel export

---

## Architecture

Use clean architecture.

Separate:

UI

Database

Photo Processing

Inventory Logic

Export Logic

Future Mapping

---

## Folder Structure

Create a professional project structure.

Include:

README.md

AGENTS.md

CONTRIBUTING.md

---

## Future Roadmap

Leave placeholders for:

Plant Health Tracker

Vendor Visits

Move History

Interactive Floor Maps

QR Codes

Microsoft Graph Integration

Copilot Integration

Power BI Dashboard

---

## Important

Do not overcomplicate Version 1.

The first version should simply allow me to inventory plants quickly while walking the building.

Once the inventory is complete we will build the health tracking system.

Begin by creating the project structure, documentation, and the first working inventory application.
