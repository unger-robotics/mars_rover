# Mars-Rover · Dokumentation

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

**Zwei Entwürfe tragen die Versionsnummer V0.2.** Der Lernweg Curiosity verbindet mobile Robotik und Naturwissenschaften. Der Firmware-Auftrag plant das Livebild und die Bedienung über iPhone, iPad und Mac. Die vorhandene Fahrsteuerung kann nach Reset selbst anfahren. Eine Fahrzeugabnahme steht aus.

## Wo steige ich ein?

| Aufgabe | Unterlage | Was sie beantwortet |
|:---|:---|:---|
| Die Radlasten untersuchen | [Fahrwerk im Messlabor](https://www.messlabor.cloud/mars-rover-simulation.html) · [FreeCAD und FEM](../cad/README.md) | Was passiert an einem einseitigen Hindernis und welche Annahmen stecken in der Rechnung? |
| Einen Einstieg wählen | [Lernübersicht auf einer DIN-A4-Seite](projekt/Lernübersicht_eine-seite-din-a4.md) | Welcher freiwillige Versuch passt zu welchem der zwölf Module? |
| Ohne Rover beginnen | [Benutzerinfo](projekt/Benutzerinfo.md) | Wie lese ich den Lernweg und wie prüfe ich F1 bis F3 am Mac? |
| Die Marsmission verstehen | [Curiosity V0.2](projekt/Anforderungsauftrag-Curiosity-V0.2.md) und [Vorfassung V0.1](projekt/Anforderungsauftrag-Curiosity-V0.1.md) | Wie gewinnt Curiosity trotz knapper Energie und Verschleiß wissenschaftliche Erkenntnisse? |
| Sensoren vergleichen | [Praxisheft](projekt/GalaxyRVR-Praxis.md) und [Messblatt](../messungen/README.md) | Wie unterscheiden sich Abstand, Reflexion und Ausfall? |
| Ergebnisse nachprüfen | [Prüfprotokoll](projekt/README.md) | Welche Softwaretests bestanden und was ist am Fahrzeug offen? |
| Prüfungen nachvollziehen | [Entwicklerinfo](projekt/Entwicklerinfo.md) und [Einzelprogramme](../examples/README.md) | Was prüfen die Softwaretests, was verlangen die künftigen Lernhefte? |
| Fahrzeugfunktionen planen | [Firmware-Auftrag V0.2](projekt/Anforderungsauftrag-V0.2.md) und [Vorfassung V0.1](projekt/Anforderungsauftrag-V0.1.md) | Welche Aufgaben und Abnahmen gehören zu welchem Arbeitspaket? |

## Curiosity – Vom Mars zur mobilen Robotik

Die zwölf Module C01 bis C12 sind als Selbststudium ohne Fahrzeug geplant. Für den Kern sind 36 bis 60 Stunden vorgesehen. Die optionale Praxis am GalaxyRVR kommt mit 12 bis 24 Stunden hinzu. Die Hefte, Lösungen und Messaufgaben stehen noch aus.

| Abschnitt | Einstieg in den Anforderungsauftrag | Verbindung zum GalaxyRVR |
|:---|:---|:---|
| I · Fortbewegung auf dem Mars | [C01 Mission](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c01-mission-und-systemarchitektur) · [C02 Fahrwerk](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c02-rocker-bogie-fahrwerk) · [C03 Antrieb](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c03-motoren-und-antrieb) | MR-03 vergleicht Wegschätzung und Referenz auf zwei Böden. |
| II · Energie und Wahrnehmung | [C04 Energie](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c04-energieversorgung) · [C05 Sensorik](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c05-sensorik-und-trägheitsmessung) · [C06 Kameras](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c06-kameras-und-bildverarbeitung) | MR-07 bezieht die aufgewendete Energie auf die gemessene Strecke. |
| III · Intelligentes Handeln | [C07 Navigation](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c07-navigation-und-hindernisse) · [C08 Kommunikation](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c08-kommunikation-und-telemetrie) · [C09 Regelung](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c09-autonomie-und-regelung) | MR-08 prüft das Bildalter im lokalen Netz. Die Signallaufzeit zum Mars ist eine eigene Frage. |
| IV · Forschen und Überleben | [C10 Bohrtechnik](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c10-roboterarm-und-bohrtechnik) · [C11 Instrumente](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c11-wissenschaftliche-instrumente) · [C12 Langzeitbetrieb](projekt/Anforderungsauftrag-Curiosity-V0.2.md#c12-langzeitbetrieb-und-verschleiß) | C10 und C11 arbeiten mit Missionsdaten. In C12 passt MR-02 zur Frage, was nach einem Sensorausfall noch möglich ist. |

**Pilotmodule.** C05 und C11 sollen nach Freigabe zeigen, ob die vorgesehenen drei bis fünf Stunden je Modul für Messtechnik und wissenschaftliche Auswertung reichen. Je Modul sind zwei Fachziele, eine Langzeitfrage und drei Prüffälle festgelegt. Alle 36 Prüffälle sind offen.

## Firmware und Dashboard

Nach AP3 soll das aktuelle Kamerabild bei gesperrtem Antrieb sichtbar sein. AP4 führt zur ersten Handfahrt mit lokalem Abstandsschutz. Die Assistenz (AP5) und das Messlabor (AP6) können getrennt folgen. AP7 prüft Ausweichen, AP8 die Folgefahrt mit einem markierten Ziel. AP9 erweitert die Bildauswertung. AP10 bewertet die kombinierte Kernfassung. Alle Abnahmen stehen aus.

[Roadmap](steam/Roadmap.md) · [Aufgabenstand](steam/Kanban-Board.md) · [Vier Konventionen](konventionen/) · [Projektübersicht](../README.md)

## Wie nutze ich die älteren Notizen?

Die Verzeichnisse [Hardware](hardware/), [STEAM](steam/), [Robotik-Engineering](Robotik-Engineering/) und [Archiv](archive/) enthalten ältere Versuche, Herstellerbeispiele und weiterführende Ideen. Für die verwendeten Pinbelegungen und bekannten Widersprüche sind die [Pinliste](../include/Pins.h) und das Prüfprotokoll maßgeblich. Eine ältere Bezeichnung als abgeschlossen belegt keine Abnahme nach dem Firmware-Auftrag V0.2.

## Lokale Ausgabe

`make curiosity` setzt den Anforderungsauftrag zum Lernweg, `make auftrag` den zur Firmware. `make doku` erzeugt HTML und sechs aktuelle PDFs. Die Aufrufe für die Vorfassungen stehen im [Prüfprotokoll](projekt/README.md). Auf GitHub sind die Markdown-Dateien direkt lesbar.
