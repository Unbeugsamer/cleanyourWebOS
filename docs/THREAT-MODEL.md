# Bedrohungsmodell

Schutzgüter sind das startfähige Gerät, die Bedienbarkeit, unveränderte Schutzfunktionen, die Identität des TVs, Zugangsdaten, private Nutzung, Originalzustand und nachprüfbare Rücknahme. Vertrauensgrenzen verlaufen zwischen PC und getrenntem TV-WLAN, PC und Paketquellen, App und lokalem Schlüsselspeicher sowie freigegebenem Plan und Ausführung. Ein TV, Router, anderes LAN-Gerät, Paketserver, Paket oder lokale Zustandsdatei kann absichtlich falsche Inhalte liefern. Fehlbedienung und Stromausfall sind eigene Fehlerquellen.

| Szenario | Kontrolle und verbleibende Grenze |
| --- | --- |
| Falscher TV durch neue DHCP-Adresse, DNS oder MitM | Festes Ziel, TLS-/SSH-Identität vor Geheimnissen, genaue Profilbindung, gestoppte Sitzung bei Wechsel. Erstbindung ohne unabhängig geprüften Fingerabdruck bleibt risikobehaftet. |
| Bösartige App-Namen, JSON, WebSocket-Frames oder unerwartete Socket-URL | Request-Korrelation, Größen-/Zeit-/Tiefenlimits, geprüfte Typen und Darstellung als Text, keine unaufgeforderten URLs oder Sekundärverbindungen. Bei Protokollbruch abbrechen. |
| Kompromittierter Katalog, Release, Abhängigkeit oder GitHub-Workflow | Gepinnte Eingaben, Herkunft und Signatur/Hash prüfen, SBOM und Review. Keine Root-Installer im Kern. Ermöglichte Updates erst nach Review. |
| Command Injection, Pfadüberlauf, Paket-Symlink, lokaler Journaltausch | Operations-IDs statt Shellstrings, feste Adapter, sichere Dateiöffnung, restriktive Rechte, Verifikation, Journal-Sperre und Prüfungen direkt vor Verwendung. Ein kompromittiertes lokales Benutzerkonto kann Online-Sitzung und Authentisierungsdaten missbrauchen. |
| Durchgesickerter SSAP-Schlüssel, SSH-Schlüssel oder DevMode-Token | Kürzeste Berechtigungen, getrennte Geheimnisse, Redaktionsregeln, Rotation und sichtbare Löschung. Kein Sitzungsverlängerungstoken in Phasen 1–2. |
| Dashboard, Root-Dienst oder Telnet erweitert Angriffsfläche | Kein solcher Dienst im Kern. Bei später zwingender Komponente eigene Review von Identität, Authentisierung, Bindung, ACL, Dateirechten, Privilegien, Autostart und Entfernbarkeit. |
| Unpassende Firmware, überlappende Änderungen, veralteter Plan | Standardmäßig sperren. Vorzustand vergleichen, eine offene Transaktion pro Gerät, Versionsruhezustand nach Update und Driftprüfung vor Rücknahme. |
| Verbindungsabbruch nach Write, vor ACK oder während Undo | Haltbarer Zustand vor Write, verifizierter Readback, keine blinde Wiederholung, konfliktbewusste Recovery. Ohne unabhängigen Rückweg bleibt die Operation gesperrt. |
| Fehlfilter blockiert Uhr, Updates, Store oder Client-Isolation | Einzelfluss unter Erhalt der Segmentierung, kurzer Versuch mit Rücknahme am Gateway und Kontrollmessung der Abhängigkeiten. DNS-Logs können private Nutzung verraten. |
| Physische Fernbedienung nach Hook/Standby-Ausfall unbrauchbar | Basisbedienung ausschließen, aktive und Standby-Pfade separat prüfen, unabhängigen Rückweg voraussetzen. Kein Input-Hook in Kern oder Phasen 1–2. |
| ZRAM/Swap erzeugt OOM, I/O-Stall oder Startprobleme | Read-only-Evidenz zuerst, risikoarme Messreihe, isolierte Testhardware und separater Freigabepunkt. Kapazität und Kompressionsrate allein belegen keinen Nutzen. |

Eine erfolgreiche softwareseitige Rücknahme ist keine Garantie gegen einen Brick. Ein TV mit kompromittierter Firmware oder beschädigter Flash-Hardware lässt sich durch das Journal weder attestieren noch reparieren. Beim Ausfall bleiben nur vorher nachgewiesene unabhängige Wege und der offizielle Support. [Sicherheitsarchitektur](SECURITY.md) · [Recovery](RECOVERY.md)
