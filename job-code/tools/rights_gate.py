#!/usr/bin/env python3
"""rights_gate.py - per-source rights decisions for the clip pipeline.

There is NO blanket ban on third-party creators. Every source is looked up in
config/rights.json and each operation is decided separately:

    python rights_gate.py check <source_url> <operation> [--flag drm ...]
    python rights_gate.py plan  <source_url>

Operations (tracked separately, never implied by one another):
    metadata_research   public listing/metadata for trend research (no media)
    viewing             watching the media
    downloading         saving a copy of the media
    private_analysis    frames/audio read for internal analysis, not published
    extracting_clips    cutting a segment out of the media
    editing_transforming changing the media in a production
    public_redistribution  publishing media (or a derivative) publicly
    commercial_use      monetised use

Categories: USER_OWNED, AUTHORIZED, LICENSED, PUBLIC_DOMAIN, LEGAL_EXCEPTION,
UNKNOWN, PROHIBITED.

Rules:
- Missing source, or a source with no record, is UNKNOWN: only metadata_research is allowed.
- An empty registry means UNKNOWN for every source. It never means "authorized".
- Downloading permission never implies publication or commercial use.
- Permissions must be explicitly "granted" per operation, backed by a verification date,
  and not expired. LEGAL_EXCEPTION also needs a named reviewer.
- Platform blockers (DRM, login wall, paywall, age gate, access-control bypass) deny everything.
- PROHIBITED denies everything, including metadata research.
- When downloading is not allowed, `plan` returns an original-replacement route: research
  continues on metadata, and the Producer creates new material instead of reusing footage.

Standard library only. Exit code 0 = allowed, 1 = denied, 2 = usage or registry error.
"""
import datetime as dt
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = ROOT / "config" / "rights.json"

CATEGORIES = {"USER_OWNED", "AUTHORIZED", "LICENSED", "PUBLIC_DOMAIN", "LEGAL_EXCEPTION", "UNKNOWN", "PROHIBITED"}
PERMISSION_KEYS = {
    "viewing", "downloading", "private_analysis", "extracting_clips",
    "editing_transforming", "public_redistribution", "commercial_use",
}
OPERATIONS = PERMISSION_KEYS | {"metadata_research"}
PERMISSION_VALUES = {"granted", "denied", "unknown"}
PLATFORM_BLOCKERS = {"drm", "login_required", "paywall", "age_gate", "access_control_bypass"}
# Operations that need an attribution line when the record requires one.
ATTRIBUTION_OPS = {"extracting_clips", "editing_transforming", "public_redistribution"}


class RegistryError(ValueError):
    pass


@dataclass
class Decision:
    allowed: bool
    operation: str
    category: str
    reason: str
    attribution: Optional[str] = None


@dataclass
class Plan:
    mode: str  # "download" or "original_replacement"
    download_allowed: bool
    analysis_allowed: bool
    metadata_allowed: bool
    notes: list = field(default_factory=list)


# ---------- registry ----------

def load_registry(path: Path = REGISTRY_PATH) -> dict:
    """Load and validate config/rights.json. A missing file is an empty registry."""
    if not path.exists():
        return {"version": 2, "policy": {}, "sources": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as ex:
        raise RegistryError(f"invalid JSON in {path}: {ex}") from ex
    validate_registry(data)
    return data


def _parse_date(value, field_name: str, sid: str) -> Optional[dt.date]:
    if value in (None, ""):
        return None
    try:
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError) as ex:
        raise RegistryError(f"{sid}: {field_name} must be YYYY-MM-DD, got {value!r}") from ex


def validate_registry(data: dict) -> None:
    if not isinstance(data, dict) or not isinstance(data.get("sources", []), list):
        raise RegistryError("registry must be an object with a 'sources' list")
    seen = set()
    for rec in data.get("sources", []):
        sid = rec.get("id") or "<no id>"
        if not rec.get("id"):
            raise RegistryError("every source needs an id")
        if sid in seen:
            raise RegistryError(f"duplicate source id {sid}")
        seen.add(sid)
        if rec.get("category") not in CATEGORIES:
            raise RegistryError(f"{sid}: unknown category {rec.get('category')!r}")
        perms = rec.get("permissions", {})
        if not isinstance(perms, dict):
            raise RegistryError(f"{sid}: permissions must be an object")
        for key, value in perms.items():
            if key not in PERMISSION_KEYS:
                raise RegistryError(f"{sid}: unknown permission {key!r}")
            if value not in PERMISSION_VALUES:
                raise RegistryError(f"{sid}: permission {key} must be granted|denied|unknown")
        _parse_date(rec.get("verified_at"), "verified_at", sid)
        _parse_date(rec.get("expires_at"), "expires_at", sid)


