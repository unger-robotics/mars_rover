---
titel: "Mars-Rover · Lernübersicht"
untertitel: "Curiosity – Vom Mars zur mobilen Robotik"
tags: [Curiosity, Mobile Robotik, Naturwissenschaften, GalaxyRVR]
---

# Wie kann Curiosity trotz Verschleiß weiterforschen?

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

\setstretch{1.10}\renewcommand{\arraystretch}{1.12}\setlength{\parskip}{4pt}

**Einstieg ohne Rover.** Der Entwurf V0.2 sieht Papier und Taschenrechner vor. Mit C01 beginnen oder eines der Pilotmodule C05 und C11 wählen (Codex 2026).

| Abschnitt | Module | Leitfrage |
|:------------------|:-----------------------------|:-------------------------|
| I · Fortbewegung auf dem Mars | C01 Mission und System, C02 Rocker-Bogie-Fahrwerk, C03 Motoren und Antrieb | Wie kommt das Rad über einen Stein, ohne den Antrieb zu überlasten? |
| II · Energie und Wahrnehmung | C04 Energieversorgung, C05 Trägheitsmessung, C06 Kameras und Bilder | Warum ändert sich das Sensorsignal bei gleichbleibender Neigung? |
| III · Intelligentes Handeln | C07 Navigation, C08 Funk und Telemetrie, C09 Autonomie und Regelung | Was passiert, wenn der Rover Daten sendet, aber das Bild eingefroren ist? |
| IV · Forschen und Überleben | C10 Arm und Bohrer, C11 Instrumente, C12 Langzeitbetrieb und Verschleiß | Was verrät die Probe „John Klein“ über früheres Wasser? Was bleibt offen? |

**Abschluss C12.** Foto im Stand oder Fahrt zur Bohrstelle? Erkenntnisgewinn, Energie und Verschleiß abwägen. Nach einem Sensorausfall neu entscheiden.

**Optionale Versuche am GalaxyRVR** (Codex 2026, Unger 2026)

| Wahrnehmen, Fahren und Stoppen | Messen und Entscheiden |
|:-----------------------------------|:-----------------------------------|
| MR-01 · Karton und Stoff (C05, C07) | MR-06 · Spurabweichung (C05, C09) |
| MR-02 · Fehlersperre (C09, C12) | MR-07 · Energie je Strecke (C04, C12) |
| MR-03 · Wegschätzung (C02, C03) | MR-08 · Bildalter (C06, C08) |
| MR-04 · Tempo unter Last (C03) | MR-09 · Freie Durchfahrt (C07, C09) |
| MR-05 · Auslauf nach Stopp (C07, C09) | MR-10 · Ziel verfolgen (C06, C09) |

**Heute am Rechner.** `make fehlerfaelle` prüft F1 bis F3 am Uno-Modell.

> [!warning] Keine Fahrfreigabe
>
> Nach Reset kann der Rover selbst anfahren. Den Antrieb sichern.

# Quellen

Codex (2026). [Lernweg Curiosity V0.2](Anforderungsauftrag-Curiosity-V0.2.md), C01–C12 und [Prüfprotokoll](README.md). GPT-6, OpenAI.

Unger, J. (2026). [Firmware-Auftrag V0.2](Anforderungsauftrag-V0.2.md), [Praxisheft](GalaxyRVR-Praxis.md) und [Messblatt MR-01](../../messungen/README.md).
