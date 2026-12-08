# Teststrategie und Abnahme

## Phase 1

Dokumente gegen Auftrag, belegte Versionen, Lizenztexte, Widersprüche, erlaubte Phasen und geschützte Funktionen prüfen. Lokale Links, Markdown und Git-Diff validieren. Android-Regressionen mit vorhandenen Tests prüfen. Keine Hardwareverbindung oder Ausführung fremder Programme aus den recherchierten Repositories.

## Phase 2 und 3

| Ebene | Abnahme |
| --- | --- |
| Offline-Inventar | Ohne Netzwerk mit manuellen und synthetischen Eingaben ausführbar. Fehlende, geschützte und widersprüchliche Daten bleiben ohne erfundene Werte. Tests belegen keine versehentliche Verbindung und keine Ausgabe privater IDs. |
| Simulierter SSAP-Transport | Nur erlaubte Requests. Fixtures für webOS 24–26 mit Versionskonflikt, Teillisten, leeren Listen, Berechtigungsfehlern, Timeout, Abbruch, falschen IDs, Übergangsmeldungen und Größenlimits. Zertifikatswechsel, falscher Host, Protokoll-Downgrade und umgeleitete URL müssen ablehnen, bevor Geheimnisse gesendet werden. |
| Standardmäßig gesperrte Ausführung | Simulierter Ausführer lehnt unbekannte Firmware, fehlende Freigabe/Backup, veraltete Pläne, falschen TV, unbekannte ID und Eingriffe in geschützte Funktionen ab. Keine Adapter mit realen Schreibfunktionen in Phase 2. |
| Recovery und Crash-Tests | Fehler vor und nach jedem Journalübergang und jedem simulierten Write injizieren. Verbindungsverlust, PC-Prozessabsturz, Reboot, Teilerfolg, beschädigte Sicherung, fehlende Rechte, falsche Firmware, konkurrierende Prozesse und fehlgeschlagene Wiederherstellung abdecken. Wiederholte Recovery liest zuerst, ändert nur definierte Zustände und meldet Konflikte. Rücknahme mit eigenständigem CLI bei ausgefallener GUI erproben. |
| Paket- und Datenprüfung | Pfade, Symlinks, Archivlimits, falsche Signatur/Hash, falsche Architektur, fremde App-ID, Secret-Redaktion und Befehlseinschleusung testen. Phase 3 kann dafür rein lokale Testpakete nutzen. |

Vor jedem realen Test Profil, Einverständnis, getestete Operationen, erreichbare unabhängige Rücknahme, Abbruchkriterien und Verantwortlichen festhalten. Negativfälle erst offline; danach geeignete Testumgebung oder freigegebenes Ersatzgerät. Ein CI-Grün, eine Demo oder die Bestätigung eines fremden Modells ist keine Freigabe am Ziel-TV.

### Phase-2-Zwischenabnahme

Die minimale Sitzung und der optionale Paarungsweg werden mit synthetischen Antworten geprüft. Die Fixtures decken Ausbleiben des sichtbaren Prompts, abgebrochene Zustimmung, widersprüchliche Firmware, gefilterte Berichte und die feste Rechte- und Nachrichtenliste ab. Lokale TLS-Tests prüfen die reine Zertifikatsaufnahme, Abbruch vor dem Upgrade bei falschem Pin, verweigerte Weiterleitungen und den begrenzten Vorregistrierungsweg. Die eigenständige webOS-CI unter [.github/workflows/webos.yml](../.github/workflows/webos.yml) verwendet Loopback. Die tatsächliche Firmware und die Rechte auf dem Referenz-TV bleiben ungeprüft. [Abfragen, Risiken und Testaufruf](DIAGNOSIS.md)

## Spätere Hardwareabnahme

