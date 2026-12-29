# Release checklist

Plugin version is `plugin.json` `version`. Contracts version is **0.1.0** in trip-plan-refactor.

## Every ZIP

- [ ] `python3 scripts/validate_package.py` exits 0
- [ ] `python3 scripts/build_release.py` writes `dist/go-mates-<version>.zip`
- [ ] ZIP root contains `plugin.json`, `mcp.json`, `skills/`, `assets/` — not `evals/` or `scripts/`
- [ ] No secrets (`client_secret`, API keys, JWTs, private keys)
- [ ] Skills still match [tool-contracts.md v0.1.0](https://github.com/longle997/trip-plan-refactor/blob/main/docs/go-mates/tool-contracts.md)

## Before a private ChatGPT install

- [ ] trip-plan-refactor `/mcp` is live HTTPS (replace placeholder URL)
- [ ] OAuth spike passed: real `authorizationUrl`, `tokenUrl`, `clientId` (secret only in dashboard)
- [ ] Domain verification token hosted if the portal requires it
- [ ] Catalog search returns sourced Da Lat rows anonymously
- [ ] Website review page exists at `/ai/drafts/:id/review`

## Before public directory submission

- [ ] Privacy and terms URLs return real pages (today they are placeholders)
- [ ] Five positive + three negative review cases still accurate
- [ ] Accessible demo recording URL in `extensions.com.openai.review`
- [ ] Branding contrast and square icons (already in `assets/`)
- [ ] Two-account staging run from plan §13
- [ ] `validation/VALIDATION-v<version>.md` records live evidence — not only this static check

Public listing is an external OpenAI review. Do not promise approval. Do not submit a tunnel-only MCP URL.
