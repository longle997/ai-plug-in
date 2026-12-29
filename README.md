# Go-Mates ChatGPT plugin

Portable Agent Plugins package for **Go-Mates**: discover places, draft an itinerary, and save it to an existing Go-Mates account after website approval.

This repository is **manifests, skills, evals, assets, and ZIP scripts only**. It does **not** host the MCP server.

| System | Where it lives |
|---|---|
| Plugin package (this repo) | [longle997/ai-plug-in](https://github.com/longle997/ai-plug-in) |
| Website + FastAPI + `/mcp` | [longle997/trip-plan-refactor](https://github.com/longle997/trip-plan-refactor) |
| Tool contracts **v0.1.0** | [docs/go-mates/tool-contracts.md](https://github.com/longle997/trip-plan-refactor/blob/main/docs/go-mates/tool-contracts.md) ([PR #27](https://github.com/longle997/trip-plan-refactor/pull/27) until merged) |
| Product origin | [https://local-trip-planner.vercel.app](https://local-trip-planner.vercel.app) |

Maintainer: Long Le (UTC+7).

## Layout

```text
plugin.json          Portable Agent Plugins manifest
mcp.json             Streamable HTTP MCP + mixed OAuth placeholders
assets/              Square PNG icon and logo (light + dark)
skills/              Five customer-service skills
evals/               Harness cases (not a live runner)
scripts/             validate_package.py, build_release.py
docs/                Architecture, contract pointer, release checklist
validation/          Static validation notes per version
```

## Skills

| Skill | When to use |
|---|---|
| `search-locations` | Public catalog search (no login) |
| `plan-trip` | Unsaved itinerary preview |
| `save-trip` | OAuth + website approval + `create_trip` |
| `manage-trip` | List/open authorized trips |
| `customer-support` | Product help and out-of-scope refusals |

## MCP connection (placeholders)

`mcp.json` points at:

`https://local-trip-planner.vercel.app/mcp`

That URL is a **documented placeholder** until trip-plan-refactor publishes Streamable HTTP `/mcp`. Mixed auth:

- `auth.type`: `mixed` (anonymous public tools; OAuth for writes)
- `authorizationUrl` / `tokenUrl`: `https://PROJECT_REF.supabase.co/auth/v1/oauth/...`
- `client.mode`: `provided`
- `client.clientId`: `REGISTERED_CLIENT_ID`

Replace those after the OAuth spike (GM-05). **Never** put a client secret, API key, or bearer token in this repo or the ZIP. If the provider needs a secret, enter it only in the ChatGPT dashboard.

The portable [mcp.schema.json](https://agent-plugins.org/schemas/1.0.0/mcp.schema.json) forbids unknown server fields; OpenAI still requires `extensions.com.openai.auth` for mixed OAuth. The validator checks the portable body with extensions stripped, then checks the overlay separately.

## Build

```bash
python3 scripts/validate_package.py
python3 scripts/build_release.py
python3 scripts/validate_package.py --zip dist/go-mates-0.1.0.zip
```

Optional: `pip install jsonschema` for Draft 2020-12 checks against the vendored Agent Plugins schemas.

The ZIP contains runtime files at archive root (`plugin.json`, `mcp.json`, `skills/`, `assets/`, plus README/CHANGELOG/LICENSE). Evals and scripts stay in git only.

## Issues

- [GM-12](https://github.com/longle997/ai-plug-in/issues/1) Manifest + MCP declaration
- [GM-13](https://github.com/longle997/ai-plug-in/issues/2) Skills
- [GM-14](https://github.com/longle997/ai-plug-in/issues/3) Evals
- [GM-16](https://github.com/longle997/ai-plug-in/issues/4) ZIP + release checklist

## License

MIT. See [LICENSE](LICENSE).
