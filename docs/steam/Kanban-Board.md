---
title: "Kanban Board"
kanban.board: "Mars Rover"
status: "active"
phase: "2.0"
---

# 📋 Kanban Board

**Prüfstand 30.12.2026** · Die abgeschlossenen Karten beschreiben den damaligen Entwicklungsstand. Aktuelle offene Punkte stehen im [Prüfprotokoll](../projekt/README.md).

## Aktuelle Iteration

- [x] [Firmware-Auftrag V0.1](../projekt/Anforderungsauftrag-V0.1.md) geprüft und zwölf Empfehlungen in [V0.2](../projekt/Anforderungsauftrag-V0.2.md) übernommen.
- [x] [Lernweg Curiosity V0.1](../projekt/Anforderungsauftrag-Curiosity-V0.1.md) geprüft und zwölf Entscheidungen in [Curiosity V0.2](../projekt/Anforderungsauftrag-Curiosity-V0.2.md) festgehalten.
- [x] [Benutzerinfo](../projekt/Benutzerinfo.md), [Entwicklerinfo](../projekt/Entwicklerinfo.md) und [Lernübersicht](../projekt/Lernübersicht_eine-seite-din-a4.md) mit beiden Entwürfen verknüpft.
- [ ] Lernweg abstimmen. Die Pilotprüfung von C05 und C11 sowie alle 36 fachlichen Prüffälle stehen aus.
- [ ] Firmware-Auftrag abstimmen. Die [elf Pakete](Roadmap.md) und ihre Fahrzeugnachweise bleiben offen.

## Vorgemerkte Prüfungen am Aufbau

- [ ] MR-01 mit der [Messvorlage](../../messungen/README.md) im Stand durchführen.
- [ ] F1 bis F4 soweit am jeweiligen Board beobachtbar prüfen, Reaktionszeiten und Wiederanlauf nach Reset protokollieren.
- [ ] Motorseiten, Drehsinn und Auslauf am gesicherten Aufbau prüfen.
- [ ] Kameramodul, Platz für eigene Firmware, serielle Verbindung und unabhängige Abschaltung klären.

## Frühere Ideen aus Phase 2

- [ ] **Konzept:** Zustandsautomat (FSM) für "Wall Follower" entwerfen
- [ ] **Logic:** "Bang-Bang"-Regler für Wandverfolgung implementieren
- [ ] **Safety:** Absturz-Sicherung (Cliff Detection) priorisieren

- [ ] IR-Schaltschwelle am tatsächlichen Aufbau untersuchen.

## Lokal geprüft am 30.12.2026

- [x] MR-02 · F1 bis F3, unvollständige IMU-Pakete und Sperre bis zum Reset am Rechner geprüft.
- [x] Alle vier Leitfäden abgeglichen. Die [lokale Prüfung](../projekt/README.md) ergab 95 bestandene Testläufe, 0 Namenshinweise und 0 Doxygen-Warnungen.
- [x] IR-Diagnose am Uno ergänzt. Alle elf Einzelprogramme und die vier Fahrprofile bauen ohne Compilerwarnungen.

## DONE (Phase 1: Präzision, historischer Stand)

- [x] **Release v1.4.0:** Finalisierung der Basis-Firmware (Gold Master)
- [x] **Feature:** Odometrie (Koppelnavigation) mit Spannungskompensation
- [x] **Doku:** Vollständige Doxygen-Dokumentation (inkl. LaTeX-Formeln)
- [x] **Logic:** 180°-Wende mit Trägheitskompensation (Inertia) implementiert
- [x] **Logic:** Rechtsdrall durch Feed-Forward-Bias (`BIAS_TRIM`) behoben
- [x] **Logic:** PID-Regler getunt (Oszillation eliminiert, $K_p=0.6$)
- [x] **Architektur:** Schichtentrennung (HAL / Logic / App) etabliert
- [x] **HAL:** Treiber für Motoren, IMU (MPU6050) und Ultraschall erstellt
