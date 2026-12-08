# Phase 2 · Read-only-Diagnose bis zur Zwischenabnahme

Das Werkzeug erzeugt einen lokal weitergebbaren JSON-Bericht aus sichtbaren Menüdaten und optional einer einmaligen SSAP-Sitzung vor der Registrierung. Es ist auf den LG OLED48C43LA mit angegebener Firmware 43.21.96 ausgerichtet. Die Firmware, der Modellstatus und die Ergebnisse der beiden SSAP-Nachrichten sind am Zielgerät ungeprüft. Der [Beispielbericht](../webos/example-report.json) enthält ausschließlich synthetische Daten.

## Lokal auf CachyOS ausführen

Im ausgecheckten Projektverzeichnis genügt Python ab 3.11 für die Offline-Modi. Dafür sind keine Python-Pakete und keine Netzverbindung erforderlich. Die Befehle gehen von einer lokalen Kopie des geprüften Commits aus.

```sh
python3 --version
python3 -m webos --help
python3 -m webos simulate
```

Der Modus `manual` liest eine lokale JSON-Datei. Trage nur tatsächlich abgelesene Werte ein und lasse unbekannte oder unklare Felder weg. Keine Screenshots, Rohantworten, DevMode-Profile, Schlüssel, App-Namen oder Inventarlisten in die Eingabedatei übernehmen. Ein Beispiel für das **Format**, mit Modell und Firmware aus dem Auftrag:

```json
{
  "model": "OLED48C43LA",
  "firmware": "43.21.96"
}
```

Dateien unter einem privaten lokalen Ordner außerhalb des Checkouts ablegen. Die CLI schreibt den Bericht nach stdout, Fortschritt und Fehler nach stderr. Vor einer Umleitung in eine neue Datei die Zugriffsrechte einschränken und vor dem Weitergeben den JSON-Bericht durchsehen.

```sh
umask 077
python3 -m webos manual "$HOME/webos-menu.json" > "$HOME/webos-report.json"
```

## SSAP vorbereiten, ohne einen TV zu verbinden

Der optionale Transport benötigt CPython mit TLS und das in [requirements-ssap.txt](../webos/requirements-ssap.txt) gepinnte Universal-Wheel. Zur Vorbereitung kann man es auf einem Rechner mit Internetzugang beziehen und `wheelhouse/` als lokale Eingabe auf den Verwaltungsrechner kopieren. Die eigentliche Installation aus dem Wheelhouse und das Diagnosewerkzeug nutzen kein Internet. Lege venv und Wheelhouse außerhalb des Git-Checkouts an. Die Beispiele verwenden dafür ein lokales Verzeichnis unter dem Benutzerkonto.

```sh
python3 -m venv "$HOME/webos-diagnose-venv"
"$HOME/webos-diagnose-venv/bin/python" -m pip --disable-pip-version-check download \
  --only-binary=:all: --platform any --no-deps --require-hashes \
  -r webos/requirements-ssap.txt -d "$HOME/webos-wheelhouse"
"$HOME/webos-diagnose-venv/bin/python" -m pip --disable-pip-version-check install \
  --no-index --find-links "$HOME/webos-wheelhouse" --only-binary=:all: --no-deps --require-hashes \
  -r webos/requirements-ssap.txt
```

**Eine reale Ausführung braucht eine gesonderte Freigabe.** Nach der Freigabe muss das Gerät über die vorhandene lokale Segmentierung erreichbar sein und TLS-WebSocket auf Port 3001 bereits anbieten. Benötigt werden die bekannte private, numerische IPv4-Adresse und der vorab über einen unabhängigen, vertrauenswürdigen Weg bestätigte SHA-256-Fingerabdruck des TLS-Blattzertifikats (64 Hex-Zeichen, ohne Doppelpunkte). Ein Fingerabdruck aus einem erstmals gesehenen, unbestätigten Zertifikat reicht nicht. Fehlt der geprüfte Fingerabdruck oder ist die vorhandene Route nicht nutzbar, bleibt die manuelle Diagnose möglich. Es gibt keinen Lernmodus für unbekannte Zertifikate, keine Änderung der TV-Netzwerkfreigaben und keinen Klartextpfad.

Aufruf **erst nach dieser Freigabe**, mit lokal gesetzten Platzhalterwerten. `--manual DATEI` ist optional und mischt abgelesene Werte in denselben Bericht ein.

