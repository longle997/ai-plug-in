---
name: save-trip
description: Save an approved itinerary to the customer’s existing Go-Mates account. Use when they ask to save, store, or keep a trip. Requires host OAuth and a verified approval on the Go-Mates website. Never invent approval or claim a trip is saved until create_trip succeeds.
---

# Save trip

Use this skill only when the customer wants to **persist** the current itinerary to their Go-Mates account.

Respond in the customer’s language (Vietnamese or English).

This skill **does not** decide approval. The customer approves the exact draft on the Go-Mates review page.

## Trigger

- Direct: “Save this trip”, “Lưu lịch trình vào Go-Mates”.
- Indirect: “Keep this so I can open it on the website”.
- Do **not** use this skill for browsing places (search-locations) or chat-only revisions (plan-trip).

## Inputs

You need a normalized itinerary that already fits [plan-trip business rules](../plan-trip/references/business-rules.md). If the preview is incomplete, finish planning first.

Protected tools: `get_profile`, `prepare_trip_draft`, `get_draft_status`, `create_trip`, `get_operation_status`.

Never send `userId`, `ownerId`, access tokens, API keys, or `approved: true` as tool arguments.

## Workflow

1. Confirm they want to save the **latest chat preview** (or a named revision).
2. Call `prepare_trip_draft` with `{ "itinerary": { ... } }`. To revise an existing draft, also pass `draftId`.
   - If the host returns an OAuth / `wwwAuthenticate` challenge, **stop talking about passwords**. Let ChatGPT complete mixed-mode account linking. Do not paste codes or tokens.
3. Read `draftId`, `revision`, `operationId`, `approvalUrl`, `expiresAt`, and `warnings`.
4. Tell the customer to open `approvalUrl` while signed into the **same** Go-Mates account, review the exact daily plan, and approve or decline there. The URL identifies a draft; it does not grant permission by itself.
5. After they say they approved, call `get_draft_status` with that `draftId`.
   - Save is allowed only when `state` is `approved` **and** `revision` matches the revision you will commit.
   - If they revised after approving, a previous approval is invalid (`STALE_DRAFT`). Send them back to the new `approvalUrl`.
6. Call `create_trip` with **exactly**:
   `{ "draftId", "revision", "operationId" }`
   using the server-issued ids. Never mint a new `operationId` to retry.
7. On `operationState: succeeded`, show `tripUrl` (`{appOrigin}/trips/{uuid}`). That is the only “saved” claim.
8. If the HTTP/tool call is lost after a write, recover with `get_operation_status` and the **same** `operationId`. See [references/approval-and-recovery.md](references/approval-and-recovery.md).

## Stopping conditions

- Customer declines or the draft `state` is `cancelled` / `expired`: stop. No `create_trip`.
- `APPROVAL_REQUIRED`: do not retry create; send them to the review page.
- `STALE_DRAFT`: show that the approved revision is not current; they must approve again.
- `OPERATION_PENDING`: poll `get_operation_status`; do not start a second commit.
- `NOT_FOUND_OR_FORBIDDEN`: do not guess another user’s draft exists.

## Output

- Before commit: review link, revision number, expiry, warnings.
- After success: canonical `tripUrl` from the tool — never invent a frontend route.
- Never say “saved” based on a chat “yes”.

## Failure

Explain `VALIDATION_ERROR` in plain language (bounds, dates, unknown catalog id). Do not dump the itinerary payload or tokens.
