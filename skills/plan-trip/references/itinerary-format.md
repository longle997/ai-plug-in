# Itinerary preview format

Contracts: [tool-contracts.md v0.1.0](https://github.com/longle997/trip-plan-refactor/blob/main/docs/go-mates/tool-contracts.md) §5.2.

Present a preview the customer can scan on mobile:

```
{title}
{startDate} → {endDate}  (or “undated”)  ·  {traveler summary}  ·  {itineraryMode}

Day {n} — {date or “undated”}
  • {time or dayPart}  {activity title}
    {location name}  ·  catalog id {locationId}
    notes: {notes or “—”}
    price/hours: {from tools or “unknown”}
```

## Rules

- `itineraryMode` is `grouped` (default) or `chronological`.
- `time` is `HH:MM` 00:00–23:59 or empty. `dayPart` is `morning` | `afternoon` | `evening` or omitted.
- Put catalog `id` next to the place name so a later save can send `locationId`.
- If `estimate_route` returned `km`, show it as an estimate with any `limitations` text. Do not treat it as live traffic.
- After revisions, summarize **what changed** in one sentence, then show the updated days.

## Language

Match the customer. Keep place names as returned by the catalog (do not translate proper names unless the catalog already has both).