def normalise_url(url: str) -> str:
    """Canonical YouTube form (video id), otherwise the URL without query noise."""
    p = urlparse(url.strip())
    host = p.netloc.lower().removeprefix("www.").removeprefix("m.")
    if host == "youtu.be":
        return f"youtube:{p.path.strip('/')}"
    if host.endswith("youtube.com"):
        parts = [x for x in p.path.split("/") if x]
        if parts[:1] == ["shorts"] and len(parts) > 1:
            return f"youtube:{parts[1]}"
        if p.path == "/watch":
            vid = parse_qs(p.query).get("v", [""])[0]
            if vid:
                return f"youtube:{vid}"
    return f"{host}{p.path.rstrip('/')}"


def find_source(registry: dict, url: str) -> Optional[dict]:
    key = normalise_url(url)
    for rec in registry.get("sources", []):
        if normalise_url(rec.get("source_url", "")) == key or rec.get("id") == url:
            return rec
    return None


# ---------- decisions ----------

def check(registry: dict, url: str, operation: str, flags=(), today: Optional[dt.date] = None) -> Decision:
    today = today or dt.date.today()
    if operation not in OPERATIONS:
        raise ValueError(f"unknown operation {operation!r}")
    rec = find_source(registry, url)
    category = rec["category"] if rec else "UNKNOWN"
    flags = set(flags)

    blocked = flags & PLATFORM_BLOCKERS
    if blocked:
        return Decision(False, operation, category, f"platform restriction: {', '.join(sorted(blocked))}")
    if category == "PROHIBITED":
        return Decision(False, operation, category, "source marked PROHIBITED")
    if operation == "metadata_research":
        return Decision(True, operation, category, "public metadata for research, no media")
    if rec is None:
        return Decision(False, operation, "UNKNOWN", "no rights record for this source (rights unknown)")
    if category == "UNKNOWN":
        return Decision(False, operation, category, "rights unknown")
    if category == "USER_OWNED":
        return Decision(True, operation, category, "owned or controlled by the user")

    if not rec.get("verified_at"):
        return Decision(False, operation, category, "no verification date on the record")
    expires = _parse_date(rec.get("expires_at"), "expires_at", rec["id"])
    if expires and today > expires:
        return Decision(False, operation, category, f"permission expired on {expires.isoformat()}")
    if category == "LEGAL_EXCEPTION" and not rec.get("reviewed_by"):
        return Decision(False, operation, category, "legal exception not reviewed by a named reviewer")

    grant = (rec.get("permissions") or {}).get(operation, "unknown")
    if grant != "granted":
        return Decision(False, operation, category, f"{operation} is {grant}, not granted")

    attribution = None
    if operation in ATTRIBUTION_OPS and rec.get("attribution_text"):
        attribution = rec["attribution_text"]
    return Decision(True, operation, category, f"{operation} granted for {category}", attribution)


def plan(registry: dict, url: str, today: Optional[dt.date] = None) -> Plan:
    """What the acquisition step may do for this source."""
    dl = check(registry, url, "downloading", today=today)
    an = check(registry, url, "private_analysis", today=today)
    md = check(registry, url, "metadata_research", today=today)
    if dl.allowed:
        return Plan("download", True, an.allowed, md.allowed,
                    ["download permitted; publication still needs its own grant"])
    notes = [f"download denied: {dl.reason}",
             "research continues on public metadata; producer creates original replacement material"]
    return Plan("original_replacement", False, an.allowed, md.allowed, notes)


# ---------- CLI ----------

def _cli(argv) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd, url = argv[1], argv[2]
    try:
        registry = load_registry()
    except RegistryError as ex:
        print(f"registry error: {ex}", file=sys.stderr)
        return 2
    if cmd == "plan":
        p = plan(registry, url)
        print(json.dumps(p.__dict__, ensure_ascii=False, indent=2))
        return 0
    if cmd == "check":
        if len(argv) < 4:
            print("usage: rights_gate.py check <url> <operation> [--flag NAME]", file=sys.stderr)
            return 2
        flags = [argv[i + 1] for i, a in enumerate(argv) if a == "--flag" and i + 1 < len(argv)]
        try:
            d = check(registry, url, argv[3], flags)
        except ValueError as ex:
            print(str(ex), file=sys.stderr)
            return 2
        print(json.dumps(d.__dict__, ensure_ascii=False, indent=2))
        return 0 if d.allowed else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(_cli(sys.argv))
