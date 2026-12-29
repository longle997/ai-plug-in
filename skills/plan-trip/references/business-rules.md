# Itinerary business rules (MCP MVP)

Authoritative field limits: [tool-contracts.md v0.1.0](https://github.com/longle997/trip-plan-refactor/blob/main/docs/go-mates/tool-contracts.md) §5.2.

When a later `prepare_trip_draft` is used, the payload must already fit these bounds.

| Field | Rule |
|---|---|
| `title` | 1–120 characters, no NUL |
| `startDate` / `endDate` | `YYYY-MM-DD` or omitted. End requires start. Inclusive span **1–14 days** on MCP |
| `itineraryMode` | `grouped` (default) or `chronological` |
| `days` | 1–14 items |
| `days[].date` | `YYYY-MM-DD` or `null`. Undated days allowed. If **any** day has a date, **every** day must have a unique date inside the trip span |
| `days[].activities` | 0–12 each; **total ≤80** |
| activity `title` | 1–160 |
| `time` | `""` or `HH:MM` |
| `location` | ≤200, may be empty |
| `notes` | ≤2000 |
| `lat` / `lng` | optional pair, both present or both omitted, WGS84 |
| `mapUrl` | ≤500; prefer the tool-returned Maps search URL |
| `dayPart` | `morning` \| `afternoon` \| `evening` or omitted |
| `locationId` | optional catalog id; backend resolves at commit |

Omit: `customValues`, members, finance, polls, photos, columns, `sectionData`.

## Planning hygiene

- Prefer catalog places for the destination the customer named.
- Do not pack more than a realistic day (if unsure, 3–5 activities).
- Do not invent opening hours, ticket prices, or travel times.
- Currency for any stated estimate is VND when the catalog has `estimatedPriceVnd`; otherwise say unknown.

## Website vs MCP

The Go-Mates website allows a longer date span (up to 366 days). **This plugin’s save path is MCP**, so keep drafts within the 14-day MCP cap. If the customer needs a longer trip, say the plugin MVP cannot save it yet and point them to the website.
