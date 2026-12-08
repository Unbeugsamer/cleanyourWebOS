"""Validated observations and a shareable report, independent of transport."""

import json
import math
import re
from dataclasses import dataclass
from datetime import datetime, timezone

from .profiles import REFERENCE_PROFILES

MAX_JSON_BYTES = 16_384
MAX_PAIRED_JSON_BYTES = 262_144

# Manual values are limited to public identifiers, bounded counts and checkboxes.
# None means the field is outside the manual input contract.
FIELDS = {
    "model": "model",
    "market": "market",
    "hardware_platform": "board",
    "firmware": "version",
    "webos_marketing": "marketing",
    "webos_release": "version",
    "sdk": "version",
    "build": "version",
    "ssap_interface": None,
    "system_info_read_access": None,
    "available_interfaces": None,
    "ssap_service_inventory": None,
    "ssap_hdmi_ports": None,
    "energy_saving": None,
    "other_permissions": None,
    "visible_app_count": "count",
    "installed_apps": None,
    "system_applications": None,
    "app_launch_points": None,
    "system_services": None,
    "processes": None,
    "dependencies": None,
    "cpu": None,
    "ram": None,
    "memory_pressure": None,
    "app_storage_total_mib": "size",
    "app_storage_free_mib": "size",
    "system_storage": None,
    "autostart": None,
    "preloading": None,
    "zram": None,
    "swap": None,
    "live_plus": "boolean",
    "ad_personalization": "boolean",
    "home_promotion": "boolean",
    "ai_recommendations": "boolean",
    "voice_recognition": "boolean",
    "quick_start_plus": "boolean",
    "hdmi_ports": "ports",
    "quick_access_visible": "boolean",
    "partner_button_remap_visible": "boolean",
    "usage_statistics_visible": "boolean",
    "usage_statistics": None,
}

MODEL = re.compile(r"(OLED[0-9]{2}[A-Z][0-9][A-Z0-9]{0,4})(?:\.[A-Z0-9]{2,12})?")
BOARD = re.compile(r"O[0-9]{2}[A-Z][0-9]?_(?:DVB|ATSC|ISDB|DTMB)_(?:EU|US|KR|JP|CN|AU)")
VERSION = re.compile(r"[0-9]{1,3}(?:\.[0-9]{1,3}){1,2}(?:-[0-9]{1,6})?")


class InvalidInput(ValueError):
    """Report input is invalid. The exception contains only diagnostic constants."""


def parse_json(raw, *, max_bytes=MAX_JSON_BYTES):
    """Decode bounded JSON and reject ambiguous keys and non-JSON numbers."""
    def object_pairs(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError
        return result

    def reject_constant(_):
        raise ValueError

    def finite_float(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError
        return number

    if len(raw) > max_bytes:
        raise InvalidInput("JSON überschreitet das Größenlimit.")
    try:
        # Force UTF-8 rather than letting json infer a different byte encoding.
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=object_pairs,
                          parse_constant=reject_constant, parse_float=finite_float)
        pending = [(data, 0)]
        while pending:
            value, depth = pending.pop()
            if depth > 24:
                raise ValueError
            if isinstance(value, dict):
                pending.extend((child, depth + 1) for child in value.values())
            elif isinstance(value, list):
                pending.extend((child, depth + 1) for child in value)
        return data
    except (ValueError, RecursionError):
        raise InvalidInput("Ungültiges oder mehrdeutiges JSON.") from None


def normalize(field, value):
    """Return a shareable value, or None when the input is outside the field's grammar."""
    kind = FIELDS[field]
    if kind == "boolean":
        return value if type(value) is bool else None
    if kind == "count":
        return value if type(value) is int and 0 <= value <= 1000 else None
    if kind == "size":
        return value if type(value) is int and 0 <= value <= 1_048_576 else None
    if kind == "ports":
        if (type(value) is list and len(value) <= 8
                and all(type(port) is int and 1 <= port <= 8 for port in value)):
            return sorted(set(value))
        return None
    if not isinstance(value, str) or len(value) > 24:
        return None
    if kind == "model":
        match = MODEL.fullmatch(value)
        return match[1] if match else None
    if kind == "board":
        return value if BOARD.fullmatch(value) else None
    if kind == "market":
        return value if re.fullmatch(r"[A-Z]{2}", value) else None
    if kind == "marketing":
        return value if re.fullmatch(r"[0-9]{2}", value) else None
    if kind == "version":
        return value if VERSION.fullmatch(value) else None
    return None


@dataclass(frozen=True)
class Observation:
    field: str
    source: str
    scope: str
    status: str
    value: object = None

    def as_dict(self):
        info = {"field": self.field, "source": self.source,
                "scope": self.scope, "status": self.status}
        if self.status == "observed":
            info["value"] = self.value
        return info


def manual_observations(data, *, source="manual"):
    if not isinstance(data, dict):
        raise InvalidInput("Die manuelle Eingabe muss ein JSON-Objekt sein.")
    observations = []
    for field in FIELDS:
        if field not in data or FIELDS[field] is None or data[field] is None:
            continue
        value = normalize(field, data[field])
        observations.append(Observation(field, source, "menu_observation",
                                        "observed" if value is not None else "invalid", value))
    return observations


def make_report(mode, observations, *, queries=(), session="offline"):
    """Build the report from normalized observations, never from wire payloads."""
    by_field = {field: [] for field in FIELDS}
    for observation in observations:
        by_field[observation.field].append(observation)
    conflicts = []
    facts = {}
    for field, rows in by_field.items():
        values = [row.value for row in rows if row.status == "observed"]
        if values and all(value == values[0] for value in values):
            facts[field] = values[0]
        elif values:
            conflicts.append(field)
        if not rows:
            rows.append(Observation(field, "none", "outside_session", "not_queried"))

    warnings = []
    release = facts.get("webos_release")
    expected = {"9": "24", "10": "25", "11": "26"}.get(release.split(".")[0]) if release else None
    if expected and facts.get("webos_marketing") not in (None, expected):
        warnings.append("release_marketing_mismatch")

    identity = (facts.get("model"), facts.get("firmware"))
    candidate = REFERENCE_PROFILES.get(identity)
    market = facts.get("market")
    if candidate and market and market not in (candidate.reference_market, "DE"):
        warnings.append("reference_market_unconfirmed")
    if {"model", "firmware"}.intersection(conflicts):
        profile_status = "conflicting_identity"
    elif None in identity:
        profile_status = "insufficient_identity"
    else:
        profile_status = "candidate" if candidate else "unmatched"

    return {
        "schema_version": 1,
        "mode": mode,
        "observed_on_utc": None if mode == "simulation" else datetime.now(timezone.utc).date().isoformat(),
        "session": session,
        "profile": {"status": profile_status, "candidate": candidate.as_dict() if candidate else None,
                    "device_validated": False},
        "conflicts": conflicts,
        "warnings": warnings,
        "queries": list(queries),
        "observations": [row.as_dict() for rows in by_field.values() for row in rows],
    }
