# Approval and recovery

Contracts: [tool-contracts.md v0.1.0](https://github.com/longle997/trip-plan-refactor/blob/main/docs/go-mates/tool-contracts.md) §5.3, §6, §7.7–7.10, §8.

Canonical review URL pattern (backend-issued, not guessed):

`{appOrigin}/ai/drafts/{draftId}/review`

App origin today: `https://local-trip-planner.vercel.app` — only trust the `approvalUrl` / `tripUrl` **returned by tools**.

## Draft states

`draft` | `awaiting_approval` | `approved` | `cancelled` | `expired` | `consumed`

Revising a draft bumps `revision` and **invalidates** prior approvals.

## Operation states

`pending` | `succeeded` | `retryable` | `failed`

`operationId` is created at `prepare_trip_draft` **before** the first commit. Retry with the same id. A different payload with the same id is `VALIDATION_ERROR`.

## Error codes (application envelope)

| Code | What you do |
|---|---|
| `APPROVAL_REQUIRED` | Do not create. Open the current `approvalUrl`. |
| `STALE_DRAFT` | Current revision changed. Show the new preview/review link. Old approval cannot be reused. |
| `OPERATION_PENDING` | Poll `get_operation_status`. Do not prepare a second draft to “try again”. |
| `NOT_FOUND_OR_FORBIDDEN` | Same message for missing and cross-user. Do not leak existence. |
| `VALIDATION_ERROR` | Fix the itinerary; do not bypass bounds. |
| `PROVIDER_UNAVAILABLE` | Transient dependency; retry later. Not a save. |

MCP OAuth / `wwwAuthenticate` challenges are **outside** this table. Do not map them to `code`.

## Lost response after commit

1. Keep `operationId`.
2. Call `get_operation_status`.
3. If `succeeded`, show the same `tripId` / `tripUrl`. There is still only one trip.
4. If `retryable`, call `create_trip` again with the **same** three ids.
5. If `pending`, wait and poll. Do not create a new operation.

## What the model must never do

- Supply `approved: true` (the field is not accepted).
- Approve in chat “on behalf of” the customer.
- Use a share-link `#key=` fragment as a write path.
- Forward or request bearer tokens as tool arguments.
