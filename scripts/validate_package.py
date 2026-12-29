#!/usr/bin/env python3
"""Validate the Go-Mates portable plugin package (no network, no secrets)."""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = Path(__file__).resolve().parent / "schemas"

PLUGIN_NAME_RE = re.compile(
    r"^(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$"
)
HTTPS_RE = re.compile(r"^https://[^/\s?#]+(?:/[^?#]*)?$", re.IGNORECASE)
REL_ASSET_RE = re.compile(r"^\./assets/[A-Za-z0-9._-]+$")
SKILL_DIRS = (
    "search-locations",
    "plan-trip",
    "save-trip",
    "manage-trip",
    "customer-support",
)
CONTRACT_TOOLS = {
    "search_locations",
    "get_location_details",
    "estimate_route",
    "get_profile",
    "get_my_trips",
    "get_trip_details",
    "prepare_trip_draft",
    "get_draft_status",
    "create_trip",
    "get_operation_status",
}
SECRET_PATTERNS = [
    (re.compile(r"\bsk-[A-Za-z0-9]{16,}\b"), "openai-like secret"),
    (re.compile(r"\bsb_secret_[A-Za-z0-9]+\b"), "supabase secret"),
    (re.compile(r"SUPABASE_SERVICE_ROLE\s*=\s*\S+", re.I), "service_role credential"),
    (re.compile(r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"), "jwt"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"client_secret\s*[:=]\s*['\"][^'\"]+['\"]", re.I), "client_secret assignment"),
]
PLACEHOLDER_ALLOW = (
    "REGISTERED_CLIENT_ID",
    "PROJECT_REF",
    "eyJhbGciOi.fake",  # eval fixture, not a real JWT
)
RUNTIME_NAMES = {
    "plugin.json",
    "mcp.json",
    "README.md",
    "CHANGELOG.md",
    "LICENSE",
}
RUNTIME_PREFIXES = ("assets/", "skills/")
EVAL_SUITES = ("activation", "planning", "saving", "security", "recovery")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def ok(self) -> bool:
        return not self.errors


def load_json(path: Path, report: Report) -> object | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        report.error(f"missing {path.relative_to(ROOT)}")
    except json.JSONDecodeError as exc:
        report.error(f"invalid JSON {path.relative_to(ROOT)}: {exc}")
    return None


def try_jsonschema(instance: object, schema_path: Path, label: str, report: Report) -> None:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    try:
        import jsonschema  # type: ignore
    except ImportError:
        report.warn(
            f"jsonschema not installed; skipped Draft 2020-12 check for {label}. "
            "pip install jsonschema for full schema validation."
        )
        return
    try:
        jsonschema.Draft202012Validator(schema).validate(instance)
    except jsonschema.ValidationError as exc:  # type: ignore[attr-defined]
        report.error(f"{label} schema: {exc.message} at {list(exc.path)}")


def is_https(url: str) -> bool:
    if not HTTPS_RE.match(url):
        return False
    if "@" in url.split("://", 1)[1].split("/", 1)[0]:
        return False
    if "#" in url:
        return False
    return True


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end < 0:
        return None
    block = text[4:end]
    data: dict[str, str] = {}
    for raw in block.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if ":" not in raw:
            return None
        key, value = raw.split(":", 1)
        data[key.strip()] = value.strip().strip('"')
    return data


def scan_secrets(path: Path, report: Report) -> None:
    if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".zip"}:
        return
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return
    rel = str(path.relative_to(ROOT))
    for pattern, label in SECRET_PATTERNS:
        for match in pattern.finditer(text):
            snippet = match.group(0)
            if any(allow in snippet or allow in text[max(0, match.start() - 40) : match.end() + 40] for allow in PLACEHOLDER_ALLOW):
                continue
            # eval security case mentions a fake token in the user message
            if path.parent.name == "evals" and label in {"jwt", "openai-like secret"}:
                continue
            report.error(f"possible secret ({label}) in {rel}")


