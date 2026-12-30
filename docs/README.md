# Mars-Rover · Dokumentation

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

Der aktuelle Softwarestand enthält eine eigene Fahrsteuerung. Das Livebild mit Bedienung über iPhone, iPad und Mac ist Gegenstand des Entwurfs V0.2. Bisher gibt es keine Fahrzeugabnahme. Die Firmware kann nach Reset selbst anfahren.

## Wo steige ich ein?

| Aufgabe | Unterlage | Was sie beantwortet |
|:---|:---|:---|
| Einen Versuch auswählen | [Lernübersicht auf einer DIN-A4-Seite](projekt/Lernübersicht_eine-seite-din-a4.md) | Welche Messaufgabe passt zur Lernfrage? |
| Ohne Rover beginnen | [Benutzerinfo](projekt/Benutzerinfo.md) | Wie prüfe ich F1 bis F3 am Mac und wie lese ich die Anzeigen? |
| Sensoren vergleichen | [Praxisheft](projekt/GalaxyRVR-Praxis.md) und [Messblatt](../messungen/README.md) | Wie unterscheiden sich Abstand, Reflexion und Ausfall? |
| Ergebnisse nachprüfen | [Prüfprotokoll](projekt/README.md) | Welche Softwaretests bestanden und was ist am Fahrzeug offen? |
| Software und Dokumente bauen | [Entwicklerinfo](projekt/Entwicklerinfo.md) und [Einzelprogramme](../examples/README.md) | Welche Werkzeuge, Ziele und Abhängigkeiten brauche ich? |
| Die nächste Fassung beurteilen | [Anforderungsauftrag V0.2](projekt/Anforderungsauftrag-V0.2.md) und [Vorfassung V0.1](projekt/Anforderungsauftrag-V0.1.md) | Welche Aufgaben und Abnahmen gehören zu welchem Modul? |

## Was gehört zur Planung?

Nach AP3 soll das aktuelle Kamerabild bei gesperrtem Antrieb sichtbar sein. AP4 führt zur ersten Handfahrt mit lokalem Abstandsschutz. Die Assistenz (AP5) und das Messlabor (AP6) können getrennt folgen. AP7 prüft Ausweichen, AP8 die Folgefahrt mit einem markierten Ziel. AP9 erweitert die Bildauswertung. AP10 bewertet die kombinierte Kernfassung. Alle Abnahmen stehen aus.

[Roadmap](steam/Roadmap.md) · [Aufgabenstand](steam/Kanban-Board.md) · [Vier Konventionen](konventionen/) · [Projektübersicht](../README.md)

## Wie nutze ich die älteren Notizen?

Die Verzeichnisse [Hardware](hardware/), [STEAM](steam/), [Robotik-Engineering](Robotik-Engineering/) und [Archiv](archive/) enthalten ältere Versuche, Herstellerbeispiele und weiterführende Ideen. Für die verwendeten Pinbelegungen und bekannten Widersprüche sind die [Pinliste](../include/Pins.h) und das Prüfprotokoll maßgeblich. Eine ältere Bezeichnung als abgeschlossen belegt keine Abnahme nach V0.2.

Mit `make doku` entstehen die aktuelle HTML-Dokumentation und fünf lokale PDFs. Für die Vorfassung steht `make auftrag AUFTRAG=docs/projekt/Anforderungsauftrag-V0.1` zur Verfügung. Die Markdown-Dateien bleiben direkt auf GitHub lesbar.
