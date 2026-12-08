# CleanYourTV für LG webOS

Dieser Fork untersucht ein lokales, reversibles Werkzeug zur Bestandsaufnahme und späteren gezielten Optimierung von LG-Fernsehern. Die originale LG-Oberfläche und die regulären App- und Firmwareupdates gehören zum Schutzumfang. Die geplante PC-Anwendung soll ohne Root starten und unter Linux laufen. Die Android-TV-Anwendung und ihre Werkzeuge sind separat dokumentiert. [Android-Referenz](ANDROID.md)

## Entwicklungsstand

Phase 2 steht an der Zwischenabnahme für ein lokal ausführbares Read-only-Diagnosewerkzeug. **Es gibt noch keine einsatzfähige webOS-Debloat-Anwendung.** Jede reale Geräteverbindung braucht eine gesonderte Freigabe. [Diagnose und CachyOS-Anleitung](docs/DIAGNOSIS.md)

Referenzgerät ist der LG OLED48C43LA (C4, Modelljahr 2024, Deutschland/EU) mit der angegebenen Firmware 43.21.96. Verwaltungsplattform ist CachyOS mit KDE Plasma. Die webOS-Version und die Kompatibilität sind am Zielgerät unbestätigt. [Kompatibilität](docs/COMPATIBILITY.md)

## Sicherheit und Wiederherstellung

Spätere Schreiboperationen bleiben standardmäßig gesperrt. Eine Freigabe setzt einen geräte- und firmwarebezogenen Nachweis, den gesicherten Originalzustand und einen unabhängigen Rückweg voraus. Jede reale Geräteverbindung benötigt ausdrücklich erteilte Zustimmung. [Sicherheit](docs/SECURITY.md) · [Bedrohungsmodell](docs/THREAT-MODEL.md) · [Recovery](docs/RECOVERY.md)

## Projektdokumentation

- [Projektspezifikation](docs/PROJECT-SPECIFICATION.md) und [Arbeitsregeln](AGENTS.md)
- [Recherche](docs/RESEARCH.md) und [Architektur](docs/ARCHITECTURE.md)
- [Teststrategie und Evidenzgrenzen](docs/TEST-STRATEGY.md) und [Roadmap](docs/ROADMAP.md)

## Herkunft und Lizenz

Der Fork basiert auf [Gathin23/cleanyourtv](https://github.com/Gathin23/cleanyourtv) und bewahrt dessen Git-Historie. Der Originalcode steht unter der MIT-Lizenz, Copyright © 2026 Gathin. Für mitgelieferte Drittbestandteile gelten deren Lizenzhinweise. Die Originalschrift Outfit steht unter der SIL Open Font License 1.1. [MIT-Lizenz](LICENSE) · [Schriftlizenz](launcher/FONT-LICENSE-OFL.txt)
