"""Run with python -m webos. JSON goes to stdout and progress to stderr."""

import argparse
import json
import os
import select
import stat
import sys
from contextlib import ExitStack

from .inventory import MAX_JSON_BYTES, InvalidInput, Observation, make_report, manual_observations, parse_json
from .paired import PAIRING_TIMEOUT, collect_paired
from .ssap import collect
from .transport import TransportFailure, approved_address, capture_certificate, live_parameters, open_ssap

MESSAGES = {
    "hello": "SSAP: Geräteversion abfragen.",
    "get_sys_info": "SSAP: Modellkennung abfragen.",
    "connection_timeout": "Zeitlimit für die Verbindung erreicht.",
    "connection_failed": "Keine TLS-WebSocket-Verbindung zum angegebenen Ziel.",
    "certificate_missing": "Der TLS-Endpunkt hat kein Blattzertifikat geliefert.",
    "identity_mismatch": "TLS-Fingerabdruck stimmt nicht überein. Sitzung abgebrochen.",
    "dependency_missing_or_unpinned": "Für SSAP fehlt die geprüfte Transportversion. Siehe Anleitung.",
}


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's default errors can echo inputs like host addresses.
        self.exit(2, "Ungültige Argumente. Hilfe: python -m webos --help\n")


def parser():
    cli = SafeParser(prog="python -m webos", description="Lokale LG-webOS-Diagnose mit separater Freigabe für optionale Paarung.",
                     allow_abbrev=False)
    modes = cli.add_subparsers(dest="mode", required=True)
    manual = modes.add_parser("manual", help="Sichtbare, manuell erfasste Werte aus JSON übernehmen.",
                              allow_abbrev=False)
    manual.add_argument("file", metavar="DATEI")
    modes.add_parser("simulate", help="Synthetischen Beispielbericht ohne Netzwerk erzeugen.",
                     allow_abbrev=False)
    capture = modes.add_parser("certificate", help="Blattzertifikat beobachten, ohne Vertrauen zu übernehmen.",
                               allow_abbrev=False)
    capture.add_argument("--host", required=True, metavar="PRIVATE_IPV4")
    capture.add_argument("--confirm-live", action="store_true")
    for mode in ("ssap", "paired"):
        live = modes.add_parser(mode, help="SSAP-Lesen mit expliziter Freigabe.", allow_abbrev=False)
        live.add_argument("--host", required=True, metavar="PRIVATE_IPV4")
        live.add_argument("--fingerprint", required=True, metavar="SHA256_HEX")
        live.add_argument("--confirm-live", action="store_true", help="Gesonderte Freigabe bestätigen.")
        live.add_argument("--manual", metavar="DATEI", help="Zusätzliche sichtbare Menüdaten.")
        live.add_argument("--model", metavar="MODELL")
        live.add_argument("--firmware", metavar="VERSION")
        live.add_argument("--market", metavar="LAND")
        live.add_argument("--marketing", metavar="JAHR")
        live.add_argument("--detail", metavar="NEUE_DATEI", help="Privaten Detailbericht anlegen.")
        if mode == "paired":
            live.add_argument("--confirm-pairing", action="store_true")
            live.add_argument("--confirm-controlled-path", action="store_true")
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


def confirm_tv_dialog(terminal):
    reader, writer = terminal
    writer.write("Nur wenn am richtigen physischen TV die neue Anfrage sichtbar war und dort "
                 "bestätigt wurde: JA eingeben und Enter drücken. Sonst Enter oder Strg+C.\n")
    writer.flush()
    ready, _, _ = select.select([reader], [], [], PAIRING_TIMEOUT)
    return bool(ready and reader.readline(16).strip() == "JA")


def live_report(args, address, pin, observations, detail, terminal):
    progress("SSAP: TLS-Verbindung mit festem Fingerabdruck prüfen.")
    queries = []
    try:
        with open_ssap(address, pin, expanded=(args.mode == "paired")) as exchange:
            remote, queries = collect(exchange, progress, detail=detail)
            observations.extend(remote)
            if args.mode == "paired":
                preflight = make_report(args.mode, observations, queries=queries)
                if (len(queries) != 2 or any(query["status"] != "answered" for query in queries)
                        or "model" in preflight["conflicts"]
                        or not any(row.field == "model" and row.source == "ssap" and row.status == "observed"
                                   for row in remote)):
                    preflight["session"] = "pairing_preflight_failed"
                    return preflight, 1
                progress("SSAP: Eine Registrierung mit ausschließlich lesenden Rechten anfragen.")
                status, extra, history, private = collect_paired(exchange, lambda: confirm_tv_dialog(terminal))
                observations.extend(extra)
                queries.extend(history)
                detail.update(private)
                if status != "registered":
                    progress(f"SSAP: Paarung abgebrochen ({status}).")
                    return make_report(args.mode, observations, queries=queries, session=status), 1
    except TransportFailure as error:
        status = error.args[0]
        progress(status)
        observations.append(Observation("ssap_interface", "ssap", "tls_websocket", status))
        return make_report(args.mode, observations, session=status), 1

    report = make_report(args.mode, observations, queries=queries, session="completed")
    if report["conflicts"] or report["warnings"] or any(row.status != "observed" for row in observations):
        report["session"] = "partial"
        progress("SSAP: Die Sitzung lieferte Teilergebnisse oder widersprüchliche Werte. Details stehen im Bericht.")
        return report, 1
    return report, 0


def run_live(args):
    address, pin = live_parameters(args.host, args.fingerprint, args.confirm_live)
    observations = load_manual(args.manual)
    observations.extend(manual_observations({"model": args.model, "firmware": args.firmware,
                                              "market": args.market, "webos_marketing": args.marketing}))
    detail = {}
    with ExitStack() as stack:
        terminal = None
        if args.mode == "paired":
            if not args.confirm_pairing or not args.confirm_controlled_path:
                raise InvalidInput("Paarung erfordert --confirm-pairing und --confirm-controlled-path.")
            try:
                reader = stack.enter_context(open("/dev/tty", encoding="utf-8", errors="replace"))
                writer = stack.enter_context(open("/dev/tty", "w", encoding="utf-8"))
                terminal = reader, writer
            except OSError:
                raise InvalidInput("Paarung erfordert ein interaktives Terminal.") from None
        output = None
        if args.detail:
            try:
                output = stack.enter_context(open(
                    args.detail, "x", encoding="utf-8",
                    opener=lambda path, flags: os.open(path, flags, 0o600)))
            except OSError:
                raise InvalidInput("Privater Bericht braucht einen freien lokalen Dateipfad.") from None
        report, code = live_report(args, address, pin, observations, detail, terminal)
        if output:
            try:
                json.dump({"report": report, "local_detail": detail}, output, ensure_ascii=False, indent=2)
                output.write("\n")
                output.flush()
            except OSError:
                progress("Der private Detailbericht konnte nicht vollständig gespeichert werden.")
                return report, 1
        return report, code


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.mode in ("ssap", "paired"):
            report, code = run_live(args)
        elif args.mode == "certificate":
            address = approved_address(args.host, args.confirm_live)
            try:
                report, code = capture_certificate(address), 0
            except TransportFailure as error:
                progress(error.args[0])
                return 1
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
    except KeyboardInterrupt:
        progress("Sitzung abgebrochen.")
        return 130

    json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return code


if __name__ == "__main__":
    sys.exit(main())
