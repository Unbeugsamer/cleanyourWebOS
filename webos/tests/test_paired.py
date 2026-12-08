import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from webos.__main__ import main
from webos.inventory import Observation, make_report, manual_observations
from webos.paired import READS, collect_paired


class Fake:
    def __init__(self, *responses):
        self.responses = iter(responses)
        self.messages = []

    def exchange(self, message, **kwargs):
        self.messages.append(json.loads(message) if message is not None else None)
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return json.dumps(response)


PROMPT = {"type": "response", "id": "diagnostic_register", "payload": {"pairingType": "PROMPT"}}
REGISTERED = {"type": "registered", "id": "diagnostic_register", "payload": {"client-key": "test-key"}}


def answered(name, **payload):
    return {"type": "response", "id": name, "payload": {"returnValue": True, **payload}}


class PairingTest(unittest.TestCase):
    def test_requires_visible_prompt_and_local_confirmation(self):
        for response, decision, status in (
            (REGISTERED, True, "pairing_prompt_missing"),
            (PROMPT, False, "pairing_unconfirmed"),
            ({"type": "error", "id": "diagnostic_register"}, True, "pairing_denied"),
            ({"type": "response", "id": "wrong", "payload": {"pairingType": "PROMPT"}}, True, "pairing_invalid"),
        ):
            with self.subTest(status=status):
                fake = Fake(response)
                result, observations, history, detail = collect_paired(fake.exchange, lambda: decision)
                self.assertEqual((result, observations, history, detail), (status, [], [], {}))
                self.assertEqual(len(fake.messages), 1)
                self.assertEqual(fake.messages[0]["type"], "register")

    def test_only_exact_manifest_and_reads_and_shareable_fields(self):
        fake = Fake(
            PROMPT, REGISTERED, answered("software", major_ver="43", minor_ver="21.96", serial="hidden"),
            answered("services", services=[{"name": "tv"}, {"name": "local.user.service"}]),
            answered("apps", apps=[{"id": "com.webos.app.home", "title": "Private Name"},
                                   {"id": "local.user.app", "title": "Private App"}]),
            answered("launch_points", launchPoints=[]),
            answered("inputs", devices=[{"id": "HDMI_2", "label": "Private HDMI"}, {"id": "private-device"}]),
            answered("energy", settings={"energySaving": "off", "private": "token"}),
        )
        result, rows, history, detail = collect_paired(fake.exchange, lambda: True)
        self.assertEqual(result, "registered")
        self.assertEqual(fake.messages[0], {
            "id": "diagnostic_register", "type": "register", "payload": {
                "pairingType": "PROMPT", "forcePairing": False, "manifest": {
                    "manifestVersion": 1, "appVersion": "1.0", "permissions": [
                        "READ_UPDATE_INFO", "READ_INSTALLED_APPS", "READ_INPUT_DEVICE_LIST", "READ_SETTINGS",
                    ],
                },
            },
        })
        self.assertIsNone(fake.messages[1])
        self.assertEqual([msg["uri"] for msg in fake.messages[2:]], [
            "ssap://com.webos.service.update/getCurrentSWInformation",
            "ssap://api/getServiceList",
            "ssap://com.webos.applicationManager/listApps",
            "ssap://com.webos.applicationManager/listLaunchPoints",
            "ssap://tv/getExternalInputList", "ssap://settings/getSystemSettings",
        ])
        self.assertEqual(fake.messages[-1]["payload"], {"category": "picture", "keys": ["energySaving"]})
        self.assertTrue(all(msg["payload"] == {} for msg in fake.messages[2:-1]))
        self.assertEqual(len(history), len(READS))
        self.assertEqual(detail["installed_apps"], ["com.webos.app.home", "local.user.app"])
        exported = json.dumps(make_report("paired", rows, queries=history))
        for private in ("Private", "local.user", "test-key", "hidden", "private-device", "token"):
            self.assertNotIn(private, exported)
        self.assertIn("com.webos.app.home", exported)
        self.assertEqual(rows[0].value, "43.21.96")
        self.assertEqual(rows[-2].value, [2])

    def test_large_inventories_are_bounded_and_only_identifiers_are_kept(self):
        fake = Fake(PROMPT, REGISTERED, answered("software"), answered("services", services=[]),
                    answered("apps", apps=[{"id": "public.test", "title": "a" * 24_000}]),
                    answered("launch_points", tooLarge="b" * 262_144))
        result, rows, history, detail = collect_paired(fake.exchange, lambda: True)
        self.assertEqual(result, "registered")
        self.assertEqual(detail["installed_apps"], ["public.test"])
        self.assertEqual(rows[2].value, {"returned_entries": 1, "public_ids": []})
        self.assertEqual(history[-1], {"id": "launch_points", "status": "invalid_response"})
        self.assertEqual(len(fake.messages), 6)

    def test_denial_never_causes_retry_or_additional_permissions(self):
        fake = Fake(PROMPT, REGISTERED, {"type": "error", "id": "software", "error": "401 private"},
                    TimeoutError())
        result, rows, history, _ = collect_paired(fake.exchange, lambda: True)
        self.assertEqual(result, "registered")
        self.assertEqual([r.status for r in rows], ["denied", "timeout"])
        self.assertEqual([h["id"] for h in history], ["software", "services"])
        self.assertEqual(len(fake.messages), 4)

    def test_profile_and_versions_preserve_unresolved_disagreement(self):
        observations = manual_observations(
            {"model": "OLED48C43LA.AEU", "market": "DE", "firmware": "43.21.96",
             "webos_marketing": "25", "webos_release": "11.2.0"})
        observations.append(Observation("firmware", "ssap_paired", "software", "observed", "43.21.94"))
        report = make_report("paired", observations)
        self.assertEqual(report["profile"]["status"], "conflicting_identity")
        self.assertEqual(report["warnings"], ["release_marketing_mismatch"])
        self.assertEqual(report["conflicts"], ["firmware"])
        self.assertNotIn(".AEU", json.dumps(report))


class LiveGateTest(unittest.TestCase):
    def test_pairing_and_capture_require_separate_flags_before_connecting(self):
        with patch("socket.socket") as network, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["certificate", "--host", "192.168.10.2"]), 2)
            self.assertEqual(main(["paired", "--host", "192.168.10.2", "--fingerprint", "a" * 64,
                                   "--confirm-live", "--confirm-pairing"]), 2)
            network.assert_not_called()

    def test_detail_file_is_private_and_contains_only_filtered_local_fields(self):
        fake = Fake({"type": "hello", "payload": {"deviceOSReleaseVersion": "11.2.0"}},
                    answered("get_sys_info", modelName="OLED48C43LA.AEU", serialNumber="hidden"))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "detail.json"
            args = ["ssap", "--host", "192.168.10.2", "--fingerprint", "a" * 64,
                    "--confirm-live", "--detail", str(path)]
            out = io.StringIO()
            with patch("webos.__main__.open_ssap") as transport, contextlib.redirect_stdout(out), \
                    contextlib.redirect_stderr(io.StringIO()):
                transport.return_value.__enter__.return_value = fake.exchange
                self.assertEqual(main(args), 0)
                self.assertEqual(main(args), 2)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            detail = json.loads(path.read_text())
            self.assertEqual(detail["local_detail"], {"model_variant": "OLED48C43LA.AEU"})
            self.assertNotIn("hidden", json.dumps(detail))
            self.assertNotIn("AEU", out.getvalue())
