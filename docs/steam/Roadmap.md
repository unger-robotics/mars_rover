---
title: "GalaxyRVR · Roadmap für Messung und Fahrverhalten"
kanban.board: "Mars Rover"
status: "active"
phase: "2.0"
---

# Roadmap für Messung und Fahrverhalten

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

Die frühere Phase 1 hat Regelung, Koppelnavigation und eine überwachte Wende hervorgebracht. Die IR-Diagnose am Uno ist implementiert. Die Schaltschwellen müssen am Fahrzeug geprüft werden. Das [Prüfprotokoll](../projekt/README.md) trennt Softwarebefund und Erprobung am Fahrzeug.

**Ziel der eigenen Firmware.** Der [Anforderungsauftrag V0.1](../projekt/Anforderungsauftrag-V0.1.md) beschreibt ein Dashboard auf iPhone, iPad und Mac. Livebild, Handfahrt, Ausweichen und Objektfolge sind geplant. Die folgende Tabelle sammelt Versuche und weiterführende Ideen.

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
