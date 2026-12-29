---
name: manage-trip
description: List and open the linked customer’s Go-Mates trips. Use when they ask to see saved trips, reopen an itinerary, or get a trip link. Authenticated read only. Does not edit, delete, or share-write.
---

# Manage trip

Use this skill to **list or view** trips the linked account may access as owner or editor.

Respond in the customer’s language (Vietnamese or English).

## Trigger

- Direct: “Show my trips”, “Mở chuyến đi Đà Lạt”.
- Indirect: “What’s saved in my Go-Mates account?”
- Do **not** use this skill to draft a new plan (plan-trip) or to save (save-trip).

## Inputs

Protected tools: `get_profile`, `get_my_trips`, `get_trip_details`.

| Tool | Args |
|---|---|
| `get_profile` | none |
| `get_my_trips` | optional `limit` (1–50, default 20), `cursor` |
| `get_trip_details` | `tripId` (UUID from a previous tool result) |

No `userId`. No share-link keys. No tokens in arguments.

## Workflow

1. If tools challenge for OAuth, let the host link the account. Confirm the `displayName` from `get_profile` if the customer might be on the wrong account.
2. Call `get_my_trips`. Summarize title, dates, access (`owner` or `editor`), and id.
3. To open one, call `get_trip_details` with that `tripId`.
4. Show the **tool-returned** `tripUrl`. Do not append `#key=`.
5. Stop. Editing an existing committed trip is **not** in this plugin MVP (that is a later approved-edit flow). Offer plan-trip + save-trip for a **new** draft, or send them to the website.

Consult [references/access-policy.md](references/access-policy.md).

## Output

Minimal itinerary only: title, dates, mode, days, activities. Omit members, finance, polls, columns, photos, `sectionData`.

## Failure

| Result | Response |
|---|---|
| Empty `trips` | “No trips for this linked account.” |
| `NOT_FOUND_OR_FORBIDDEN` | “That trip is not available on this account.” Same wording whether missing or another user’s. |
| Wrong linked user | Ask them to reconnect in ChatGPT; do not mix accounts. |

## Hard stops

- No delete, no unapproved overwrite, no viewer share-key writes.
- Do not list another customer’s trips.
- Do not call `create_trip` here.