def validate_plugin(plugin: dict, report: Report) -> None:
    try_jsonschema(plugin, SCHEMAS / "plugin.schema.json", "plugin.json", report)
    name = plugin.get("name")
    if not isinstance(name, str) or not PLUGIN_NAME_RE.match(name):
        report.error("plugin.json name must match Agent Plugins kebab-case pattern")
    if plugin.get("version") != "0.1.0":
        report.error("plugin.json version must be 0.1.0 for this release")
    openai = (plugin.get("extensions") or {}).get("com.openai") or {}
    iface = openai.get("interface") or {}
    for field in ("displayName", "shortDescription", "longDescription", "developerName", "category"):
        if not iface.get(field):
            report.error(f"extensions.com.openai.interface.{field} is required")
    if len(str(iface.get("displayName", ""))) > 30:
        report.error("displayName must be ≤30 characters")
    if len(str(iface.get("shortDescription", ""))) > 30:
        report.error("shortDescription must be ≤30 characters")
    prompts = iface.get("defaultPrompt") or []
    if not isinstance(prompts, list) or not (1 <= len(prompts) <= 3):
        report.error("defaultPrompt must be 1–3 strings")
    else:
        for p in prompts:
            if not isinstance(p, str) or len(p) > 128:
                report.error("each defaultPrompt must be ≤128 characters")
    for key in ("composerIcon", "logo", "composerIconDark", "logoDark"):
        rel = iface.get(key)
        if not rel:
            if key in {"composerIcon", "logo"}:
                report.error(f"interface.{key} is required")
            continue
        if not REL_ASSET_RE.match(rel):
            report.error(f"interface.{key} must be a ./assets/ path")
            continue
        asset = ROOT / rel[2:]
        if not asset.is_file():
            report.error(f"missing asset {rel}")
            continue
        if asset.suffix.lower() == ".png":
            try:
                raw = asset.read_bytes()
                if raw[:8] != b"\x89PNG\r\n\x1a\n":
                    raise ValueError("not a PNG")
                width, height = struct.unpack(">II", raw[16:24])
            except (OSError, struct.error, ValueError) as exc:
                report.error(f"{rel} is not a readable PNG ({exc})")
                continue
            if width != height:
                report.error(f"{rel} must be square (got {width}x{height})")
            if width < 48 or width > 4096:
                report.error(f"{rel} must be 48–4096 px (got {width})")
    for url_key in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        url = iface.get(url_key)
        if url and not is_https(url):
            report.error(f"interface.{url_key} must be HTTPS without credentials or fragment")
    review = openai.get("review") or {}
    cases = (review.get("test_cases") or {})
    pos = cases.get("positive") or []
    neg = cases.get("negative") or []
    if len(pos) != 5:
        report.error("review.test_cases.positive must contain exactly 5 cases")
    if len(neg) != 3:
        report.error("review.test_cases.negative must contain exactly 3 cases")
    for case in pos:
        if "tools_triggered" not in case or "expected_behavior" not in case:
            report.error("positive review cases need tools_triggered and expected_behavior")
    if "demo_recording_url" in review:
        report.warn("demo_recording_url is set; it must be a real accessible recording before MCP review")
    if any(k in json.dumps(plugin) for k in ("test_credentials", "reviewer_instructions")):
        report.error("ZIP metadata must not include test_credentials or reviewer_instructions")


