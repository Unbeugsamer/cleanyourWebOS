# Phase 2 · Erste lokale Diagnose unter CachyOS

Die Offline-Modi, die minimale SSAP-Lesesitzung und die erweiterte Lesesitzung mit sichtbarer Paarung verwenden denselben Berichtskern. Referenzgerät ist der OLED48C43LA mit angegebener Firmware 43.21.96. Die Verfahren wurden mit synthetischen Antworten und lokalem TLS geprüft. **Jede Verbindung mit einem realen TV und jede Paarung warten auf gesonderte Freigabe.**

## 1. Lokal vorbereiten

Im Projektverzeichnis ist Python ab 3.11 erforderlich. Die ersten beiden Befehle arbeiten offline ohne Python-Zusatzpakete. `simulate` kann jederzeit einen synthetischen Bericht erzeugen.

```sh
python3 -m webos --help
python3 -m webos simulate
```

Der optionale WebSocket-Transport nutzt das geprüfte, gepinnte Universal-Wheel. Der Download kann vorab auf einem anderen Rechner erfolgen. Kopiere in diesem Fall das Wheelhouse auf den Linux-PC und installiere dort mit `--no-index`. Auf CachyOS werden Python und die lokale venv auf dem PC gebraucht. Auf dem TV wird kein Programm installiert.

```sh
python3 -m venv "$HOME/webos-diagnose-venv"
"$HOME/webos-diagnose-venv/bin/python" -m pip --disable-pip-version-check download \
  --only-binary=:all: --platform any --no-deps --require-hashes \
  -r webos/requirements-ssap.txt -d "$HOME/webos-wheelhouse"
"$HOME/webos-diagnose-venv/bin/python" -m pip --disable-pip-version-check install \
  --no-index --find-links "$HOME/webos-wheelhouse" --only-binary=:all: --no-deps --require-hashes \
  -r webos/requirements-ssap.txt
```

Offline kann `python3 -m webos manual DATEI` eine lokale JSON-Datei lesen, zum Beispiel `{"model":"OLED48C43LA","firmware":"43.21.96"}`. Für die erste verbundene Analyse genügen die unten gezeigten CLI-Optionen. Es ist keine JSON-Datei erforderlich. Modell und Softwareversion im Originalmenü ablesen. `--marketing` ist die dort bestätigte zweistellige Bezeichnung wie `26`, `--market` ist das bekannte Land wie `DE`. Unbekannte Optionen weglassen.

## 2. Nach Freigabe das Zertifikat beobachten

1. Stelle vor jeder Verbindung physisch fest, welcher Fernseher gemeint ist. Lies seine lokale IPv4-Adresse in den Netzwerkeinstellungen des TVs ab. Nutze nur den bestehenden autorisierten Pfad vom Verwaltungsrechner in das separate TV-Segment. Falls eine vorhandene Zuordnung am Switch oder Gateway von einem Berechtigten lesend eingesehen werden kann, vergleiche Port bzw. Client und Adresse. Eine MAC-Adresse ist ein topologischer Hinweis und kein kryptografischer Identitätsnachweis. Wenn der Pfad fehlt oder sich das Ziel nicht unabhängig vom TLS-Ergebnis zuordnen lässt, verwende den Offline-Modus. Kein Scan, keine Aufhebung der Isolation und keine Änderung am Router.
2. Ermittle den Fingerabdruck mittels TLS zu genau dieser Adresse auf Port 3001. Der Befehl erzeugt nur TLS-Verkehr. Er prüft weder ein Herstellervertrauen noch eine Einzelgeräteidentität und speichert keinen Pin. `observed_unverified` gilt auch bei wiederholt gleichem Ergebnis.

```sh
read -r TV_PRIVATE_IPV4
python3 -m webos certificate --host "$TV_PRIVATE_IPV4" --confirm-live
```

3. Vergleiche `sha256` mit einem bereits unabhängig dokumentierten Blattzertifikat, wenn eines vorliegt. Einen früher unbestätigt übernommenen Wert aus derselben Verbindung dafür nicht verwenden. Falls es keinen unabhängigen Pin gibt, beruht die Zuordnung auf der Kombination aus physischer Prüfung und dem überprüften, kontrollierten Netzwerkpfad. Wenn der Nutzer dieses verbleibende Risiko nach Prüfung ausdrücklich akzeptiert, kann er den gesehenen Fingerabdruck **manuell** für genau diese Sitzung übernehmen. Eine zweite Erfassung über denselben Pfad kann Widersprüche entdecken, ist aber keine unabhängige Bestätigung. Bei fehlender belastbarer Zuordnung keinen Pin verwenden.

### Was die TLS-Prüfung aussagt