- Originalzustand und Rücknahme am Gerät ablesen. Geänderte Funktion einzeln aktivieren, frisch rücklesen und rückgängig machen. Prüfe Kaltstart, Neustart, aktiven Standby, längeren Standby, Aufwecken per physischer Fernbedienung und HDMI-CEC. Virtuelle Tasteneingabe ersetzt die physische Taste hier nicht.
- PC-Gaming über den genutzten Anschluss mit VRR/ALLM, HDR und Game Optimizer, Dolby Vision über passende Inhalte, HDMI-Umschalten, CEC und ARC/eARC-Ton sowie erneuten Handshake nach Standby prüfen. Reale beabsichtigte Audiopfade und Modi abdecken. Kalibrierung, OLED-Pflege und Panel-Schutz nur anhand vorhandener Status-/Normalfunktionen prüfen. Keine geschützten Kalibrier- oder Pflegeparameter zur Prüfung verändern.
- WLAN-Isolation, selektiven Management-Zugang, Store, reguläre App-Updates, manuelle Installation über genehmigte Test-App, Lizenz-/DRM-Wiedergabe und Erreichbarkeit der offiziellen Updateprüfung prüfen. Ein Firmwareupdate ist keine gewöhnliche Regressionstest-Aktion und braucht eigene Freigabe. Für Partner-Tasten auch tatsächliche Installationsaufforderung, unerwarteten Download und Bedienbarkeit im Fehlerfall protokollieren.
- Jeder Verlust einer geschützten Funktion, fehlende Wiederherstellung, falscher Readback, unerwartete Netzwerkaktivität oder nicht erklärter Neustart stoppt die Freigabe. Testergebnis an genaues Profil, Operationsversion und Nachweise binden.

## Performance-Messung

Pro Versuch nur eine Operation ändern. Gerät/Build, App-Version, Quelle, Netzwerkbedingungen, Bild-/Energiezustand und Messmethode festhalten. Unter gleichen Bedingungen Baseline und Änderung mit gepaarten A/B-Durchläufen abwechseln, anschließend zur Baseline zurückmessen. Geplante Wiederholungen, Messzeitpunkte und Ausschlusskriterien vorher festlegen. Pro App getrennt Kaltstart (definierter Neustart oder dokumentierter erster Start) und Warmstart (dokumentierter Cache-/Vordergrundzustand) messen. Menülatenz von physischem Tastendruck bis sichtbarer Interaktionsbereitschaft per lokaler Zeit-/Videoauswertung erfassen. Inhalte und Kontodaten aus Aufnahmen fernhalten.

Stichprobengröße, Median, Streuung, Ausfälle und bei ausreichenden Proben obere Perzentile ausweisen. CPU/RAM/PSS, Speicherdruck, Swap-Aktivität, Hintergrundprozesse, Netzfehler/-wiederholungen, eARC-Aussetzer, OOM, Neustarts und Standby-Verhalten nur aus nachgewiesenen Quellen melden. Beobachtung und theoretischen Mechanismus trennen. Aus nicht zugänglichen Zählern keine Ressourceneinsparung ableiten. Speichern von Screenrecordings und Nutzungsdaten bleibt lokal und opt-in. [Recovery](RECOVERY.md)

## Bisherige Regressionsergebnisse

Der dokumentierte Phase-1-Lauf auf Commit `13e136a2` prüfte die erhaltene Android-Codebasis und deren Dokumentation. Von 4.069 Python-Tests waren 3.951 erfolgreich. Die README-Tabellenprüfung war erfolgreich. Beim Cloud-Onboarding bestanden zudem 344 Android-Launcher-Unit-Tests. Dieser Build wurde mit Lint und der Android-APK-Größenprüfung geprüft. Die Ergebnisse enthalten keinen Nachweis für eine Funktion des webOS-Ports oder die Kompatibilität des Zielgeräts.

Die 118 übersprungenen Tests im Python-Lauf verteilen sich wie folgt:

| Kategorie | Übersprungen | Voraussetzung |
| --- | ---: | --- |
| Bild-, Font- und Farbprofilprüfungen | 74 | Optionales Pillow, bei einzelnen Tests mit LittleCMS |
| PowerShell-Skripte | 36 | PowerShell, bei einzelnen Tests Windows PowerShell |
| Windows-Dateisystemverhalten | 6 | Windows-spezifische Pfad-, Freigabe- oder ACL-Semantik |
| macOS-Netzwerkhinweis | 1 | macOS |
| Trace-Auswertung | 1 | Optionales Perfetto und eine bereitgestellte Trace-Datei |

Der Android-Tabellengenerator pflegt die [Android-Referenz](../ANDROID.md), die dafür vorgesehenen Übersetzungen und den Geräteindex. Die webOS-Projektübersicht ist redaktionell gepflegt.
