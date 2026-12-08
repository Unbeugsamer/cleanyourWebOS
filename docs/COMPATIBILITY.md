# Kompatibilität und Evidenz

Stand 8. Dezember 2026. Evidenz gilt für die genannte Fähigkeit, Schnittstelle und Version. Marketingbezeichnung, SDK/Core-Build und Firmware-String separat erfassen. webOS 24/25/26 entsprechen in den Quellen webOS-Major 9/10/11. Modelljahr oder Firmware-String allein identifizieren weder die Plattformvariante noch verfügbare Methoden.

| Status | Bedeutung |
| --- | --- |
| Dokumentiert | Spezifikation, Anleitung oder dokumentierte Beobachtung stützt den Weg. Gerätefunktion wurde für diesen Eintrag nicht nachgewiesen. |
| Durch Quellcodeanalyse gestützt | Ein konkreter Quellstand implementiert den Weg. Ein vorhandener Endpunkt beweist keine Berechtigung. |
| Auf vergleichbarer Hardware getestet | Bericht mit positivem oder negativem Ergebnis auf anderem Modell, Chassis oder Build. Das Ergebnis ist auf den konkreten Versuch begrenzt. |
| Auf konkretem Zielgerät getestet | Reproduzierbar auf OLED48C43LA EU mit 43.21.96 und dokumentiertem Profil. Phase 1 hat keine Einträge dieses Status. |
| Unbekannt | Evidenz fehlt, ist widersprüchlich oder passt nicht zum Scope. |
| Nicht unterstützt | Im benannten Zugang nicht angeboten oder durch die Projektgrenzen ausgeschlossen. Keine Aussage über beliebige Fremdimplementierungen. |

## Versions- und Hardwarematrix

| Fähigkeit / Zugang | webOS 24 | webOS 25 | webOS 26 | OLED48C43LA / 43.21.96 |
| --- | --- | --- | --- | --- |
| Offizielle Datenschutz-/Home-Menüs | Unbekannt für genaue Optionen | Auf vergleichbarer Hardware getestet auf 65QNED85AQA für sichtbare Home-/Werbeoptionen | Auf vergleichbarer Hardware getestet für Optionen am 65NU850BPSA / 43.21.87 | Unbekannt für Menüpfade, Optionen und Folgen |
| SSAP-Inventur von Apps | Durch Quellcodeanalyse gestützt, Rechte abhängig von Gerät | Durch Quellcodeanalyse gestützt | Auf vergleichbarer Hardware getestet für App-Liste am 65NU850BPSA / 43.21.87 | Unbekannt |
| SSAP-Firmware/Modell | Durch Quellcodeanalyse gestützt | Durch Quellcodeanalyse gestützt | Auf vergleichbarer Hardware getestet mit unterschiedlichen Ergebnissen je Endpunkt und Berechtigung, siehe LGTVCompanion #394 | Unbekannt, manuelle Eingabe bleibt verfügbar |
| Offizieller DevMode, eigene IPKs | Dokumentiert mit Geräte-/Sitzungsvoraussetzungen | Dokumentiert | Dokumentiert, Verbindungs-/Desktopprobleme separat prüfen | Unbekannt |
| Root-Metriken, Glasshouse | Auf vergleichbarer Hardware getestet, u. a. OLED55C4PUA / 23.20.35 | Auf vergleichbarer Hardware getestet, u. a. OLED65C41LA / 33.31.24 | Auf vergleichbarer Hardware getestet laut Projektliste für andere Modelle | Unbekannt pro Metrik und Bootzustand |
| Partner-Tasten, Umbelegung über Originalmenüs | Unbekannt | Unbekannt | Unbekannt | Unbekannt |
| Partner-Tasten, Root-basierter Mapper | Unbekannt | Auf vergleichbarer Hardware getestet auf 2025 C5 / MR25GA laut Maintainer | Auf vergleichbarer Hardware getestet für Home-Remap in PR #1 am C4. Partner-Tasten und Standby auf dieser Kombination bleiben unbekannt. | Unbekannt für alle Tasten und Standby |
| YouTube Ad-Free | Durch Quellcodeanalyse gestützt, kein gezielter Hardwarebeleg | Durch Quellcodeanalyse gestützt, kein gezielter Hardwarebeleg | Auf vergleichbarer Hardware getestet mit offenem Untertitelfehler am C4 in #494 | Unbekannt |
| Root-Eignung über SlopBro | Dokumentiert als versionsabhängige historische Unterstützung | Dokumentiert als auf neueren Builds gepatcht | Auf vergleichbarer Hardware getestet mit Fehlschlag am OLED55C35LA / 43.21.96, kein universeller Befund | Unbekannt. Root-Erwerb ist im Projekt nicht unterstützt. |
| Android-ADB, APK, `pm` oder Stock-Home-Übernahme durch den Kern | Nicht unterstützt | Nicht unterstützt | Nicht unterstützt | Nicht unterstützt |
| Automatisches Debloating, Systemdienständerung, ZRAM/externes Swap, Launcher-Ersatz | Nicht unterstützt im Kern | Nicht unterstützt im Kern | Nicht unterstützt im Kern | Nicht unterstützt im Kern |