```sh
umask 077
"$HOME/webos-diagnose-venv/bin/python" -m webos ssap --confirm-live \
  --host "$TV_PRIVATE_IPV4" --fingerprint "$TV_VERIFIED_CERT_SHA256" \
  --manual "$HOME/webos-menu.json" > "$HOME/webos-report.json"
```

Exit 0 bedeutet, dass die gewählte Sitzung im vorgesehenen Rahmen abgeschlossen wurde. Ausgeschlossene Felder können trotzdem unbekannt sein. Exit 1 liefert JSON mit unvollständiger Sitzung, widersprüchlichen Werten oder ungültigen Feldwerten. Exit 2 steht für fehlerhafte Eingaben oder fehlende Bestätigung und liefert kein JSON. Prüfe bei Exit 1 den Bericht und die Fortschrittsmeldungen. Programm und Bericht senden Adressen und Fingerabdruck nicht als Projekttelemetrie. Werte können dennoch im aufrufenden Prozess oder in der lokalen Shell-Umgebung sichtbar sein.

## Vollständige Liste der Geräteabfragen

| Reihenfolge | Nachricht | Lesebegründung und Ausgabe | Rechte, Grenzen und mögliche Nebenwirkungen |
| --- | --- | --- | --- |
| 1 | `{"type":"hello","id":"hello","payload":{}}` | SSAP-Informationsaustausch vor Registrierung. Der Bericht übernimmt ausschließlich das validierte Feld `deviceOSReleaseVersion` als `webos_release`. | Vorregistrierung, kein Schlüssel oder Manifest. Fehlender Wert bleibt unbekannt. Die Nachricht kann transport-/firmwareseitig abgelehnt werden. |
| 2 | `{"type":"request","id":"get_sys_info","uri":"ssap://system/getSystemInfo","payload":{}}` | Die Referenz verwendet diese Anfrage vor der Registrierung zur Abfrage der Systeminformation. Der Bericht übernimmt ausschließlich das validierte Feld `modelName` und die aus dieser konkreten Antwort ableitbare Leseberechtigung. | Nur nach einer gültigen Hello-Antwort. 401/403 wird als verweigert und 404 als nicht verfügbar ausgegeben. Kein erneuter Versuch mit anderen Rechten. |

