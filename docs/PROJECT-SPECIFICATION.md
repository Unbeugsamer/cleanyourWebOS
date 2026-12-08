# Projektspezifikation

CleanYourTV für LG webOS soll auf einem Linux-Rechner lokal helfen, den eigenen Fernseher zu verstehen, Einstellungen bewusst auszuwählen und spätere Änderungen zuverlässig zurückzunehmen. Die Reihenfolge für Entscheidungen ist Stabilität, Wiederherstellbarkeit, Funktionserhalt, Datenschutz, Performance, Bedienung und Zusatzfunktionen.

## Referenzgerät

Der Nutzer nennt LG OLED48C43LA (OLED C4, Modelljahr 2024, Deutschland/EU), Firmware 43.21.96, ursprünglich webOS 24 und vermutlich inzwischen webOS 26. Die Versionsanzeige am Gerät wurde noch nicht abgelesen. CachyOS mit KDE Plasma ist die Verwaltungsplattform. PC-Gaming, Medienwiedergabe, Smart-TV-Apps, HDMI ARC/eARC zur Soundbar und ein separates TV-WLAN gehören zum Testprofil. Die angezeigten rund 6 GB sind ein Nutzerwert für App-Speicher. Kapazität, freie Bytes, Dateisystem und RAM sind unbekannt. [Kompatibilität](COMPATIBILITY.md)

## Geführter Ablauf

1. Gerät identifizieren und die zugänglichen Daten mit Herkunft, Umfang und Berechtigungen anzeigen. Unbekannte Werte erklären. App-Liste, Prozessliste und Nutzungshistorie als unterschiedliche Beobachtungen behandeln.
2. Wenn keine zulässige lokale Statistik verfügbar ist, optional nach genutzten Apps, HDMI-Eingängen, Sprach-/AI-Funktionen und gewünschten Komfortfunktionen fragen. Keine Medientitel, Kontonamen oder personenbezogenen Verläufe erfassen. Bei freiwilligen Notizen Aufbewahrung und Löschung anbieten.
3. Pro Vorschlag aktuellen Zustand, Nutzung, messbare Ressourcen, Abhängigkeiten, erwarteten Nutzen, Nebenwirkungen, Risiko, Kompatibilität und Wiederherstellung anzeigen. Fehlende Nutzung ist allein kein Freigabekriterium.
4. Eine Vorschau ohne Seiteneffekte erzeugen. Später nur explizit freigegebene Einzeloperationen nach [Sicherheitsregeln](SECURITY.md) und [Recovery](RECOVERY.md) ausführen. Bis dahin kann die Anwendung nachgewiesene Originalmenüs erklären.
5. Wirkung und geschützte Funktionen prüfen. Ergebnis und Rücknahmestatus lokal speichern. Änderungen bei schlechtem Ergebnis einzeln zurücknehmen.

| Maßnahme | Bedeutung und Priorität |
| --- | --- |
| Ausblenden | Entfernt einen Eintrag aus einer sichtbaren Liste. App und Hintergrundverhalten können unverändert bleiben. |
| Autostart oder Preloading ändern | Betrifft Start- bzw. Vorladezeitpunkt. Kann Kaltstart verschlechtern oder nach einem Neustart zurückgesetzt werden. |
| Hintergrunddienst deaktivieren | Kann abhängige Komponenten treffen. Nur mit positiv nachgewiesener Abgrenzung und unabhängigem Rückweg. |
| Netzwerkfluss filtern | Ändert die Erreichbarkeit auf dem Gateway. Über Wirkung auf TV-Ressourcen entscheidet die Messung. |
| Deinstallieren | Entfernt Paket und möglicherweise App-Daten. Letzte Option für ausdrücklich gewählte Zusatzpakete mit geklärter Wiederbeschaffung. Geschützte Systempakete bleiben tabu. |

## Funktionsgrenzen

- Die LG-Oberfläche bleibt der Standard. Offizielle Optionen für Home-Inhalte, App-Reihenfolge, Quick Access und Startbildschirm zuerst bewerten. Partner-Tasten getrennt im Betrieb, im aktiven Standby und nach tieferem Suspend betrachten. Eine lokale App oder HDMI-Abkürzung belegt keine Kontrolle über physische Partner-Tasten oder automatische Installationen.
- LG Channels, Live Plus/ACR, optionale Vereinbarungen, Empfehlungen, Werbung, Sprach-/AI-Optionen und Benachrichtigungen einzeln behandeln. App-Preloading, Hintergrunddienste und nicht sichtbare Telemetrie brauchen eigene Evidenz.
- Content Store, manuelle Installationen, App- und Firmwareupdates behalten. IPK und Homebrew sind spätere Opt-ins mit Freigabe je Paket und Version. App-Daten können an eine Sandbox oder Lizenz gebunden und nicht wiederherstellbar sein. Keine generelle App-Datensicherung versprechen.
- ZRAM, externes Swap und alternative Launcher bleiben nachrangige Machbarkeitsfragen. Keine Änderungen an Partitionierung, Kernel, Takt, Panel/Panelpflege, Bootloader, Firmware oder Hardware-Schutzmechanismen.
- Das Hauptprodukt braucht weder Root noch einen TV-Agenten. Optionale Hersteller-/Paketdienste können ihrerseits Internet brauchen. Phase 1 liefert Dokumentation. Phase 2 beginnt mit einer Offline-Zwischenabnahme der lokalen Diagnose. Jeder Zugriff auf ein reales Gerät benötigt eine separate Freigabe. [Roadmap](ROADMAP.md)
