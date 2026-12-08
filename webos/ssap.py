"""Two fixed SSAP messages supported before client registration."""

import json
import re
from dataclasses import dataclass

from .inventory import MAX_JSON_BYTES, InvalidInput, MODEL, Observation, normalize, parse_json

REPLY_TIMEOUT = 4


@dataclass(frozen=True)
class Query:
    name: str
    kind: str
    uri: str | None
    fields: tuple[tuple[str, str], ...]

    def message(self):
        message = {"type": self.kind, "id": self.name, "payload": {}}
        if self.uri:
            message["uri"] = self.uri
        return message


QUERIES = (
    Query("hello", "hello", None, (("deviceOSReleaseVersion", "webos_release"),)),
    Query("get_sys_info", "request", "ssap://system/getSystemInfo", (("modelName", "model"),)),
)


class ProtocolError(Exception):
    """Unusable SSAP response."""


def reply(query, text, *, max_bytes=MAX_JSON_BYTES):
    if not isinstance(text, str):
        raise ProtocolError
    try:
        data = parse_json(text.encode("utf-8"), max_bytes=max_bytes)
    except (InvalidInput, UnicodeError):
        raise ProtocolError from None
    if not isinstance(data, dict):
        raise ProtocolError
    # Some hello implementations omit the id. Ordinary responses must echo it.
    message_id = data.get("id")
    if message_id != query.name and not (query.kind == "hello" and "id" not in data):
        raise ProtocolError
    payload = data.get("payload", {})
    if not isinstance(payload, dict) or "pairingType" in payload or "client-key" in payload:
        raise ProtocolError
    kind = data.get("type")
    expected = "hello" if query.kind == "hello" else "response"
    if kind == "error" or (kind == expected and payload.get("returnValue") is False):
        # Only export a classification. Error text can contain IDs or addresses.
        code = payload.get("errorCode")
        error = data.get("error")
        if isinstance(error, str):
            prefix = re.match(r"^(401|403|404)(?:\s|$)", error, flags=re.ASCII)
            if prefix:
                code = prefix[1]
        if code in (401, 403, "401", "403"):
            return "denied", {}
        if code in (404, "404"):
            return "unavailable", {}
        return "rejected", {}
    if kind != expected or (query.kind == "request" and payload.get("returnValue") is not True):
        raise ProtocolError
    return "answered", payload


def collect(exchange, progress, *, source="ssap", detail=None):
    """Exchange at most two messages and stop after the first unsuccessful query."""
    observations = [Observation("ssap_interface", source, "tls_websocket", "observed", True)]
    history = []
    for query in QUERIES:
        progress(query.name)
        try:
            request = json.dumps(query.message(), separators=(",", ":"))
            status, payload = reply(query, exchange(request))
        except TimeoutError:
            status, payload = "timeout", {}
        except ProtocolError:
            status, payload = "invalid_response", {}
        except OSError:
            status, payload = "disconnected", {}

        history.append({"id": query.name, "status": status})
        for key, field in query.fields:
            raw = payload.get(key)
            value = normalize(field, raw)
            if detail is not None and field == "model" and value and MODEL.fullmatch(raw) and "." in raw:
                detail["model_variant"] = raw
            field_status = status
            if status == "answered":
                field_status = "observed" if value is not None else (
                    "not_reported" if payload.get(key) is None else "invalid")
            observations.append(Observation(field, source, query.name, field_status, value))
        if query.kind == "request":
            granted = status == "answered"
            if granted or status == "denied":
                observations.append(Observation("system_info_read_access", source, query.name,
                                                "observed", granted))
        if status != "answered":
            break
    return observations, history