| Ebene | Aussage |
| --- | --- |
| Hersteller | Eine gegen unabhängig bezogene Hersteller-Anker vollständig validierte Zertifikatskette könnte eine Ausstellerbindung stützen. Der CN allein und ein vom Peer vorgelegtes Zertifikat mit einem passenden Issuer-Fingerabdruck reichen dafür nicht. Das Werkzeug installiert und verwendet keine LG-CA. |
| Zertifikat | Im Live-Modus muss das Blatt den manuell übergebenen SHA-256-Pin exakt treffen. Der TLS-Handshake belegt Kontrolle des Schlüssels, der zum präsentierten Blatt passt. Ein Pin ersetzt hier CA-, Namens- und Laufzeitprüfung durch exakten Vergleich vor dem HTTP-Upgrade. |
| Individuelles Gerät | Geteilte Schlüssel oder weitergeleiteter Verkehr können dieselbe Prüfung erfüllen. Physische Prüfung, Netzwerkpfad und bei der Paarung der beobachtete Dialog verringern das Risiko einer Verwechslung. Sie ersetzen keine gerätespezifische Attestation. Der Bericht bestätigt daher keine Geräteidentität. |

`lgtv2` dokumentiert dasselbe Blatt `LGE TV SSG` (gleicher Fingerabdruck und öffentlicher Schlüssel) auf einem EU-Gerät von 2018 sowie US- und JP-Modellen von 2022 bzw. 2023. Erfolgreicher TLS-Betrieb mit demselben Blatt spricht für denselben zugehörigen Schlüssel auf diesen Endpunkten. Die Stichprobe belegt weder jede LG-Serie noch einen öffentlich verfügbaren privaten Schlüssel oder den C4/43.21.96. Der Code akzeptiert bei `verifyCert: 'lg'` Treffer des Blatts **oder** eines Zertifikats aus der vom Peer gelieferten Kette. Diese Trefferprüfung ist keine vollständige X.509-Kettenvalidierung und identifiziert keinen einzelnen TV. Der dortige TOFU-Pfad speichert das erste Blatt. Unser `certificate`-Modus meldet den bekannten Blatt-Fingerabdruck nur als `known_shared`; andere Werte als `uniqueness_unknown`. Keiner dieser Werte wird als Vertrauensanker hinterlegt. [lgtv2-Code](https://github.com/hobbyquaker/lgtv2/blob/6b8a25605b2b6158dfb53ff8f19f2cdfe0afdc62/index.js#L36-L48) · [Untersuchungsnotiz mit Stichprobe](https://github.com/hobbyquaker/lgtv2/blob/78494096354355c2b394b51c3cd00eaa57081fd9/ROADMAP.md#L281-L335) · [ConnectSDK: separater Vergleich des zuvor gespeicherten Blatts](https://github.com/ConnectSDK/Connect-SDK-Android-Core/blob/2f7ebbc7eb909321ff41b2c6bcdf6b0881427579/src/com/connectsdk/service/webos/WebOSTVTrustManager.java#L31-L52)

Unabhängige Gegenprobe aus einem veröffentlichten Diagnose-Log von 2023: Die SHA-256-Werte der beiden dort enthaltenen öffentlichen DER-Zertifikate stimmen mit Blatt und Intermediate in `lgtv2` überein. Ein separater Bericht zum OLED65C31LA auf 43.21.71 nennt denselben Blatt-CN und einen Namensfehler. Dieser Bericht enthält keinen Pinvergleich und erlaubt daher keine Aussage über denselben Schlüssel. Das ConnectSDK prüft bei vorhandenem `expectedCert` ebenfalls das exakte Blatt und speichert das zuletzt geprüfte Zertifikat erst im Verlauf der Registrierung. Die geprüften Quellen zeigen keine allgemeine Rotation des Serverzertifikats bei Firmwareupdates. Berichte über Wechsel zu WSS oder geänderte Pairing-Rechte belegen nur diese jeweiligen Änderungen. [Öffentliche Zertifikatsprobe](https://github.com/bendavid/aiopylgtv/issues/65#issuecomment-1763031261) · [C3-Bericht](https://github.com/belikh/ha-lg-webos-tv/issues/13) · [ConnectSDK-Registrierung](https://github.com/ConnectSDK/Connect-SDK-Android-Core/blob/2f7ebbc7eb909321ff41b2c6bcdf6b0881427579/src/com/connectsdk/service/webos/WebOSTVServiceSocketClient.java#L355-L369)


Sind Pin und präsentierter Wert unterschiedlich, endet die Sitzung vor dem HTTP-Upgrade. Nach Firmwareupdate, Reset oder geänderter Netzzuordnung erneut Modell, Adresse und tatsächlichen Pfad prüfen und einen geänderten Pin nur nach erneuter unabhängiger Zuordnung akzeptieren. Ein Update kann auch den unveränderten Pin behalten. Eine neue Versionsnummer belegt keinen Schlüsselwechsel. Eine abgewiesene App-Registrierung mit „blacklisted certificate“ ist zudem kein Befund zum TLS-Blattzertifikat. [lgtv2: separate Registrierungsbehandlung](https://github.com/hobbyquaker/lgtv2/blob/6b8a25605b2b6158dfb53ff8f19f2cdfe0afdc62/index.js#L676-L718)

## 3. Nach Freigabe die minimale Abfrage ausführen

Gib den manuell geprüften Fingerabdruck ein. Die folgenden Referenzwerte aus dem Auftrag nur verwenden, wenn das Originalmenü sie bestätigt. Der öffentliche Bericht geht an stdout, Fortschritt an stderr. Lege neue Berichte außerhalb des Checkouts ab.

```sh
umask 077
read -r TV_VERIFIED_CERT_SHA256
"$HOME/webos-diagnose-venv/bin/python" -m webos ssap --confirm-live \
  --host "$TV_PRIVATE_IPV4" --fingerprint "$TV_VERIFIED_CERT_SHA256" \
  --model OLED48C43LA --firmware 43.21.96 --market DE \
  > "$HOME/webos-minimal.json"
```

Die Sitzung sendet `hello` für `deviceOSReleaseVersion` und danach `ssap://system/getSystemInfo` für `modelName`. Beide haben leere Payloads und sind im Referenzclient vor Registrierung belegt. Ein Fehler oder eine unpassende Antwort stoppt die minimale Abfrage. Weder Firmware noch Marketingversion werden aus dem Modellnamen errechnet. [Referenzcode](https://github.com/home-assistant-libs/aiowebostv/blob/ee4848437bab166e954fbb2e71c98b6eeb8d2807/aiowebostv/webos_client.py)

## 4. Optional und separat freigegeben: sichtbare Paarung

Nur in einem interaktiven Terminal starten, wenn der lokale Netzwerkpfad geprüft und kontrolliert ist. `--confirm-pairing` stimmt einer Registrierungsanfrage zu, `--confirm-controlled-path` bestätigt den separat geprüften Pfad. Nach denselben zwei Vorabfragen müssen beide Antworten gültig sein und die Modellkennung muss vorliegen. Widerspricht das gemeldete Modell einer manuell angegebenen Kennung, wird keine Registrierung gesendet.

```sh
"$HOME/webos-diagnose-venv/bin/python" -m webos paired --confirm-live \
  --confirm-pairing --confirm-controlled-path \
  --host "$TV_PRIVATE_IPV4" --fingerprint "$TV_VERIFIED_CERT_SHA256" \
  --model OLED48C43LA --firmware 43.21.96 --market DE \
  --detail "$HOME/webos-local-detail.json" > "$HOME/webos-development.json"
```

Der Adapter sendet einmal `register` mit unsigned Manifest und `pairingType: PROMPT`, ohne bestehenden Schlüssel und ohne erzwungenes Pairing. Er verlangt eine passende Prompt-Antwort. Bestätige nur eine sichtbar neue Anfrage am physisch überprüften TV. Danach im Terminal innerhalb von 30 Sekunden `JA` eingeben. Bei unerwartetem Dialog, falschem TV oder Zweifeln die Anfrage am TV ablehnen und das Terminal abbrechen. Ein vor dem Prompt gesendetes `registered` führt zum Stopp ohne weitere Abfrage. Falls eine Firmware trotzdem unausgesprochen eine Berechtigung erteilt, kann der Client die TV-seitige Wirkung der bereits gesendeten Registrierung nicht rückgängig machen.

Der TV kann die Autorisierung behalten. Der Client schreibt und druckt den Sitzungsschlüssel nie, verwendet keine vorhandenen Schlüssel und schließt die Sitzung nach den Abfragen. Entferne eine unerwünschte TV-seitige Autorisierung, falls der TV dafür einen Einzeleintrag in der Verwaltung verbundener Geräte oder LG-Connect-Apps anbietet. Menünamen und Einzelfreigabe sind firmwareabhängig. Nur nach eigener Abwägung eine Sammellöschung nutzen, da sie andere Fernbedienungs- oder Smart-Home-Clients betreffen kann. Das Werkzeug führt weder Widerruf noch Sammellöschung aus.

### Vollständige Allowlist nach Paarung

| Festes SSAP-Ziel | Beantragtes Recht / Ausgabe |
| --- | --- |
| `com.webos.service.update/getCurrentSWInformation` | `READ_UPDATE_INFO` als Leseversuch. Nur Firmware aus `major_ver`/`minor_ver`. Kann auch auf aktueller Firmware 401 liefern. |
| `api/getServiceList` | Kein zusätzliches Recht im Manifest. Liefert eine exponierte SSAP-Dienstliste, keine Prozesse oder Systemdienste. |
| `com.webos.applicationManager/listApps` | `READ_INSTALLED_APPS`. Anzahl und gefilterte technische IDs. Kein belastbarer Indikator für System-App-Zugehörigkeit. |
| `com.webos.applicationManager/listLaunchPoints` | `READ_INSTALLED_APPS` als Leseversuch. Anzahl und gefilterte technische IDs. |
| `tv/getExternalInputList` | `READ_INPUT_DEVICE_LIST`. Nur erkannte physische HDMI-Portnummern. |
| `settings/getSystemSettings` | `READ_SETTINGS`. Ausschließlich Kategorie `picture` und Schlüssel `energySaving`. Keine generische Einstellungsabfrage. |

Mit Ausnahme der festen Parameter für die Einstellungsabfrage sind alle Payloads leer. Die Manifest-Rechte sind dokumentierte Kandidaten und keine Zusicherung der Firmware. Abgewiesene Reads werden protokolliert und nicht wiederholt. Protokollfehler, Timeout und Verbindungsfehler beenden die Abfragen. Antworten sind begrenzt auf 16 KiB für Vorabfragen und Registrierung sowie 256 KiB für die gepaarten Reads. Es gibt keine Signaturkopie, Rechteerhöhung, Steuerbefehle, Subscriptions, Wake-Befehle, Sekundärverbindungen oder Klartext-Fallback. Interner Speicher, CPU, RAM, Swap, Prozesslisten und Nutzungsdaten bleiben gesperrt. Die Berechtigung für USB-Speicherlisten wird nicht angefragt und würde keine Ressourcenmessung belegen. [ConnectSDK-Leseaufrufe](https://github.com/ConnectSDK/Connect-SDK-Android-Core/blob/2f7ebbc7eb909321ff41b2c6bcdf6b0881427579/src/com/connectsdk/service/WebOSTVService.java) · [Firmware-Ablehnung am C5](https://github.com/JPersson77/LGTVCompanion/issues/394) · [Fester Einstellungsschlüssel](https://github.com/JPersson77/LGTVCompanion/blob/9c26bb7b188a350b5703b1a278be89e829e02f8f/Common/lg_api_commands.h)

## 5. Berichte prüfen und teilen

Gib nur den bereinigten Bericht aus stdout weiter. Dieser enthält Zählwerte und eine kleine Positivliste öffentlicher LG-Plattform-IDs, keine benutzerinstallierten IDs, App- oder HDMI-Namen, Rohantworten, Seriennummern, Adressen, Fingerabdrücke oder Schlüssel. `certificate` gibt eine **eigene lokale** Ausgabe aus und gehört nicht zu diesem Bericht. `--detail` legt eine neue Datei mit Modus 0600 an. Sie ergänzt gefilterte technische IDs und die beobachtete Modellvariante und kann deshalb Rückschlüsse auf lokale Installationen erlauben. Die Datei bleibt privat. Prüfe auch das bereinigte JSON vor freiwilliger Weitergabe.

Die Modellgrundkennung enthält kein Suffix. Das beobachtete Suffix bleibt im optionalen Detailbericht. Das Land stammt aus einer eigenen Nutzerangabe und wird nicht aus dem Suffix oder Zertifikat abgeleitet. Unterschiedliche Werte aus Menü und SSAP bleiben einzeln sichtbar. Eine widersprüchliche Modell- oder Firmwareangabe sperrt die Profilzuordnung. Eine Abweichung zwischen Marketingjahr und dokumentierter Release-Familie erscheint als Hinweis. Softwareversionen gelten als eigene Skala. Weder Firmware noch Marketingjahr bestätigen den Build allein.

Exit 0 bedeutet vollständige Ausführung der gewählten Abfragen im vorgesehenen Rahmen. Bei Exit 1 kann ein JSON-Bericht mit Teilergebnissen vorliegen. Exit 2 steht für fehlerhafte Eingaben oder fehlende Bestätigung. Auch ein erfolgreicher Lauf lässt alle außerhalb des Sitzungsumfangs liegenden Felder unbekannt. TLS und SSAP erzeugen flüchtigen Zustand und möglicherweise TV-Protokolleinträge. Das Verhalten im Standby ist am Zielgerät ungeprüft.

## Nachweise und Tests

`python3 -m unittest discover -s webos/tests -v` läuft offline. Mit dem gepinnten Paket `websockets` und `openssl` kommen lokale TLS-Fixtures auf Loopback hinzu. Die eigenständige [webOS-CI](../.github/workflows/webos.yml) verwendet gepinnte Actions, ein gepinntes Wheel und synthetische Daten. [Abhängigkeit und Hash](../webos/requirements-ssap.txt) · [Teststrategie](TEST-STRATEGY.md) · [Synthetischer Beispielbericht](../webos/example-report.json)
