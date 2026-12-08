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

## Zwischenabnahme in Phase 2

Der erste Stand unter `webos/` liefert einen Offline-Bericht und einen auf zwei Vorregistrierungsabfragen begrenzten SSAP-Adapter. Die Zwischenabnahme umfasst die dokumentierte Allowlist, Datenschutzprüfung, synthetische Tests und einen Beispielbericht. [Diagnosewerkzeug](DIAGNOSIS.md)

Nach gesonderter Freigabe kann der Nutzer das Werkzeug lokal auf den vorhandenen Gerätezugängen ausführen. Erst anhand des bereinigten Berichts die Kompatibilitätsmatrix nachschärfen, Annahmen überprüfen und realistischere Testprofile ableiten. Der optionale Paarungsweg ist offline vorbereitet und braucht eine eigenständige Freigabe. Der minimale Zugang bleibt unabhängig davon verfügbar. [Architektur](ARCHITECTURE.md) · [Abnahme](TEST-STRATEGY.md)
