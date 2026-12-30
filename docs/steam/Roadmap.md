---
title: "GalaxyRVR · Roadmap für Messung und Fahrverhalten"
kanban.board: "Mars Rover"
status: "active"
phase: "2.0"
---

# Roadmap für Messung und Fahrverhalten

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

Die frühere Phase 1 hat Regelung, Koppelnavigation und eine überwachte Wende hervorgebracht. Die IR-Diagnose am Uno ist implementiert. Die Schaltschwellen müssen am Fahrzeug geprüft werden. Das [Prüfprotokoll](../projekt/README.md) trennt Softwarebefund und Erprobung am Fahrzeug.

## Lernweg Curiosity V0.2

Der [Lernweg Curiosity](../projekt/Anforderungsauftrag-Curiosity-V0.2.md) ist unabhängig von den Arbeitspaketen der Firmware. Alle zwölf Module sind ohne Fahrzeug geplant. Für die spätere Pilotprüfung sind C05 zur Trägheitsmessung und C11 zur Auswertung der Probe „John Klein“ vorgesehen. In C12 müssen zwei Tagespläne auch bei geringerer Energiereserve, Verschleiß und Sensorausfall beurteilt werden.

Die [Lernübersicht](../projekt/Lernübersicht_eine-seite-din-a4.md) ordnet MR-01 bis MR-10 den Lernmodulen zu. Die folgende Tabelle nennt den frühesten Einstieg am GalaxyRVR. Beispielsweise setzt MR-08 zum Bildalter aus C08 die Kameraanbindung aus AP3 voraus. Die Lernfrage lässt sich vorab anhand vorgegebener Zeitdaten bearbeiten.

## Firmware und Dashboard V0.2

Der [Firmware-Auftrag V0.2](../projekt/Anforderungsauftrag-V0.2.md) ordnet die Weiterentwicklung elf Arbeitspaketen zu. AP0 bis AP10 sind offen. Die bisherige Phasennummerierung gehört zur Projekthistorie.

| Paket | Voraussetzung | Eigenes Ergebnis | Passende Versuche |
|:---|:---|:---|:---|
| AP0 · Aufbau | Bestand | Komponenten, Abschaltweg und Messlücken | MR-01 |
| AP1 · Fahrzeugbasis | AP0 | Gesperrter Neustart und lokaler Stopp | MR-02 |
| AP2 · Kommunikation | AP1 | Kopplung, Steuerrecht und Telemetrie in zwei lokalen Netzen | T-01, T-07, T-14 |
| AP3 · Dashboard | AP2 | Livebild auf iPhone, iPad und Mac bei gesperrtem Antrieb | MR-08 |
| AP4 · Handfahrt | AP3 | Steuerung mit Abstandsschutz und gemessenem Auslauf | MR-03 bis MR-06 |
| AP5 · Fahrassistenz | AP4 | Abstand begrenzt die zulässige Fahrstufe | T-15 |
| AP6 · Messlabor | AP4 | CSV-Export und reproduzierbare Auswertung | T-16, MR-07 bei verfügbarer Strommessung |
| AP7 · Ausweichen | AP5 | Freiraum prüfen, bei unklarem Weg stoppen | MR-09 |
| AP8 · Objektfolge | AP5 | Markiertes Ziel verfolgen, bei Verlust stoppen | MR-10 |
| AP9 · Bildverarbeitung | AP8 | Unmarkiertes Ziel auswählen, optional KI untersuchen | T-18 und optional T-19 |
| AP10 · Gesamtsystem | AP6, AP7, AP8 | Kernfunktionen gemeinsam prüfen | T-20 |

## Frühere Versuchs- und Ausbauideen

Die folgende Sammlung dokumentiert fachliche Ideen. Reihenfolge und Abnahme der aktuellen Planung stehen im Anforderungsauftrag.

| Priorität | Arbeitsschritt [KI-Ergänzung] | Prüfergebnis |
|:---|:---|:---|
| 1 | [MR-01](../projekt/GalaxyRVR-Praxis.md) im Stand | IR-Treffer je Seite, Ultraschallfehler und Ausfälle je Abstand und Material |
| 1 | MR-02 am gesicherten Aufbau | F1 bis F3, kurze I²C-Antworten und Wiederanlaufsperre sind lokal geprüft. Am Fahrzeug Motorbefehle, Reaktionszeiten und Reset-Verhalten bestätigen. |
| 2 | Sensoren und Antrieb am gesicherten Aufbau | Einbaulage der MPU6050, Motorseite, Drehsinn und Auslauf belegen |
| 2 | MR-03 auf abgesicherter Strecke | Wegfehler und seitliche Abweichung auf zwei Bodenbelägen messen |
| 3 | Wand folgen | Schaltschwelle seitlich erproben oder einen seitlichen Distanzsensor für eine Regelung in cm ergänzen |
| 3 | Energie und Telemetrie | Spannung, Strom und Zeit gemeinsam protokollieren. Für Kamera und USB die gemeinsame serielle Schnittstelle einplanen. |
| Später | Karten und Navigation | Encoder oder andere Bewegungsreferenz, räumliche Sensordaten und zusätzliche Rechenleistung bewerten |

Frontale IR-Hindernismelder sind für eine überwachte Bodenkante oder das Folgen einer Bodenlinie anders auszurichten und zu erproben. Ein Kantenversuch am ungesicherten Fahrzeug ist dafür ungeeignet.

[Kanban](Kanban-Board.md) · [Einzelprogramme](../../examples/README.md) · [Messvorlage](../../messungen/README.md) · [Ausbauideen](../Robotik-Engineering/)
