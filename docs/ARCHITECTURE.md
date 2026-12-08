# Architektur

## Entscheidung

Der Fork bleibt Basis für Regeln, Begriffe, Dokumentation und Testmethodik. Eine eigene, kleine Linux-Anwendung beginnt als Python-CLI mit typisierten Inventardaten. KDE ist der Nutzungskontext, eine GUI kann später denselben Kern verwenden. Keine TV-App, Eingabeweiterleitung, generische Shell oder Hintergrundüberwachung im Kern. Einen gepflegten WebSocket-Transport nach Review und mit expliziter Zertifikatsprüfung verwenden. Der breite aiowebostv-Client mit seiner Standardverbindung und die eigene RFC-6455-Implementierung von Samuel werden in Phase 1 weder integriert noch kopiert. [Architekturvergleich](RESEARCH.md)

| Zugang | Aufgabe | Grenzen |
| --- | --- | --- |
| Originalmenüs und manuelle Eingabe | Basis ohne Netzwerk und Paarung. Versionsanzeige, sichtbare Optionen, Speichermeldung und Nutzerpräferenzen. | Pfade variieren nach Region, Software, Konto und Funktionen. Kein Anspruch auf Fernsteuerbarkeit. |
| SSAP | Optional kurzzeitige TLS-Verbindung nach separater Freigabe und mit vorab verifiziertem Zertifikatspin. Vorregistrierungsabfragen für OS-Release und Modell bilden die minimale Zugriffsstufe. Eine getrennt freigegebene, sichtbar bestätigte Paarung kann die eng begrenzten weiteren Reads aus der Diagnoseanleitung hinzufügen. | Community-belegte Remote-Schnittstelle mit versionsabhängigen Rechteprofilen. Anfangs als Netzprofil auf explizit benannten Host beschränken. Keine Tastensimulation, private Luna-Methoden, URL-Weitergabe oder Hintergrundabos. |
| Offizieller Entwicklermodus | Später optionaler Kanal für ausgewählte ares-Inventur und genehmigte Test-IPKs. Getrennte Freigabe, Schlüssel und CLI-Profil. | LG-Konto und zeitlich begrenzte Sitzung. App-Liste kann nur Dev-Apps enthalten. Keine Systemrechte unterstellen. Ablaufzeit am Gerät ablesen und Verlust von Dev-Apps einkalkulieren. |
| Homebrew | Separates späteres Paketmanagement, falls ein Nutzer es bewusst wählt. | Externe Kataloge und zusätzliche Berechtigungen. Keine Voraussetzung für Bestandsaufnahme oder Recovery des Kerns. |
| Vorhandener autorisierter Root-Zugang | Forschungsoption für gezielte Messdaten und spätere einzeln geprüfte Eingriffe. | Keine automatische Beschaffung, Eskalation, Installation oder dauerhafte privilegierte Verbindung. Kein Root-Adapter im MVP. |

## Datenfluss und Modell

Die CLI ruft erst einen Adapter für manuelle Eingabe, Simulation oder SSAP auf. Der Leseadapter kennt eine feste Liste typisierter Abfragen und gibt validierte Beobachtungen aus. Der Kern erzeugt daraus einen lokalen Bericht und passt die Evidenz an das konkrete Geräteprofil an. Erst spätere Phasen ergänzen einen getrennten Planer, eine Operationsregistrierung, den Transaktionsausführer und das eigenständige Recovery-CLI. Eine Phase-2-Binärdatei oder Distribution enthält keinen Geräte-Schreibadapter.

Eine Beobachtung enthält Feld, Quelle, Umfang, Zeit, Geräteprofil und einen Status wie erkannt, nicht abgefragt, nicht angeboten, Zugriff verweigert, Zeitüberschreitung, widersprüchlich oder fehlerhaft. Nur ein erkanntes Feld hat einen Wert. Eine bestätigte leere Liste kann gültig sein, eine nicht verfügbare Liste bleibt unbekannt. Das Profil bindet Modell, Region, Marketing-webOS, SDK/Build, Softwareversion, Evidenz und Transportidentität. IP und Hostname sind veränderliche Adressen. Auflösung begrenzen und Ziel vor Verwendung erneut prüfen. SSH- und TLS-Identitäten bleiben getrennt.

Die standardmäßige Inventur erhebt keine Seriennummern, MAC-Adressen, Zugangsdaten, Medien, Netznamen, App-Verläufe oder vollständigen Rohantworten. Eine SSAP-Liste kann Startpunkte, System-Apps oder nur einen sichtbaren Ausschnitt enthalten. Abhängigkeiten und Risikoeinstufungen stammen aus überprüften Profilen. Gerätemeldungen sind Daten und können keine Operation freischalten. Bei Widerspruch gewinnt keine Quelle automatisch. [Inventarmatrix](COMPATIBILITY.md)

## Firmware und Netzwerk

Verfügbare Updates zunächst im offiziellen TV-Menü prüfen. Ein späterer lesender Adapter braucht dokumentierte und auf dem Modell geprüfte Semantik für die Updateverfügbarkeit. Softwareversion lesen und Updateverfügbarkeit lesen sind getrennte Fähigkeiten. Vor einem Update den alten Zustand dokumentieren, inkompatible Projektoperationen anhand des bisherigen Profils zurücknehmen und unvollständige Rücknahmen sichtbar machen. Nach dem Update aktuelle Identität erfassen, alte Schreibfreigaben verwerfen, aktuelles Profil und geschützte Funktionen erneut prüfen. Eventuell weggefallener DevMode-, Root- oder SSH-Zugang bleibt eine gemeldete Zustandsänderung. Projektrollbacks sind zustandsbezogen und umfassen keinen Firmware-Downgrade.

Für den getrennten WLAN-Zugang bleibt die Segmentierung erhalten. Eine optionale, gezielte Management-Freigabe vom lokalen PC zum bekannten TV kann später separat autorisiert werden. Das Offline-Formular funktioniert bei fehlender Route. DNS-/Firewall-Experimente sollen am bestehenden Gateway auf genau einen TV beschränkt, einzeln dokumentiert und vom PC oder Gateway rücknehmbar sein. Keine pauschale Domänensperre, TLS-Interception oder Änderung, die den Management-Zugang gefährdet. Keine laufenden Abfragen im Normalbetrieb. Der erste Prototyp benötigt keinen Router-Adapter und keine Installation auf dem TV. Der optionale SSAP-Transport wird auf dem Verwaltungsrechner eingerichtet.

## Geräteübergreifende Profile

Der Beobachtungs- und Berichtskern ist für weitere LG-Geräte derselbe. Profile führen Referenzmarkt, Modelljahr, Modellfamilie und Evidenz je Fähigkeit zusätzlich zum exakten Modell-/Firmware-Schlüssel. Die Modelle B4, C4, G4 und M4 des Modelljahrs 2024 mit webOS 26 sind mögliche Erweiterungen. Sie übernehmen keine Freigabe des C4. Weitere Generationen können eigene Profile mit denselben Beobachtungsfeldern erhalten. Ein Kandidat im Bericht bleibt vom konkreten Gerätenachweis getrennt. Ein freiwilliger Bericht anderer Nutzer wäre später eine überprüfte Evidenzquelle. Fremde Berichte oder Profile können keine Geräteoperation auslösen. [Diagnose](DIAGNOSIS.md)
