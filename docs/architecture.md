# Plugin package architecture

This repository is the **installable ChatGPT plugin package** for Go-Mates: manifests, skills, evals, assets, and ZIP scripts.

It does **not** host the MCP server, OAuth provider, or website.

```text
Customer
  → ChatGPT (LLM, skills, OAuth client, MCP client)
      → skills in this ZIP
      → mcp.json Streamable HTTP
          → trip-plan-refactor FastAPI /mcp
              → TripPlan domain services
              → private PostgreSQL
      → browser
          → Go-Mates website (consent + draft review)
```

## Repositories

| Piece | Repo |
|---|---|
| Plugin ZIP | [longle997/ai-plug-in](https://github.com/longle997/ai-plug-in) (this repo) |
| Website + FastAPI + `/mcp` | [longle997/trip-plan-refactor](https://github.com/longle997/trip-plan-refactor) |
| Contracts v0.1.0 | [docs/go-mates/tool-contracts.md](https://github.com/longle997/trip-plan-refactor/blob/main/docs/go-mates/tool-contracts.md) ([PR #27](https://github.com/longle997/trip-plan-refactor/pull/27)) |

Phase 0: MCP is co-located with FastAPI (ADR-01 alternative), not a third `trip-plan-mcp` repo.

## Skills → tools

| Skill | Tools | Auth |
|---|---|---|
| search-locations | `search_locations`, `get_location_details` | Public |
| plan-trip | those + `estimate_route` | Public |
| save-trip | `prepare_trip_draft`, `get_draft_status`, `create_trip`, `get_operation_status` | OAuth + website approval |
| manage-trip | `get_profile`, `get_my_trips`, `get_trip_details` | OAuth |
| customer-support | none required | — |

## Placeholders (not secrets)

Until GM-04 / GM-05 land in trip-plan-refactor:

- MCP URL: `https://local-trip-planner.vercel.app/mcp`
- OAuth authorize/token: `https://PROJECT_REF.supabase.co/auth/v1/oauth/...`
- `clientId`: `REGISTERED_CLIENT_ID`
- Listing `/privacy` and `/terms` pages are not published yet

Never put a client secret, API key, or bearer token in this repo or the ZIP. Dashboard-only secrets stay in ChatGPT connection settings.

## Mixed auth

Public tools work anonymously. Protected tools must raise the host mixed-mode challenge (`mcp/www_authenticate`), not a “please log in” sentence. Exact OAuth registration mode (`provided` vs `dcr` / `cimd`) is decided by the refactor OAuth spike.
