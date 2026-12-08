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

from .inventory import InvalidInput, MAX_JSON_BYTES
from .ssap import REPLY_TIMEOUT

PORT = 3001
CONNECT_TIMEOUT = 4
PRIVATE_NETWORKS = tuple(ipaddress.IPv4Network(cidr)
                         for cidr in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
WEBSOCKETS_VERSION = "17.4"


class TransportFailure(Exception):
    """Fixed status, without a network address or raw exception."""


def live_parameters(host, fingerprint, confirmed):
    if not confirmed:
        raise InvalidInput("Reale Abfragen erfordern eine gesonderte Freigabe und --confirm-live.")
    try:
        address = ipaddress.IPv4Address(host)
    except ipaddress.AddressValueError:
        raise InvalidInput("Erforderlich ist eine private numerische IPv4-Adresse.") from None
    if not any(address in network for network in PRIVATE_NETWORKS):
        raise InvalidInput("Erforderlich ist eine private numerische IPv4-Adresse.")
    if not re.fullmatch(r"[a-fA-F0-9]{64}", fingerprint):
        raise InvalidInput("Erforderlich ist der vorab verifizierte SHA-256-Zertifikatsfingerabdruck.")
    return address, bytes.fromhex(fingerprint)


def has_pinned_transport():
    try:
        return version("websockets") == WEBSOCKETS_VERSION
    except PackageNotFoundError:
        return False


@contextmanager
def open_ssap(address, fingerprint):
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

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    # Name/CA verification is replaced by the externally verified exact leaf pin.
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    logger = logging.Logger("cytv.webos.transport")
    logger.addHandler(logging.NullHandler())

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as raw:
            raw.settimeout(CONNECT_TIMEOUT)
            raw.connect((str(address), PORT))
            # Supplying an already connected socket also prevents library redirects.
            with connect(f"wss://{address}:{PORT}/", sock=raw, ssl=context,
                         proxy=None, compression=None, ping_interval=None, max_queue=4,
                         max_size=MAX_JSON_BYTES, open_timeout=CONNECT_TIMEOUT, close_timeout=1,
                         user_agent_header=None, logger=logger,
                         create_connection=PinnedConnection) as connection:
                def exchange(message):
                    try:
                        connection.send(message)
                        return connection.recv(timeout=REPLY_TIMEOUT)
                    except ConnectionClosed:
                        raise OSError("closed") from None

                yield exchange
    except TimeoutError:
        raise TransportFailure("connection_timeout") from None
    except (OSError, ValueError, WebSocketException):
        raise TransportFailure("connection_failed") from None
