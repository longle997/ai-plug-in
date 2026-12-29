# Access policy

Contracts: [tool-contracts.md v0.1.0](https://github.com/longle997/trip-plan-refactor/blob/main/docs/go-mates/tool-contracts.md) §7.4–7.6 and §8.

## Who can see what

| Access | Plugin tools |
|---|---|
| Owner | `get_my_trips`, `get_trip_details` |
| Editor | same |
| Viewer via share link | **Not** a plugin path. `#key=` is website-only |

An OAuth grant does **not** authorize other customers’ trips. `NOT_FOUND_OR_FORBIDDEN` is the only not-found signal; do not say “that id exists but you cannot see it”.

## Canonical URLs

- Trip: `{appOrigin}/trips/{uuid}` with no query string.
- Draft review: `{appOrigin}/ai/drafts/{draftId}/review` (save-trip, not this skill).

Trust URLs from the tool payload. `appOrigin` is backend config (`TRIPPLAN_FRONTEND_ORIGIN`), currently expected to be `https://local-trip-planner.vercel.app`.

## Profile

`get_profile` returns `displayName` only. No email, no user id, no tokens. Use it to sanity-check the linked account, not as an authorization check — the backend still enforces access.

## Writes

This skill is read-only. Changing a saved trip, deleting it, or adding members is out of MVP plugin scope. Direct the customer to the Go-Mates website or to save-trip for a **new** approved draft.