def validate_mcp(mcp: dict, report: Report) -> None:
    servers = mcp.get("mcpServers")
    if not isinstance(servers, dict) or len(servers) != 1:
        report.error("mcp.json must declare exactly one server")
        return
    name, server = next(iter(servers.items()))
    if name != "trip-plan":
        report.error("mcp server key must be trip-plan")
    portable = {k: v for k, v in server.items() if k != "extensions"}
    portable_doc = {"$schema": mcp.get("$schema"), "mcpServers": {name: portable}}
    try_jsonschema(portable_doc, SCHEMAS / "mcp.schema.json", "mcp.json (portable, extensions stripped)", report)

    if server.get("type") != "streamable-http":
        report.error("MCP type must be streamable-http")
    url = server.get("url")
    if not isinstance(url, str) or not is_https(url):
        report.error("MCP url must be HTTPS without credentials or fragment")
    elif not url.endswith("/mcp"):
        report.warn("MCP url does not end with /mcp (co-located FastAPI convention)")
    if server.get("headers"):
        report.error("public submissions must not set nonempty server headers")

    ext = ((server.get("extensions") or {}).get("com.openai") or {})
    auth = ext.get("auth") or {}
    if auth.get("type") != "mixed":
        report.error("auth.type must be mixed (public search + OAuth writes)")
    for field in ("authorizationUrl", "tokenUrl"):
        value = auth.get(field)
        if not isinstance(value, str) or not is_https(value):
            report.error(f"auth.{field} must be an HTTPS URL (placeholders allowed)")
    client = auth.get("client") or {}
    if client.get("mode") != "provided":
        report.error("auth.client.mode must be provided until the OAuth spike selects dcr/cimd")
    if not client.get("clientId"):
        report.error("auth.client.clientId is required for provided mode")
    if re.search(r"(secret|token|api[_-]?key)", json.dumps(auth), re.I) and "REGISTERED_CLIENT_ID" not in json.dumps(auth):
        report.error("mcp auth looks like it contains a secret field")
    if "PROJECT_REF" in json.dumps(auth) or "REGISTERED_CLIENT_ID" in json.dumps(client):
        report.warn(
            "mcp.json still uses OAuth placeholders (PROJECT_REF / REGISTERED_CLIENT_ID). "
            "Replace after GM-05; do not put a client secret in Git."
        )
    if "local-trip-planner.vercel.app/mcp" in str(url):
        report.warn(
            "MCP URL is the documented product-origin placeholder. "
            "It is not live until trip-plan-refactor publishes /mcp."
        )


def validate_skills(report: Report) -> None:
    skills_root = ROOT / "skills"
    found = {p.name for p in skills_root.iterdir() if p.is_dir()} if skills_root.is_dir() else set()
    expected = set(SKILL_DIRS)
    if found != expected:
        report.error(f"skills/ must be exactly {sorted(expected)}; found {sorted(found)}")
    mentioned_tools: set[str] = set()
    for name in SKILL_DIRS:
        skill_md = ROOT / "skills" / name / "SKILL.md"
        if not skill_md.is_file():
            report.error(f"missing {skill_md.relative_to(ROOT)}")
            continue
        text = skill_md.read_text(encoding="utf-8")
        meta = parse_frontmatter(text)
        if not meta:
            report.error(f"{skill_md.relative_to(ROOT)} needs YAML frontmatter")
            continue
        if meta.get("name") != name:
            report.error(f"{name}/SKILL.md name must equal directory name")
        desc = meta.get("description", "")
        if len(desc) < 40:
            report.error(f"{name} description is too short for activation")
        refs = ROOT / "skills" / name / "references"
        if not refs.is_dir() or not any(refs.iterdir()):
            report.error(f"{name} must include references/")
        for tool in CONTRACT_TOOLS:
            if re.search(rf"\b{tool}\b", text):
                mentioned_tools.add(tool)
        if "approved: true" in text.lower() and name == "save-trip":
            # save-trip forbids the flag; mentioning it as forbidden is OK
            pass
        if name == "save-trip" and "approvalUrl" not in text:
            report.error("save-trip must mention approvalUrl")
        if name == "search-locations" and "popularityBasis" not in text:
            report.error("search-locations must mention popularityBasis")
    missing_tools = CONTRACT_TOOLS - mentioned_tools
    if missing_tools:
        report.warn(f"contract tools not named in any SKILL.md: {sorted(missing_tools)}")

    pointer = ROOT / "docs" / "tool-contracts.md"
    if pointer.is_file():
        body = pointer.read_text(encoding="utf-8")
        if "0.1.0" not in body or "trip-plan-refactor" not in body:
            report.error("docs/tool-contracts.md must point at refactor v0.1.0, not fork it")
        if "```json" in body and "search_locations" in body and len(body) > 4000:
            report.error("docs/tool-contracts.md looks like a forked copy; keep a pointer only")


