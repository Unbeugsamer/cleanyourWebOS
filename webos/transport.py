"""Single authenticated connection to the explicitly supplied private TV address."""

import hashlib
import hmac
import ipaddress
import logging
import re
import socket
import ssl
from contextlib import contextmanager
from importlib.metadata import PackageNotFoundError, version

from .inventory import MAX_JSON_BYTES, MAX_PAIRED_JSON_BYTES, InvalidInput
from .ssap import REPLY_TIMEOUT

PORT = 3001
CONNECT_TIMEOUT = 4
PRIVATE_NETWORKS = tuple(ipaddress.IPv4Network(cidr)
                         for cidr in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
WEBSOCKETS_VERSION = "17.4"
# Public fingerprint reported by lgtv2. Classification only, never a trust anchor.
KNOWN_SHARED_LEAF = "11c5b1c5907750abb9da2a6665ccce2bb288a583f45a3339e71f87bf2f808552"


class TransportFailure(Exception):
    """Fixed status, without a network address or raw exception."""


def approved_address(host, confirmed):
    if not confirmed:
        raise InvalidInput("Reale Abfragen erfordern eine gesonderte Freigabe und --confirm-live.")
    try:
        address = ipaddress.IPv4Address(host)
    except ipaddress.AddressValueError:
        raise InvalidInput("Erforderlich ist eine private numerische IPv4-Adresse.") from None
    if not any(address in network for network in PRIVATE_NETWORKS):
        raise InvalidInput("Erforderlich ist eine private numerische IPv4-Adresse.")
    return address


def live_parameters(host, fingerprint, confirmed):
    address = approved_address(host, confirmed)
    if not re.fullmatch(r"[a-fA-F0-9]{64}", fingerprint):
        raise InvalidInput("Erforderlich ist der vorab verifizierte SHA-256-Zertifikatsfingerabdruck.")
    return address, bytes.fromhex(fingerprint)


def has_pinned_transport():
    try:
        return version("websockets") == WEBSOCKETS_VERSION
    except PackageNotFoundError:
        return False


def tls_context():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    # Capture makes no authentication claim. SSAP verifies the exact leaf before HTTP.
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


@contextmanager
def direct_tcp(address):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as raw:
        raw.settimeout(CONNECT_TIMEOUT)
        raw.connect((str(address), PORT))
        yield raw


def capture_certificate(address):
    """Observe the leaf via TLS only, then disconnect without upgrading to HTTP."""
    try:
        with direct_tcp(address) as raw, tls_context().wrap_socket(raw) as tls:
            cert = tls.getpeercert(binary_form=True)
            if not cert:
                raise TransportFailure("certificate_missing")
            fingerprint = hashlib.sha256(cert).hexdigest()
    except TimeoutError:
        raise TransportFailure("connection_timeout") from None
    except OSError:
        raise TransportFailure("connection_failed") from None
    return {
        "sha256": fingerprint,
        "status": "observed_unverified",
        "leaf_class": "known_shared" if fingerprint == KNOWN_SHARED_LEAF else "uniqueness_unknown",
    }


@contextmanager
def open_ssap(address, fingerprint, *, expanded=False):
    if not has_pinned_transport():
        raise TransportFailure("dependency_missing_or_unpinned")

    from websockets.exceptions import ConnectionClosed, WebSocketException
    from websockets.sync.client import ClientConnection, connect

    class PinnedConnection(ClientConnection):
        def __init__(self, sock, protocol, **kwargs):
            # The pinned TLS leaf authenticates the peer before the HTTP upgrade.
            cert = sock.getpeercert(binary_form=True)
            if not cert or not hmac.compare_digest(hashlib.sha256(cert).digest(), fingerprint):
                raise TransportFailure("identity_mismatch")
            super().__init__(sock, protocol, **kwargs)

    logger = logging.Logger("cytv.webos.transport")
    logger.addHandler(logging.NullHandler())

    max_size = MAX_PAIRED_JSON_BYTES if expanded else MAX_JSON_BYTES
    try:
        with direct_tcp(address) as raw:
            # Supplying an already connected socket also prevents library redirects.
            with connect(f"wss://{address}:{PORT}/", sock=raw, ssl=tls_context(),
                         proxy=None, compression=None, ping_interval=None, max_queue=4,
                         max_size=max_size, open_timeout=CONNECT_TIMEOUT, close_timeout=1,
                         user_agent_header=None, logger=logger,
                         create_connection=PinnedConnection) as connection:
                def exchange(message, *, timeout=REPLY_TIMEOUT):
                    try:
                        if message is not None:
                            connection.send(message)
                        return connection.recv(timeout=timeout)
                    except ConnectionClosed:
                        raise OSError("closed") from None

                yield exchange
    except TimeoutError:
        raise TransportFailure("connection_timeout") from None
    except (OSError, ValueError, WebSocketException):
        raise TransportFailure("connection_failed") from None
