"""Run with python -m webos. JSON goes to stdout and progress to stderr."""

import argparse
import json
import os
import stat
import sys

from .inventory import MAX_JSON_BYTES, InvalidInput, Observation, make_report, manual_observations, parse_json
from .ssap import collect
from .transport import TransportFailure, live_parameters, open_ssap

MESSAGES = {
    "hello": "SSAP: Geräteversion abfragen.",
    "get_sys_info": "SSAP: Modellkennung abfragen.",
    "connection_timeout": "Zeitlimit für die Verbindung erreicht.",
    "connection_failed": "Keine TLS-WebSocket-Verbindung zum angegebenen Ziel.",
    "identity_mismatch": "TLS-Fingerabdruck stimmt nicht überein. Sitzung abgebrochen.",
    "dependency_missing_or_unpinned": "Für SSAP fehlt die geprüfte Transportversion. Siehe Anleitung.",
}


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's default errors can echo inputs like host addresses.
        self.exit(2, "Ungültige Argumente. Hilfe: python -m webos --help\n")


def parser():
    cli = SafeParser(prog="python -m webos", description="Lokale LG-webOS-Diagnose ohne Registrierung oder Geräteänderungen.",
                     allow_abbrev=False)
    modes = cli.add_subparsers(dest="mode", required=True)
    manual = modes.add_parser("manual", help="Sichtbare, manuell erfasste Werte aus JSON übernehmen.",
                              allow_abbrev=False)
    manual.add_argument("file", metavar="DATEI")
    modes.add_parser("simulate", help="Synthetischen Beispielbericht ohne Netzwerk erzeugen.",
                     allow_abbrev=False)
    ssap = modes.add_parser("ssap", help="Einmalige Live-Lesesitzung nach separater Freigabe.",
                            allow_abbrev=False)
    ssap.add_argument("--host", required=True, metavar="PRIVATE_IPV4")
    ssap.add_argument("--fingerprint", required=True, metavar="SHA256_HEX")
    ssap.add_argument("--confirm-live", action="store_true", help="Gesonderte Freigabe bestätigen.")
    ssap.add_argument("--manual", metavar="DATEI", help="Zusätzliche sichtbare Menüdaten.")
    return cli


def progress(message):
    print(MESSAGES.get(message, message), file=sys.stderr)


def load_manual(path):
    if path is None:
        return []
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise InvalidInput("Manuelle Eingaben müssen in einer regulären Datei liegen.")
            return manual_observations(parse_json(stream.read(MAX_JSON_BYTES + 1)))
    except OSError:
        raise InvalidInput("Manuelle Eingabedatei konnte nicht gelesen werden.") from None


def simulate():
    responses = {
        "hello": {"type": "hello", "payload": {"deviceOSReleaseVersion": "11.2.0"}},
        "get_sys_info": {"type": "response", "id": "get_sys_info",
                         "payload": {"returnValue": True, "modelName": "OLED48C43LA.AEU"}},
    }

    def exchange(message):
        return json.dumps(responses[json.loads(message)["id"]])

    observations, queries = collect(exchange, progress, source="simulation")
    menu = manual_observations({
        "firmware": "43.21.96", "webos_marketing": "26", "visible_app_count": 12,
        "hdmi_ports": [1, 2, 3, 4], "live_plus": False,
    }, source="simulation")
    return make_report("simulation", menu + observations, queries=queries, session="completed")


def run_live(args):
    address, pin = live_parameters(args.host, args.fingerprint, args.confirm_live)
    observations = load_manual(args.manual)
    progress("SSAP: TLS-Verbindung mit festem Fingerabdruck prüfen.")
    queries = []
    try:
        with open_ssap(address, pin) as exchange:
            remote, queries = collect(exchange, progress)
    except TransportFailure as error:
        status = error.args[0]
        progress(status)
        observations.append(Observation("ssap_interface", "ssap", "tls_websocket", status))
        return make_report("ssap", observations, session=status), 1

    report = make_report("ssap", observations + remote, queries=queries, session="completed")
    if report["conflicts"] or any(row.status != "observed" for row in observations + remote):
        report["session"] = "partial"
        progress("SSAP: Die Sitzung lieferte Teilergebnisse oder widersprüchliche Werte. Details stehen im Bericht.")
        return report, 1
    return report, 0


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.mode == "ssap":
            report, code = run_live(args)
        elif args.mode == "manual":
            progress("Lokale Eingabedatei prüfen.")
            report, code = make_report("manual", load_manual(args.file)), 0
            if any(row["status"] == "invalid" for row in report["observations"]):
                progress("Einige Werte entsprechen nicht dem vorgesehenen Format. Details stehen im Bericht.")
                code = 1
        else:
            progress("Synthetische Daten auswerten. Kein Netzwerkzugriff.")
            report, code = simulate(), 0
    except InvalidInput as error:
        progress(str(error))
        return 2

    json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return code


if __name__ == "__main__":
    sys.exit(main())
