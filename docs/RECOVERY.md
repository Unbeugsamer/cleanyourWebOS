# Backup, Rollback und Recovery

## Was gesichert wird

Auf dem Verwaltungsrechner pro geplante Operation den frisch gelesenen tatsächlichen Zustand sichern. Werte wie nicht gesetzt, leer und expliziter Standard sind verschieden. Ein unbekannter alter Zustand sperrt die Änderung. Mindestmanifest sind Schema- und Tool-Version, Transaktions-ID, Geräteprofil und Transportbindung, Firmware/Build/Region, Adapter- und Operationsversion, Zeitpunkt, Before/After-Werte, Abhängigkeiten und der geprüfte Rückweg. Sensible Felder minimieren. Keine universelle Kopie von Firmware, App-Sandbox, DRM-Lizenz oder Einstellungen versprechen.

Startzustände privat und getrennt von Git und Secrets ablegen. Verzeichnis und Dateien mit Benutzerrechten (Linux 0700 und 0600), keine fremden Symlinks. Sichere temporäre Datei im Zielverzeichnis, Datei synchronisieren, atomar ersetzen, Verzeichnis synchronisieren. Journal und unveränderliche Vorzustandskopie mit SHA-256 und Schema prüfen. Prüfsumme schützt gegen zufällige Beschädigung. Gegen absichtlichen Austausch Authentisierung separat bewerten, etwa ein mit lokalem Schlüssel authentisiertes Manifest. Recovery-Exporte und deren Integrität vor dem ersten Schreibzugriff erproben. Kein beschädigtes Original überschreiben.

## Zustandsmodell

| Zustand | Verhalten |
| --- | --- |
| Geplant | Statischer Plan. Dry Run kann wahlweise aktuelle Werte lesen, schreibt weder TV noch Zugangsdaten. |
| Gesichert | Unveränderlicher Vorzustand und Rückweg liegen dauerhaft vor. Benutzerfreigabe und Voraussetzungen prüfen. |
| Ausstehend | Journal vor dem Write synchronisieren. Nach Absturz kann die Änderung erfolgt sein. |
| Angewendet | Frischer Readback entspricht Sollwert. Weitere Schritte erst nach Prüfung der betroffenen Funktionen. |
| Rücknahme ausstehend | Rücknahme zunächst dauerhaft markieren. Rücknahme nur bei passender Identität, Firmware, Operation und bekanntem aktuellen Zustand. |
| Wiederhergestellt | Readback entspricht Vorzustand. Betrifft nur verifizierte Schritte. |
| Konflikt / unbekannt | Wert fehlt, ist verändert, Profil unpassend oder Vergleich nicht möglich. Anhalten, Status und nächste geprüfte manuelle Option anzeigen. |

Eine Sperre je Gerät verhindert parallele Schreibpläne. Für wiederholte oder abhängige Änderungen die aktuelle Zustandskette führen. Einzelrücknahme ist möglich, wenn keine abhängigen späteren Schritte betroffen sind. Vollständige Rücknahme läuft in umgekehrter Abhängigkeitsreihenfolge. Steht ein Schritt auf ausstehend, zuerst lesen. Ist der alte Wert vorhanden, keine erneute Mutation. Entspricht der aktuelle Wert dem Sollwert des Schritts, kann die geprüfte Inverse laufen. Bei einem dritten oder unbekannten Wert oder widersprüchlicher Geräteidentität stoppen. Fehlender Rücklesenachweis ist ein eigener Fehlerzustand. Unbekannte Firmware sperrt auch automatische Recovery-Writes. Manuelle Schritte brauchen selbst passende, aktuelle Evidenz.

## Unabhängigkeit

Phase 3 entwirft ein eigenständiges, offline nutzbares Recovery-CLI mit `inspect`, `plan` und in der Simulation `restore`. Das CLI liest validierte Journale, liefert klare Exit-Status und verlangt keine GUI, KI oder Projektserver. Ein ausgedruckter, redigierter Wiederherstellungsweg für offizielle Menüs sowie ein getrennter lokaler Zugang zum Gateway können einzelne reversible Maßnahmen unabhängig von der Verwaltungsanwendung absichern. Eine PC-Sicherung liefert ohne funktionierenden Zugriff auf den Fernseher keine automatische Wiederherstellung.

Ein zeitgesteuerter TV-Rollback wäre nur sinnvoll, wenn er vor der Änderung geladen wird und Rechte, Uhrverhalten, Persistenz über Suspend/Neustart, Bestätigungsmechanik, Stromausfall, Erreichbarkeit und Reinigung auf Testhardware nachgewiesen sind. DevMode kann ablaufen, Root kann nach einem Update wegfallen und ein Timer in derselben Prozess-/Startkette kann mit ihr ausfallen. Momentan ist kein unterstützter unabhängiger allgemeiner TV-Timer belegt. Im Kern bleibt er aus. Gateway-Änderungen können später eigene, nachprüfbare lokale Rücknahmezeiten nutzen. Der einzige vorhandene Zugang bleibt tabu.

Factory Reset, Reparatur und Neubeschaffung können Daten oder Zugänge verlieren. Sie sind kein geplanter Rollback. [Fehlersimulation und Abnahme](TEST-STRATEGY.md)