Die Quellcode-Evidenz folgt dem bereits geprüften aiowebostv-Stand. Sie zeigt die Nachrichten vor Registrierung und begründet ihren Lesezweck. Die Implementierung übernimmt weder dessen Standardverbindung noch die Registrierungs-, Eingabe- und Abonnementpfade. Auf dem Ziel-TV können Antworten und Rechte abweichen. [Referenzcode](https://github.com/home-assistant-libs/aiowebostv/blob/ee4848437bab166e954fbb2e71c98b6eeb8d2807/aiowebostv/webos_client.py) · [Endpunktliste](https://github.com/home-assistant-libs/aiowebostv/blob/ee4848437bab166e954fbb2e71c98b6eeb8d2807/aiowebostv/endpoints.py)

TCP/TLS, der WebSocket-Upgrade und reguläre WebSocket-Kontrollframes gehören zum Transport. Ein TV kann eine Verbindung in flüchtigem Sitzungszustand oder in Herstellerprotokollen erfassen. Auswirkungen auf Schlafzustand oder UI sind am Zielgerät unbekannt. Die Sitzung kann deshalb für die spätere Geräteprüfung beobachtet werden. Die CLI sendet keine Registrierung, Key-Aktion, Wake-Anfrage, Einstellungen, Installation oder Abonnements. Sie begrenzt sich auf ein Ziel und zwei fest codierte Nachrichten, schließt bei Fehler und ignoriert vom TV gelieferte URLs. Der exakte Zertifikatspin wird spätestens vor dem HTTP-Upgrade verglichen. Er ersetzt hier CA- und Hostnamensprüfung und setzt einen unabhängig bestätigten Fingerabdruck voraus. Wechsel, TCP-/TLS-Fehler, HTTP-Weiterleitung und Protokollabweichungen führen zum Abbruch. Es gibt keine automatische Weiterleitung, DNS-Suche, Proxy-Nutzung, Reconnect-Schleife oder Rückstufung auf Port 3000.

## Was die Zugangswege voraussichtlich liefern

| Diagnosebereich | Ohne Root im Modell dieser Zwischenabnahme | Weitere mögliche Zugänge und Grenzen |
| --- | --- | --- |
| Modell, Plattform, Firmware, webOS, SDK/Build | Sichtbare Werte manuell. SSAP vor Registrierung kann Modell und OS-Release liefern. Release, Marketingversion, Firmware, Build und SDK bleiben getrennte Felder. | Offizielle DevMode-Geräteinfo ist eine spätere Option für Modell, SDK und Firmware. Ein OS-Release ersetzt keine Firmware-Abfrage. Board nur bei tatsächlich vorliegender, passender Plattformbezeichnung. |
| Schnittstellen und Berechtigungen | Bericht vermerkt den nachgewiesenen TLS-WebSocket und Ergebnis der konkreten Systemabfrage. | Ein Dienstinventar, weitere SSAP-Rechte oder DevMode-Verfügbarkeit lassen sich daraus nicht ableiten. Kein Scannen und keine Rechteprüfung durch versuchte Schreibzugriffe. |
| Installierte Apps, System-Apps, Startpunkte | Optional nur die Anzahl der sichtbar gezählten Apps eingeben, keine Namen oder IDs. Die Sichtliste kann unvollständig sein. | Referenzcode kennt SSAP-Methoden für Startpunkte und App-Listen im gepaarten Betrieb. Erst in einer gesondert geprüften und freigegebenen Sitzung bewerten. DevMode kann nur Dev-Apps sehen. Ein vollständiges System-App-Inventar ist nicht zugesichert. |
| Systemdienste, Prozesse und Abhängigkeiten | Unbekannt im Bericht. Eine fehlende Liste beweist keine Abwesenheit. | Weitergehende, bereits autorisierte Rechte können ausgewählte Laufzeitdaten zugänglich machen. Abhängigkeiten erfordern zudem getrennte Evidenz und Interpretation. |
| CPU, RAM, Speicherdruck und Datenspeicher | Sichtbare App-Speicherangaben optional manuell in MiB. Systempartitionen und Messwerte für CPU/RAM/Druck bleiben unbekannt. | Weitergehende Rechte und einzeln geprüfte Zählerquellen wären nötig. App-Speicher ist kein RAM- oder Partitionsmesswert. |
| Autostart, Preloading, ZRAM und Swap | Unbekannt. Sichtbare Komfortschalter beweisen keinen Dienst- oder Kernelzustand. | Erst mit belegter Lesequelle und geeigneter Berechtigung auswertbar. Der offizielle Entwicklermodus belegt keinen vollständigen Zugriff. |
| Datenschutz, Werbung, AI und Komfort | Sichtbare Schalter für Live Plus, Anzeigenpersonalisierung, Home-Promotion, AI-Empfehlungen, Spracherkennung und Quick Start+ können als boolesche Werte erfasst werden. | Kein generischer SSAP-Zugriff auf Einstellungen in dieser Zwischenabnahme. Regionale Menüs unterscheiden sich. Keine Einwilligungs- oder Konto-IDs erfassen. |
| HDMI und Fernbedienung | Nummern sichtbarer HDMI-Ports sowie Sichtbarkeit von Quick Access und Partner-Tastenzuordnung. | Eine gelistete Option belegt keine Steuerbarkeit, Umbelegung oder Unterdrückung einer Installationsaufforderung. Der gepaarte SSAP-Input-Pfad liegt außerhalb dieses Werkzeugs. |
| Vorhandene lokale Nutzungsstatistik | Optional angeben, ob eine solche Anzeige sichtbar ist. Inhalt und Historie bleiben ausgeschlossen. | Es gibt keinen belegten öffentlichen Leseweg zur vollständigen lokalen Nutzungsstatistik. Zusätzliche Quellen erst nach Datenschutz- und Berechtigungsprüfung bewerten. |

Zur Abgrenzung der Allowlist sind `api/getServiceList`, `com.webos.service.update/getCurrentSWInformation`, `com.webos.applicationManager/listApps`, `com.webos.applicationManager/listLaunchPoints` und `tv/getExternalInputList` bekannte SSAP-Leseendpunkte. Die eingesehenen Referenzen belegen sie für Clients mit einem Sitzungs- oder Rechtekontext, der hier nicht eingerichtet wird. Eine SSAP-Dienstliste wäre auch kein Prozessinventar. Im Entwicklermodus sind `ares-device --system-info` und `ares-install --listfull` mögliche lesende Pfade nach eigener Prüfung einer vorhandenen DevMode-Verbindung. Das Diagnosewerkzeug führt keine dieser Abfragen oder Befehle aus. [SSAP-Referenz](https://github.com/home-assistant-libs/aiowebostv/blob/ee4848437bab166e954fbb2e71c98b6eeb8d2807/aiowebostv/endpoints.py) · [DevMode-Referenz](https://github.com/SamuelSHernandez/cleanyourtv-webOS/blob/4be30bddd3429258aac9f755581242f05cde43eb/webos/cytv_webos/ares.py)

Für manuelle Eingaben sind die Schlüssel in [inventory.py](../webos/inventory.py) maßgeblich. Boolesche Werte sind JSON-`true` und `false`. `hdmi_ports` ist eine Liste physischer Portnummern. Zahlen für den App-Speicher nur übernehmen, wenn die Anzeige eindeutig ist. Ein fehlender oder abgewiesener Wert wird ohne `value` berichtet. Ein beobachtetes `false`, eine leere Liste und die Zahl `0` behalten ihren Wert. Der Bericht filtert auf öffentliche Modellbezeichnung ohne Suffix, enge Versions- und Plattformformate, Zahlen und Checkboxen. Die Rohantwort wird im Speicher gefiltert. UUID, Seriennummer, MAC/IP, Geräte-/Netzwerknamen, Tokens, App-Namen und Nutzungshistorie erscheinen weder im Bericht noch in den Fortschrittsmeldungen. Modell, Firmware und die Kombination aus manuellen Angaben können dennoch Rückschlüsse auf eine kleine Gerätepopulation erlauben. Die Angabe des Tages erfolgt in UTC ohne Uhrzeit. Der Nutzer entscheidet über eine freiwillige Weitergabe.

## Quell- und Testnachweise

Der gemeinsame [Inventarkern](../webos/inventory.py) verarbeitet manuelle, synthetische und echte Beobachtungen. [Profile](../webos/profiles.py) sind separat hinterlegte Kandidaten mit exaktem Modell-/Firmware-Schlüssel und Fähigkeitsstatus. Der Bericht führt Konflikte zwischen Quellen auf. Ein Profiltreffer dient als Referenz für die Analyse und gibt keine Gerätefunktion zum Schreiben frei. B4, C4, G4 und M4 können mit getrennt geprüften Profilen ergänzt werden. Ein zukünftiger Import freiwillig bereitgestellter Berichte braucht eine eigene Schema- und Datenschutzprüfung. Der aktuelle Modus `manual` ist ausschließlich für die sichtbaren Beobachtungsfelder ausgelegt.

Die optionale Python-Bibliothek ist [websockets 17.4](https://github.com/python-websockets/websockets/releases/tag/17.4), BSD-3-Clause, Quell-Tag bei `625a59ed613ac60e60d577dd64b8641d59ecb2b1`. Das Universal-Wheel stammt von [PyPI](https://pypi.org/project/websockets/17.4/) und ist mit dem dort veröffentlichten SHA-256 gepinnt. Es gibt keine transitiven Laufzeitpakete für den verwendeten Direktmodus. Der Quellstand des synchronen Clients und die Stelle der Pinprüfung wurden geprüft. Die öffentliche GitHub-Advisory-Abfrage für diese Version lieferte zum Prüfzeitpunkt keine Treffer. Diese punktuelle Prüfung sagt nichts über unbekannte Schwachstellen. Im Kern werden nur Module der Python-Standardbibliothek verwendet.

```sh
python3 -m unittest discover -s webos/tests -v
"$HOME/webos-diagnose-venv/bin/python" -m unittest discover -s webos/tests -v
```

Die TLS-Tests erfordern das geprüfte optionale Wheel und das lokale Programm `openssl`. Sie erzeugen kurzlebige Testzertifikate und verwenden ausschließlich Loopback. Getestet werden u. a. Identitätswechsel vor dem Upgrade, Weiterleitungen, exakte Nachrichten, Formfehler und Größenlimits, Verweigerung, Timeouts und Redaktion. Die synthetischen Testprofile bilden Antworten der 9er-, 10er- und 11er-Releasefamilien ab. Das ist keine Prüfung dieser WebOS-Versionen auf Hardware. Die reale Diagnose und die anschließende Präzisierung der Matrix bleiben hinter dem Zwischenabnahmepunkt.