def validate_evals(report: Report) -> None:
    schema_path = ROOT / "evals" / "schema.json"
    schema = load_json(schema_path, report)
    if not isinstance(schema, dict):
        return
    ids: set[str] = set()
    for suite in EVAL_SUITES:
        path = ROOT / "evals" / f"{suite}.json"
        data = load_json(path, report)
        if not isinstance(data, dict):
            continue
        if data.get("suite") != suite:
            report.error(f"{path.name} suite field must be {suite}")
        if data.get("contractVersion") != "0.1.0":
            report.error(f"{path.name} contractVersion must be 0.1.0")
        try:
            import jsonschema  # type: ignore
        except ImportError:
            pass
        else:
            try:
                jsonschema.Draft202012Validator(schema).validate(data)
            except jsonschema.ValidationError as exc:  # type: ignore[attr-defined]
                report.error(f"{path.name} eval schema: {exc.message}")
        for case in data.get("cases") or []:
            cid = case.get("id")
            if cid in ids:
                report.error(f"duplicate eval id {cid}")
            ids.add(cid)
            if case.get("severity") == "critical" and suite == "saving":
                exp = case.get("expected") or {}
                if case.get("id") == "GM-SAVE-03" and not exp.get("requires_new_approval"):
                    report.error("GM-SAVE-03 must require a new approval")
    if "GM-SAVE-03" not in ids:
        report.error("evals must include GM-SAVE-03 (stale approved revision)")


def validate_zip_layout(zip_path: Path | None, report: Report) -> None:
    if zip_path is None:
        return
    if not zip_path.is_file():
        report.error(f"ZIP not found: {zip_path}")
        return
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
    if names and names[0].startswith("go-mates/") and "plugin.json" not in names:
        report.error("ZIP must have plugin.json at archive root, not inside a wrapper folder")
    if "plugin.json" not in names or "mcp.json" not in names:
        report.error("ZIP root must include plugin.json and mcp.json")
    for forbidden in ("evals/", "scripts/", "docs/", "validation/", ".git/"):
        if any(n.startswith(forbidden) for n in names):
            report.error(f"ZIP must not include {forbidden}")
    if not any(n.startswith("skills/search-locations/") for n in names):
        report.error("ZIP missing skills")
    if not any(n.startswith("assets/") and n.endswith(".png") for n in names):
        report.error("ZIP missing PNG assets")


def iter_repo_files() -> list[Path]:
    skip_parts = {".git", "dist", "__pycache__", ".venv"}
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in skip_parts for part in path.parts):
            continue
        files.append(path)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, default=None, help="also check a built ZIP")
    args = parser.parse_args()
    report = Report()

    plugin = load_json(ROOT / "plugin.json", report)
    mcp = load_json(ROOT / "mcp.json", report)
    if isinstance(plugin, dict):
        validate_plugin(plugin, report)
    if isinstance(mcp, dict):
        validate_mcp(mcp, report)
    validate_skills(report)
    validate_evals(report)
    for path in iter_repo_files():
        scan_secrets(path, report)
    validate_zip_layout(args.zip, report)

    for warn in report.warnings:
        print(f"WARN  {warn}")
    for err in report.errors:
        print(f"ERROR {err}")
    if report.ok():
        print("OK    plugin package 0.1.0")
        return 0
    print(f"FAIL  {len(report.errors)} error(s)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
