# VALIDATION-v0.1.0

**Date:** 29 Dec 2026 (Asia/Bangkok)  
**Package:** Go-Mates plugin `0.1.0`  
**Contracts:** trip-plan-refactor `docs/go-mates/tool-contracts.md` **v0.1.0** ([PR #27](https://github.com/longle997/trip-plan-refactor/pull/27))

## Static (this release)

| Check | Result |
|---|---|
| `python3 scripts/validate_package.py` | Recorded at PR time |
| ZIP root layout | `plugin.json`, `mcp.json`, `skills/`, `assets/` |
| Secrets in git/ZIP | None (placeholders only) |
| Skills vs contract tool names | Named in SKILL.md files |
| Eval suites present | activation, planning, saving, security, recovery including GM-SAVE-03 |

## Not run (blocked)

| Check | Why |
|---|---|
| ChatGPT private install | MCP `/mcp` not published yet |
| Anonymous `search_locations` against live catalog | GM-03 / GM-04 in trip-plan-refactor |
| Mixed-mode OAuth linking | GM-05 spike |
| Website draft approval + `create_trip` | GM-08–10 |
| Two-account security + lost-response after commit | Needs staging MCP + Auth |

Replace `mcp.json` URL and OAuth placeholders when those land, rebuild the ZIP, and append live evidence here (or `VALIDATION-v0.1.1.md` if the version bumps).
