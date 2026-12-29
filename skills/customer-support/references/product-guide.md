# Go-Mates product guide (plugin MVP)

Product website: [https://local-trip-planner.vercel.app](https://local-trip-planner.vercel.app)  
Plugin package: [https://github.com/longle997/ai-plug-in](https://github.com/longle997/ai-plug-in)  
MCP + API: [https://github.com/longle997/trip-plan-refactor](https://github.com/longle997/trip-plan-refactor)  
Contracts v0.1.0: [tool-contracts.md](https://github.com/longle997/trip-plan-refactor/blob/main/docs/go-mates/tool-contracts.md) ([PR #27](https://github.com/longle997/trip-plan-refactor/pull/27) until merged)

Support issues for **this plugin package**: [ai-plug-in issues](https://github.com/longle997/ai-plug-in/issues).

## What the plugin can do

1. Search the public location catalog (start: Da Lat) without signing in.
2. Draft and revise an unsaved itinerary in chat (Vietnamese or English).
3. Link an existing Go-Mates account (ChatGPT OAuth / mixed MCP auth).
4. Prepare a draft, send the customer to a website review page, and commit **only** the approved revision.
5. List and open trips the linked account owns or can edit.
6. Recover a save if the response was lost, using the same server `operationId`.

## What it cannot do (MVP)

- Book flights, hotels, or tickets; take payments.
- Treat chat confirmation as trip approval.
- Edit or delete an already saved trip without a future approved-edit flow.
- Use Google Maps Platform Places / Autocomplete.
- Call autocomplete results “popular”.
- Expose SQL, other customers’ trips, emails, or user ids.
- Guarantee public plugin-directory listing (private/staging first).

## Accounts

Go-Mates uses the same Supabase Auth accounts as the website. Email/password today; OAuth for ChatGPT is a separate spike. Account recovery: `{appOrigin}/auth/verify` and `{appOrigin}/auth/recovery`.

Privacy policy and terms URLs in the manifest (`/privacy`, `/terms`) are **placeholders** until those pages are published. Do not invent legal text.

## Approval in one sentence

The assistant prepares a draft; **you** approve it on Go-Mates; only then can the assistant save that exact revision.

## Language

Answer in the language the customer uses. Keep official place names from the catalog.
