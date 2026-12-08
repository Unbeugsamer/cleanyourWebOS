# Entwicklungsphasen

Jeder Phasenbeginn und jede reale Geräteverbindung braucht eine eigene ausdrückliche Nutzerfreigabe. Die Reihenfolge schützt das Gerät und reduziert den Umfang des ersten funktionsfähigen Werkzeugs.

| Phase | Ergebnis und Abnahme |
| --- | --- |
| 1 · Recherche und Architektur | Gepinnte Quellen, Abwägung, Evidenzmatrix und Sicherheits-/Recovery-Konzept. Keine Geräteverbindung. |
| 2 · Nur lesende Systemanalyse | Offline-Bericht, simulierte Geräte, getesteter begrenzter SSAP-Adapter. Reale Lesesitzung ausschließlich nach separater Freigabe. |
| 3 · Sicherheit und Recovery | Typisierte Allowlist, Journale, geprüfte Backups, transaktionale Simulation, getrenntes Recovery-CLI und Fehler-/Sicherheitstests. |
| 4 · Geführte Konfiguration und Datenschutz | Checkliste zur Nutzung, optionale vorhandene Daten, überschaubarer Dry Run, risikoarme Originalmenü-Optionen mit dokumentierter Rücknahme. |
| 5 · Kontrollierte Optimierung | Einzelne belegte Änderungen und reproduzierbare Vorher-Nachher-Messung. Root-abhängige Änderungen verlangen separate Freigabe und unabhängigen Rückweg. |
| 6 · Bedienung und Remote | Original-Home, Schnellzugriff und Eingänge zuerst. Getrennte Machbarkeit und Akzeptanztests für Betrieb und Standby sowie unerwünschte App-Installationen. |
| 7 · App- und Firmwareverwaltung | Offizieller Store, geprüfte optionale IPKs/Homebrew, App-Daten-Grenzen, Update-Erkennung und erneute Profilvalidierung. |
| 8 · Optionale Experimente | ZRAM, Speicher/Swap und gegebenenfalls separater alternativer Launcher auf geeigneter Testhardware. Kein Einfluss auf den Kern. |
| 9 · Stabilisierung und Veröffentlichung | Sicherheitsreview, wiederholbare Builds, SBOM, Regression und eng definierte Zielgerätefreigaben. |

## Konkreter Vorschlag für Phase 2

Wenn freigegeben, einen isolierten Bereich `webos/` mit Python-CLI, Beobachtungsmodell, Offline-Bericht und synthetischem SSAP-Gegenstück beginnen. Testfälle bilden die drei Marketingversionen, eine unbekannte Firmware, fehlenden Zugriff, geschützte Antworten, widersprüchliche Versionsdaten und einen Wechsel der TLS-Identität ab. In Version 1 des Inventars sind Modell/Firmware/WebOS, SSAP-Fähigkeiten, App-Startpunkte/App-Umfang und HDMI-Eingänge im Fokus. Für nicht zugängliche Daten konkrete Status melden. Keine Abos, Installationsfunktion, Root, Routeränderungen oder Geräte-Schreibbefehle.

Den echten Adapter erst nach Vergleich gepflegter WebSocket-Bibliotheken für Verifikation, minimale Rechte und Offline-Verhalten auswählen. Wenn der Nutzer eine Hardwareprüfung separat freigibt, zunächst nur die TV-Version im Originalmenü ablesen und den benötigten Zugriff im getrennten WLAN klären. Der Phase-2-Abschluss kann vollständig simuliert sein. Eine Pairing-Registrierung braucht eine eigenständige Freigabe. [Architektur](ARCHITECTURE.md) · [Abnahme](TEST-STRATEGY.md)
