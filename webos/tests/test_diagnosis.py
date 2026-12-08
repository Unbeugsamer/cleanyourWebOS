import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from webos.__main__ import main
from webos.inventory import InvalidInput, make_report, manual_observations, parse_json
from webos.ssap import collect
from webos.transport import TransportFailure, live_parameters


def run_cli(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(args)
    return code, out.getvalue(), err.getvalue()


def script(*responses):
    incoming = iter(responses)
    requests = []

    def exchange(message):
        requests.append(json.loads(message))
        response = next(incoming)
        if isinstance(response, Exception):
            raise response
        return json.dumps(response) if isinstance(response, dict) else response

    observations, queries = collect(exchange, lambda _: None)
    return requests, make_report("ssap", observations, queries=queries)


def fields(report, name):
    return [row for row in report["observations"] if row["field"] == name]


class InventoryTest(unittest.TestCase):
    def test_manual_whitelist_discards_private_values_and_preserves_false_and_zero(self):
        observations = manual_observations({
            "model": "OLED48C43LA.AEU", "firmware": "43.21.96", "live_plus": False,
            "hdmi_ports": [4, 1, 4], "visible_app_count": 0, "sdk": "192.168.17.14",
            "system_services": ["secret"], "ssid": "private", "serial": "sensitive",
            "hardware_platform": "org.account.example", "app_storage_free_mib": True,
        })
        report = make_report("manual", observations)
        self.assertEqual(report["profile"]["status"], "candidate")
        self.assertIs(report["profile"]["device_validated"], False)
        self.assertEqual(fields(report, "model")[0]["value"], "OLED48C43LA")
        self.assertIs(fields(report, "live_plus")[0]["value"], False)
        self.assertEqual(fields(report, "visible_app_count")[0]["value"], 0)
        self.assertEqual(fields(report, "hdmi_ports")[0]["value"], [1, 4])
        self.assertEqual(fields(report, "sdk")[0]["status"], "invalid")
        self.assertEqual(fields(report, "hardware_platform")[0]["status"], "invalid")
        self.assertEqual(fields(report, "app_storage_free_mib")[0]["status"], "invalid")
        self.assertEqual(fields(report, "system_services")[0]["status"], "not_queried")
        serialized = json.dumps(report)
        for value in ("192.168.17.14", "secret", "private", "sensitive", ".AEU", "org.account.example"):
            self.assertNotIn(value, serialized)

    def test_report_for_unmatched_2024_models_does_not_inherit_reference_status(self):
        for model in ("OLED55B49LA", "OLED65G49LS", "OLED77M49LA"):
            with self.subTest(model=model):
                observations = manual_observations({"model": model, "firmware": "43.21.96"})
                self.assertEqual(make_report("manual", observations)["profile"]["status"], "unmatched")

    def test_conflicting_model_is_preserved_and_prevents_profile_matching(self):
        manual = manual_observations({"model": "OLED48C43LA", "firmware": "43.21.96"})
        responses = iter((
            '{"type":"hello","payload":{"deviceOSReleaseVersion":"11.2.0"}}',
            '{"type":"response","id":"get_sys_info","payload":{"returnValue":true,"modelName":"OLED65C43LA"}}',
        ))
        ssap, queries = collect(lambda _: next(responses), lambda _: None)
        report = make_report("ssap", manual + ssap, queries=queries)
        self.assertEqual(report["conflicts"], ["model"])
        self.assertEqual(report["profile"]["status"], "conflicting_identity")
        self.assertIsNone(report["profile"]["candidate"])
        self.assertEqual([row["value"] for row in fields(report, "model")],
                         ["OLED48C43LA", "OLED65C43LA"])

    def test_json_rejects_duplicates_nonfinite_large_and_excessively_nested(self):
        for raw in (b'{"model":"a","model":"b"}', b'{"value":NaN}', b" " * 16385,
                    b"[" * 1500 + b"]" * 1500, b"\xff"):
            with self.subTest(length=len(raw)), self.assertRaises(InvalidInput):
                parse_json(raw)


class SsapTest(unittest.TestCase):
    def test_only_exact_queries_and_no_raw_hardware_data(self):
        requests, report = script(
            {"type": "hello", "payload": {"deviceOSReleaseVersion": "11.2.0-3711",
                                         "deviceUUID": "unique-id", "socketPath": "wss://evil.test"}},
            {"type": "response", "id": "get_sys_info", "payload": {"returnValue": True,
                "modelName": "OLED48C43LA.AEU", "deviceName": "private name", "firmware": "43.21.96"}},
        )
        self.assertEqual(requests, [
            {"id": "hello", "type": "hello", "payload": {}},
            {"id": "get_sys_info", "type": "request", "uri": "ssap://system/getSystemInfo", "payload": {}},
        ])
        self.assertEqual(fields(report, "webos_release")[0]["value"], "11.2.0-3711")
        self.assertEqual(fields(report, "firmware")[0]["status"], "not_queried")
        for value in ("unique-id", "evil.test", "private name"):
            self.assertNotIn(value, json.dumps(report))

    def test_permission_denial_and_missing_endpoint_are_distinct(self):
        for code, expected in ((401, "denied"), (403, "denied"), (404, "unavailable"), (500, "rejected")):
            with self.subTest(code=code):
                _, report = script(
                    {"type": "hello", "payload": {"deviceOSReleaseVersion": "10.0.0"}},
                    {"type": "error", "id": "get_sys_info", "error": f"{code} private"},
                )
                self.assertEqual(report["queries"][-1]["status"], expected)
                self.assertEqual(fields(report, "model")[0]["status"], expected)
                self.assertNotIn("private", json.dumps(report))
                if expected == "denied":
                    self.assertIs(fields(report, "system_info_read_access")[0]["value"], False)

    def test_mismatch_and_unsolicited_registration_stop_after_hello(self):
        for first in ({"type": "hello", "id": "unrelated"},
                      {"type": "registered", "id": "hello", "payload": {"client-key": "private"}},
                      {"type": "hello", "payload": {"pairingType": "PROMPT"}},
                      '{"type":"hello","type":"response"}',
                      {"type": "hello", "payload": ["unexpected"]}, '{"type":' + " " * 16384):
            with self.subTest(first=str(first)[:70]):
                requests, report = script(first)
                self.assertEqual(len(requests), 1)
                self.assertEqual(report["queries"], [{"id": "hello", "status": "invalid_response"}])

    def test_missing_values_are_not_filled_and_marketing_versions_arent_inferred(self):
        for version in ("9.0.0", "10.0.0", "11.0.0"):
            _, report = script({"type": "hello", "payload": {"deviceOSReleaseVersion": version}},
                               {"type": "response", "id": "get_sys_info", "payload": {"returnValue": True}})
            self.assertEqual(fields(report, "webos_release")[0]["value"], version)
            self.assertEqual(fields(report, "model")[0]["status"], "not_reported")
            self.assertEqual(fields(report, "webos_marketing")[0]["status"], "not_queried")

    def test_timeout_and_disconnect_are_distinct_and_not_retried(self):
        for error, status in ((TimeoutError(), "timeout"), (OSError("private"), "disconnected")):
            requests, report = script(error)
            self.assertEqual(len(requests), 1)
            self.assertEqual(report["queries"][0]["status"], status)
            self.assertNotIn("private", json.dumps(report))


class CliTest(unittest.TestCase):
    def test_offline_modes_and_unconfirmed_live_never_open_socket(self):
        with tempfile.TemporaryDirectory() as temp, patch("socket.socket") as socket:
            manual = Path(temp) / "menu.json"
            manual.write_text('{"visible_app_count": 0}', encoding="utf-8")
            code, out, _ = run_cli("manual", str(manual))
            self.assertEqual(code, 0)
            self.assertEqual(fields(json.loads(out), "visible_app_count")[0]["value"], 0)
            code, out, _ = run_cli("simulate")
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["mode"], "simulation")
            self.assertEqual(fields(json.loads(out), "model")[0]["source"], "simulation")
            code, out, err = run_cli("ssap", "--host", "192.168.22.8", "--fingerprint", "f" * 64)
            self.assertEqual((code, out), (2, ""))
            self.assertIn("Freigabe", err)
            self.assertNotIn("192.168", err)
            socket.assert_not_called()

    def test_only_private_numeric_ipv4_and_valid_pin_are_accepted(self):
        for host in ("example.test", "192.168.1.2:3001", "127.0.0.1", "169.254.1.2", "8.8.8.8", "fd00::1"):
            with self.subTest(host=host), self.assertRaises(InvalidInput):
                live_parameters(host, "a" * 64, True)
        with self.assertRaises(InvalidInput):
            live_parameters("192.168.1.2", "identity", True)

    def test_unpinned_transport_fails_before_network(self):
        with patch("webos.transport.version", return_value="16.0"), patch("socket.socket") as socket:
            code, out, _ = run_cli("ssap", "--host", "192.168.22.8", "--confirm-live",
                                   "--fingerprint", "a" * 64)
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["session"], "dependency_missing_or_unpinned")
        socket.assert_not_called()

    def test_connection_failure_is_reported_without_echoing_input(self):
        with patch("webos.__main__.open_ssap", side_effect=TransportFailure("identity_mismatch")):
            code, out, err = run_cli("ssap", "--host", "192.168.22.8", "--confirm-live",
                                     "--fingerprint", "a" * 64)
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["session"], "identity_mismatch")
        self.assertNotIn("192.168", out + err)
        self.assertNotIn("a" * 64, out + err)