Belege und Versionspins stehen in [Recherche](RESEARCH.md). Ähnliche Hardware mit gleicher Firmware reicht nicht als Schreibfreigabe. Der Community-Bericht für den EU-OLED65C44LA mit 43.21.96 weist auf SDK 11.2.0 und eine leere Vordergrundmeldung beim Wechsel zurück zu Home hin. Er belegt weder die Softwareversion des 48-Zoll-Geräts noch dessen SSAP-Vollständigkeit, Root-Eignung oder Rechte in Standby. Der OLED77C4PUA-Bericht stammt aus einer anderen Region. [Couch TV #61](https://github.com/Seagey/couch-tv/issues/61) · [AmazOff #20](https://github.com/azoffshowy/AmazOff/issues/20)

## Inventarmatrix für Phase 2

Für die Zwischenabnahme sind die tatsächlichen Abfragen enger gefasst als die möglichen späteren Zugänge in dieser Tabelle. Die minimale Zugriffsstufe nutzt nur SSAP-Hello und Systeminfo vor Registrierung. Der erweiterte Modus ist ausschließlich als separat freizugebender Paarungsweg vorbereitet. Rechte, Firmware und Funktionsumfang des Ziel-TVs bleiben unbestätigt. [Implementierter Umfang](DIAGNOSIS.md)

| Feld | Niedrigste plausible Quelle | Grenze |
| --- | --- | --- |
| Modell, Firmware, webOS, SDK/Build | Systeminfo im LG-Menü, manuell. Optionale SSAP-Identitätsabfragen, später getrenntes ares. | Quellen vergleichen. Anfragen für System- und Softwareinfo können unabhängig abgelehnt werden. |
| Schnittstellen und Rechte | Explizit erlaubte Verbindung und bekannte lesende Anfrage mit Readback, optional Dienstliste | Eine angebotene URI beweist keine Methodenerlaubnis. Keine Portscans und kein Raten privater Methoden. |
| Apps und Eingänge | Sichtbare TV-Liste, SSAP-Startpunkte/App-Liste/Eingangsliste, später ares-Dev-Apps | Umfang im Bericht markieren. Exponierte Startpunkte sind kein vollständiges Systeminventar. |
| Systemdienste, Prozesse, Autostarts und Preloading | Referenzcode; später einzeln geprüfte lesende Quellen bei bereits autorisiertem Zugang | Kein öffentlicher vollständiger SSAP-Zugang belegt. Dienstnamen weisen keine Wirkung oder Abhängigkeit nach. |
| Systemabhängigkeiten | Dokumentation, Firmware-spezifische Profile, statische Analyse plus kontrollierte spätere Tests | Keine Ableitung allein aus Namen, Korrelation oder einem einzelnen Snapshot. |
| CPU, RAM, Speicherdruck | Später geprüfte Linux-Zähler, falls zugänglich und semantisch dokumentiert | RSS/PSS, verfügbarer und physischer Speicher unterscheiden. Keine Hochrechnung aus App-Speicher. |
| Swap und ZRAM | Später geprüfte, nur lesende Kernel-Metriken (Swap-Liste, ZRAM-Statistik) | Vorhandensein des Treibers, aktives Gerät und tatsächliche Nutzung separat. |
| Interner/App-Speicher und externe Medien | Menüwerte, Modellhandbuch, später erlaubte Kapazitäts-/Mount-Metriken | Abspielbares USB-Medium belegt keinen App-Speicher oder Swap. Freier Platz, Anzeige-Quota und Flashgröße separat. |
| Netzwerkaktivität | Freiwilliger, kurzzeitiger Gateway-Mitschnitt mit aggregierten Bytes/Anfragen/Fehlern | Nur autorisierte TV-Flüsse, keine Inhalte, keine Prozesszuordnung aus DNS. Kein Dauerlogging. |
| Systemeinstellungen | Manuelle Checkliste mit angezeigtem Originalwert | Keine generische Settings-Abfrage. Kandidaten je Einstellung und Modell prüfen. |
| Historische App-/HDMI-/Funktionsnutzung, Einschaltzeit | Nutzerangabe. Vorhandene lokale Statistik nur über geklärte legitime, minimierte Lesequelle | Kein nachgewiesener offizieller Zugriff auf verwertbare Historie. Aktiver Eingang, Vordergrund-App, kumulierte Panelstunden oder Boot-Uptime sind andere Größen. |

Alle nicht lesbaren Felder bleiben unbekannt. Echte Netzwerkverbindung, Pairing, DevMode-Setup und Gerätetests erfordern eine eigene Freigabe. [Architektur](ARCHITECTURE.md)
