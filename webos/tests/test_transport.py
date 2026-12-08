"""TLS tests use a local fake TV with a newly generated certificate."""

import hashlib
import ipaddress
import json
import shutil
import socket
import ssl
import subprocess
import tempfile
import threading
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from webos.ssap import collect
from webos.transport import TransportFailure, has_pinned_transport, open_ssap

LOOPBACK = ipaddress.IPv4Address("127.0.0.1")


@unittest.skipUnless(has_pinned_transport() and shutil.which("openssl"),
                     "requires the pinned optional websockets dependency and openssl")
class TlsTransportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cert = Path(directory.name) / "cert.pem"
        key = Path(directory.name) / "key.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-subj", "/CN=offline fixture", "-keyout", str(key), "-out", str(cert)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        cls.pin = hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert.read_text())).digest()
        cls.ssl = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        cls.ssl.num_tickets = 0
        cls.ssl.load_cert_chain(cert, key)

    @contextmanager
    def https_fixture(self, response=None):
        """Record all bytes seen after TLS, even if an upgrade is never attempted."""
        received = []
        errors = []
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            sock.listen(1)
            sock.settimeout(4)
            port = sock.getsockname()[1]

            def server():
                try:
                    raw, _ = sock.accept()
                    with raw, self.ssl.wrap_socket(raw, server_side=True) as tls:
                        tls.settimeout(2)
                        received.append(tls.recv(4096))
                        if response and received[-1]:
                            tls.sendall(response)
                except (OSError, ssl.SSLError) as exc:
                    errors.append(exc)

            thread = threading.Thread(target=server, daemon=True)
            thread.start()
            try:
                with patch("webos.transport.PORT", port):
                    yield received
            finally:
                thread.join(6)
                self.assertFalse(thread.is_alive())
                self.assertFalse(errors, errors)

    def test_capture_is_unverified_and_sends_no_http(self):
        from webos.transport import capture_certificate

        with self.https_fixture() as received:
            result = capture_certificate(LOOPBACK)
        self.assertEqual(received, [b""])
        self.assertEqual(result, {"sha256": self.pin.hex(), "status": "observed_unverified",
                                  "leaf_class": "uniqueness_unknown"})

    def test_bad_certificate_is_rejected_before_upgrade_or_ssap(self):
        with self.https_fixture() as received:
            with self.assertRaisesRegex(TransportFailure, "^identity_mismatch$"):
                with open_ssap(LOOPBACK, b"\x00" * 32):
                    self.fail("pin mismatch must prevent the session")
        self.assertEqual(received, [b""])

    def test_redirect_does_not_open_another_connection(self):
        redirect = (
            b"HTTP/1.1 302 Found\r\n"
            b"Location: wss://127.0.0.1:9/\r\n"
            b"Content-Length: 0\r\n\r\n"
        )
        with self.https_fixture(redirect) as received:
            # This is the library's direct TCP path for any redirected URI.
            with patch("socket.create_connection") as redirected:
                with self.assertRaisesRegex(TransportFailure, "^connection_failed$"):
                    with open_ssap(LOOPBACK, self.pin):
                        self.fail("redirect must prevent the session")
                redirected.assert_not_called()
        self.assertTrue(received[0].startswith(b"GET / HTTP/1.1"))

    def test_verified_connection_transmits_only_the_two_read_messages(self):
        from websockets.sync.server import serve

        messages = []

        def handler(ws):
            messages.append(json.loads(ws.recv(timeout=4)))
            ws.send('{"type":"hello","id":"hello","payload":{"deviceOSReleaseVersion":"11.2.0"}}')
            messages.append(json.loads(ws.recv(timeout=4)))
            ws.send('{"type":"response","id":"get_sys_info","payload":{"returnValue":true,"modelName":"OLED48C43LA"}}')
            # The next event is disconnect, not another application message.
            messages.extend(ws)

        with serve(handler, "127.0.0.1", 0, ssl=self.ssl, close_timeout=1) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with patch("webos.transport.PORT", server.socket.getsockname()[1]):
                    with open_ssap(LOOPBACK, self.pin) as exchange:
                        observations, queries = collect(exchange, lambda _: None)
            finally:
                server.shutdown()
                thread.join(4)
            self.assertEqual([query["status"] for query in queries], ["answered", "answered"])
            self.assertEqual([row.value for row in observations], [True, "11.2.0", "OLED48C43LA", True])
        self.assertEqual(messages, [
            {"type": "hello", "id": "hello", "payload": {}},
            {"type": "request", "id": "get_sys_info", "uri": "ssap://system/getSystemInfo", "payload": {}},
        ])
