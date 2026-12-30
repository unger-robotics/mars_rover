---
titel: "Mars-Rover · Lernübersicht"
untertitel: "Vom Sensorsignal zur eigenen Fahrentscheidung"
tags: [Robotik, Fahrzeugtechnik, Lernweg]
---

# Welcher Versuch beantwortet meine Frage?

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

**Heute am Rechner.** Mit `make fehlerfaelle` im Projektordner F1 bis F3 am Uno-Modell prüfen. Was passiert, wenn das erste Echo fehlt? Beide Motorbefehle müssen null bleiben, auch wenn der Messwert zurückkehrt.

| Lernschritt | Aufgabe und Nachweis [KI-Ergänzung] | Versuch |
|:------------------|:----------------------------------------|:----------|
| 1 · Wahrnehmen | Karton und Stoff vergleichen. Bei Ultraschall den Fehler in mm, bei IR die Treffer je Seite zählen. | MR-01 |
| 2 · Stoppen | Messfehler auslösen. Sperre, Rückkehr des Signals und Reset auseinanderhalten. | MR-02 |
| 3 · Fahren | Geschätzten und gemessenen Weg vergleichen. Fahrstufe, Tempo, Auslauf und Spurabweichung bestimmen. | MR-03 bis MR-06 |
| 4 · Messen | Energie aus Strom, Spannung und Zeit bestimmen. Am Display Bildalter und Aussetzer prüfen. | MR-07, MR-08 |
| 5 · Entscheiden | Eine freie Durchfahrt belegen. Beim Folgen den gewählten Gegenstand von einem näheren Hindernis unterscheiden. | MR-09, MR-10 |

**Rechenprobe zu MR-01 [KI-Ergänzung].** Bei 200 mm Referenz ergeben 198, 201, 202 und 203 mm einen Median von 201,5 mm. Der Sensor überschätzt den Abstand um 1,5 mm. Fehlt beim fünften Versuch das Echo, beträgt der Ausfallanteil 20 %.

**Geplant in V0.2.** AP0 bis AP3 führen vom Aufbau zum Livebild. AP4 bringt die Handfahrt. AP5 und AP6 ergänzen Assistenz und Messlabor. AP7 und AP8 behandeln Ausweichen und Folgen. AP9 erweitert die Bildauswertung. AP10 prüft das Zusammenspiel.

> [!warning] Vor dem Versuch am Rover
>
> Die vorhandene Firmware kann nach Reset selbst anfahren. Antrieb sichern. Keine Fahrfreigabe. Die Prüfungen am Fahrzeug stehen aus.

**Zum Nachlesen** · [Praxisheft](GalaxyRVR-Praxis.md) · [Messblatt](../../messungen/README.md) · [Prüfprotokoll](README.md) · [Modulplan V0.2](Anforderungsauftrag-V0.2.md)
