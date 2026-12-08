"""One explicitly confirmed SSAP registration, followed by fixed reads."""

import json
import re
from dataclasses import dataclass

from .inventory import MAX_PAIRED_JSON_BYTES, InvalidInput, Observation, normalize, parse_json
from .ssap import ProtocolError, reply

PERMISSIONS = ("READ_UPDATE_INFO", "READ_INSTALLED_APPS", "READ_INPUT_DEVICE_LIST", "READ_SETTINGS")
PAIRING_TIMEOUT = 30
IDENTIFIER = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]*(?:\.[a-zA-Z0-9_-]+)*")
PORT_ID = re.compile(r"HDMI_([1-8])")

# Only public LG platform identifiers can leave the machine with the default report.
PUBLIC_APPS = frozenset({"com.webos.app.home", "com.webos.app.settings",
                         "com.webos.app.hdmi1", "com.webos.app.hdmi2",
                         "com.webos.app.hdmi3", "com.webos.app.hdmi4"})
PUBLIC_SERVICES = frozenset({"com.webos.applicationManager", "com.webos.service.update",
                             "com.webos.settingsservice", "tv", "system", "api"})


@dataclass(frozen=True)
class Read:
    name: str
    uri: str
    field: str
    payload: tuple = ()
    kind: str = "request"

    def message(self):
        return {"type": self.kind, "id": self.name, "uri": "ssap://" + self.uri,
                "payload": dict(self.payload)}


READS = (
    Read("software", "com.webos.service.update/getCurrentSWInformation", "firmware"),
    Read("services", "api/getServiceList", "ssap_service_inventory"),
    Read("apps", "com.webos.applicationManager/listApps", "installed_apps"),
    Read("launch_points", "com.webos.applicationManager/listLaunchPoints", "app_launch_points"),
    Read("inputs", "tv/getExternalInputList", "ssap_hdmi_ports"),
    Read("energy", "settings/getSystemSettings", "energy_saving",
         (("category", "picture"), ("keys", ("energySaving",)))),
)


class PairingStopped(Exception):
    """Pairing stopped with a fixed, non-sensitive reason."""


def parse_registration(raw):
    try:
        data = parse_json(raw.encode("utf-8")) if isinstance(raw, str) else None
    except (InvalidInput, UnicodeError):
        data = None
    if not isinstance(data, dict) or data.get("id") != "diagnostic_register":
        raise PairingStopped("pairing_invalid")
    if data.get("type") == "error":
        raise PairingStopped("pairing_denied")
    if not isinstance(data.get("payload"), dict):
        raise PairingStopped("pairing_invalid")
    return data.get("type"), data["payload"]


def register(exchange, confirm):
    message = {"id": "diagnostic_register", "type": "register", "payload": {
        "pairingType": "PROMPT", "forcePairing": False,
        "manifest": {"manifestVersion": 1, "appVersion": "1.0", "permissions": list(PERMISSIONS)},
    }}
    kind, payload = parse_registration(exchange(json.dumps(message)))
    if kind != "response" or payload.get("pairingType") != "PROMPT" or payload.get("returnValue") is False or "client-key" in payload:
        raise PairingStopped("pairing_prompt_missing")
    if not confirm():
        raise PairingStopped("pairing_unconfirmed")
    kind, payload = parse_registration(exchange(None, timeout=PAIRING_TIMEOUT))
    key = payload.get("client-key")
    if (kind != "registered" or not isinstance(key, str)
            or not re.fullmatch(r"[!-~]{1,512}", key) or "pairingType" in payload):
        raise PairingStopped("pairing_invalid")
    # Keep neither the key nor the registration response. Reads use this socket.


def summarize(read, payload):
    """Return sanitized report value and optionally private, filtered identifiers."""
    if read.name == "software":
        major, minor = payload.get("major_ver"), payload.get("minor_ver")
        if not (isinstance(major, str) and re.fullmatch(r"[0-9]{2}", major)
                and isinstance(minor, str) and re.fullmatch(r"[0-9]{2}\.[0-9]{2}", minor)):
            return None, None
        return normalize("firmware", major + "." + minor), None
    if read.name == "energy":
        settings = payload.get("settings")
        value = settings.get("energySaving") if isinstance(settings, dict) else None
        return (value if value in ("auto", "off", "min", "med", "max", "screen_off") else None), None

    key, id_key, public_ids = {
        "services": ("services", "name", PUBLIC_SERVICES),
        "apps": ("apps", "id", PUBLIC_APPS),
        "launch_points": ("launchPoints", "id", PUBLIC_APPS),
        "inputs": ("devices", "id", frozenset()),
    }[read.name]
    entries = payload.get(key)
    if not isinstance(entries, list) or len(entries) > 1024:
        return None, None
    if read.name == "inputs":
        ports = []
        for entry in entries:
            value = entry.get(id_key) if isinstance(entry, dict) else None
            if isinstance(value, str) and (match := PORT_ID.fullmatch(value)):
                ports.append(int(match[1]))
        return sorted(set(ports)) if ports or not entries else None, None

    identifiers = set()
    for entry in entries:
        value = entry.get(id_key) if isinstance(entry, dict) else None
        if isinstance(value, str) and len(value) <= 96 and IDENTIFIER.fullmatch(value):
            identifiers.add(value)
    return {"returned_entries": len(entries),
            "public_ids": sorted(identifiers & public_ids)}, sorted(identifiers)


def collect_paired(exchange, confirm):
    try:
        register(exchange, confirm)
    except TimeoutError:
        return "pairing_timeout", [], [], {}
    except OSError:
        return "disconnected", [], [], {}
    except PairingStopped as error:
        return str(error), [], [], {}

    history, observations, detail = [], [], {}
    for read in READS:
        try:
            status, payload = reply(read, exchange(json.dumps(read.message())),
                                    max_bytes=MAX_PAIRED_JSON_BYTES)
        except TimeoutError:
            status, payload = "timeout", {}
        except OSError:
            status, payload = "disconnected", {}
        except ProtocolError:
            status, payload = "invalid_response", {}
        history.append({"id": read.name, "status": status})
        value, identifiers = summarize(read, payload) if status == "answered" else (None, None)
        observations.append(Observation(read.field, "ssap_paired", read.name,
                                        "observed" if value is not None else
                                        "not_reported" if status == "answered" else status, value))
        if identifiers is not None:
            detail[read.field] = identifiers
        if status in ("timeout", "disconnected", "invalid_response"):
            break
    return "registered", observations, history, detail
