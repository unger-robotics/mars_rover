---
title: "GalaxyRVR · Mars-Rover mit Arduino Uno"
file: "README.md"
kanban.board: "Mars Rover"
---

# GalaxyRVR · Mars-Rover mit Arduino Uno

**[Dokumentation](docs/README.md) · [Benutzerinfo](docs/projekt/Benutzerinfo.md) · [Entwicklerinfo](docs/projekt/Entwicklerinfo.md) · [Lernübersicht auf einer DIN-A4-Seite](docs/projekt/Lernübersicht_eine-seite-din-a4.md) · [PDF-Downloads](#pdf-downloads-im-messlabor)**

**Heute verfügbar.** Die Fahrfirmware für Uno und den alternativen XIAO-Aufbau regelt die Geradeausfahrt, schätzt den Weg und überwacht eine 180°-Wende. Die 95 lokalen Testläufe prüfen die Software am Rechner. Der Fahrzeugtest steht aus.

**[Lernweg Curiosity V0.2](docs/projekt/Anforderungsauftrag-Curiosity-V0.2.md).** Wie kann ein Rover trotz Verschleiß weiterforschen? Der Entwurf verbindet mobile Robotik und Naturwissenschaften in zwölf Modulen. Für das geplante Selbststudium genügen Papier und Taschenrechner. Die Lernhefte stehen noch aus.

**[Firmware und Dashboard V0.2](docs/projekt/Anforderungsauftrag-V0.2.md).** Ein eigenes Safari-Dashboard soll auf iPhone, iPad und Mac ein Livebild zeigen. Über das Dashboard soll der Fahrer selbst steuern, Hindernisse umfahren lassen oder ein Ziel zum Folgen auswählen. Der Firmware-Auftrag enthält elf Arbeitspakete und 20 offene Abnahmekriterien. [V0.1](docs/projekt/Anforderungsauftrag-V0.1.md) bleibt zum Vergleich erhalten.

**Jetzt ausprobieren.** [MR-01 · Karton und Stoff vergleichen](docs/projekt/GalaxyRVR-Praxis.md) prüft im Stand, wie Abstand und Zielmaterial die Erkennung durch Ultraschall und Infrarot beeinflussen. [Messvorlage](messungen/README.md) · [Prüfprotokoll](docs/projekt/README.md) · [Roadmap](docs/steam/Roadmap.md)

> **Der Rover kann nach dem Einschalten oder einem Reset selbstständig anfahren.** Die aktuelle Fahrfirmware sperrt beide Antriebsseiten nach einem erkannten Fehler bis zum Reset. Der Entwurf für das Dashboard sieht auch nach dem Neustart eine bewusste Freigabe vor. Die Wirkung am Fahrzeug ist noch offen. Für den Einstieg den Rover gegen Losfahren sichern und nur die [Sensorbeispiele](examples/README.md) nutzen.

## Fahrwerk und Konstruktion

[![Der sechsrädrige Mars-Rover überfährt das erste Hindernis. Die Pfeile zeigen die Radlasten.](docs/images/mars-rover-blender.jpg)](https://www.messlabor.cloud/mars-rover-simulation.html)

**[Fahrwerk im Messlabor simulieren](https://www.messlabor.cloud/mars-rover-simulation.html)** · [Film · 14 s](https://www.messlabor.cloud/assets/mars-rover-film.mp4) · [Projektkarte](https://www.messlabor.cloud/#mars-rover)

Links steigt ein Rad auf ein 25 mm hohes Hindernis. Die Schwinge dreht sich um 8,4°, das Chassis nur um 4,1°. Vergleiche in der Simulation alle sechs Radlasten und halte die Fahrt bei 684 mm an. Dafür brauchst du keine Hardware.

Die [unabhängige Lernstudie](cad/README.md) nutzt eigene Blechkonturen. Alle Kräfte, Spannungen und Winkel sind berechnet. Maße und Material am Fahrzeug sind noch ungeprüft. Die Studie hat keine Fertigungsfreigabe.

[FreeCAD](cad/Mars-Rover.FCStd?raw=true) · [STEP](cad/Mars-Rover.step?raw=true) · [Drei A3-Blätter](cad/Mars-Rover-Zeichnung-A3.pdf) · [FEM](cad/README.md#was-gerechnet-ist) · [Blender](cad/Blender/) · [Offline-Simulation](cad/Simulation/Mars-Rover-Simulation.html?raw=true) · [Lizenz und Herkunft](cad/LICENSE.md)

## PDF-Downloads im Messlabor

Ein Klick auf einen Titel startet den PDF-Download aus dem Messlabor. Für den Einstieg genügt die einseitige Lernübersicht. Die beiden Aufträge in V0.1 stehen zum Vergleich im Archiv.

| Aktuelle Ausgabe | Seiten | Archiv |
|---|---:|---|
| [Lernübersicht](https://www.messlabor.cloud/mars-rover/pdf/lernuebersicht.pdf) | 1 | — |
| [Benutzerinfo](https://www.messlabor.cloud/mars-rover/pdf/benutzerinfo.pdf) | 4 | — |
| [Entwicklerinfo](https://www.messlabor.cloud/mars-rover/pdf/entwicklerinfo.pdf) | 5 | — |
| [GalaxyRVR-Praxis](https://www.messlabor.cloud/mars-rover/pdf/galaxyrvr-praxis.pdf) | 5 | — |
| [Firmware-Auftrag V0.2](https://www.messlabor.cloud/mars-rover/pdf/firmware-v0-2.pdf) | 18 | [Firmware V0.1 · 8 Seiten](https://www.messlabor.cloud/mars-rover/pdf/firmware-v0-1.pdf) |
| [Curiosity-Lernweg V0.2](https://www.messlabor.cloud/mars-rover/pdf/curiosity-v0-2.pdf) | 21 | [Curiosity V0.1 · 12 Seiten](https://www.messlabor.cloud/mars-rover/pdf/curiosity-v0-1.pdf) |

Für relative Links auf Quellcode, Messvorlagen und Markdown-Dateien die PDFs im vollständigen Repository unter [`docs/projekt/`](docs/projekt/) öffnen.

## Wenn der Rover stehen bleibt

Im seriellen Monitor mit 115200 Baud erscheint die Fehlerkennung. Bei F1 bis F4 setzt die [Fahrsteuerung](src/main.cpp) die PWM-Befehle auf **0/0**. Der Rover kann ausrollen. Auch nach Rückkehr gültiger Daten bleibt er gesperrt. Vor dem Reset die Ursache klären und den Rover sichern.

| Meldung | Auslöser | Am gesicherten Aufbau prüfen |
|:---|:---|:---|
| F1 · IMU | MPU6050 fehlt, liefert unvollständige Daten oder fällt im Betrieb aus | Zusatzsensor, I²C-Verbindung, Adresse und Stillstand während der Kalibrierung |
| F2 · Kein Echo | Die Echomessung liefert 0 µs | Ausrichtung, Anschluss D10 und eine ebene Testfläche in Reichweite. Auch bei freier Strecke kann ein Echo fehlen. |
| F3 · Ungültiger Abstand | Der Puls liegt außerhalb der Prüfgrenzen, etwa bei einem Ziel zu nah am Sensor | Nahbereich und freie Sicht des Sensors. Die vorige Fernmessung wird verworfen. |
| F4 · PWM-Ausgabe | Der Servotreiber oder ein Motor-PWM-Kanal meldet einen Fehler | Board, Pinbelegung und verfügbare PWM-Kanäle. Der Treiber kennt die tatsächliche Radbewegung nicht. |

## Erste Prüfung am Rechner

Im Verzeichnis mit `platformio.ini` genügen GNU Make und ein C++-Compiler mit C++17 und C++20. Für das Uno-Modell allein reicht C++17 mit `make test-uno`.

```bash
make test
make fehlerfaelle
```

`make test` führt **95 lokale Testläufe** aus. Das Uno-Modell besteht 29, das XIAO-Modell 31 und die fünf historischen Programme zusammen 35. `make fehlerfaelle` wiederholt F1 bis F3 am Uno-Modell. Die Simulation ersetzt die Elektronik und prüft die Befehle der echten Fahrlogik und Treiber.

**Eigene Sketches anpassen.** Die öffentlichen C++-Namen haben sich geändert. Für die linke und rechte Motorgruppe heißt der Aufruf jetzt `HAL::Motor::set_pwm(links, rechts)`, für die Gierrate `HAL::Sensor::get_yaw_rate_dps()`. Die [Umbenennungstabelle im Prüfprotokoll](docs/projekt/README.md) enthält alle bisherigen und neuen Aufrufe.

## Welches Programm leistet was?

| Variante | Stand |
|:---|:---|
| [Eigene Fahrfirmware](src/main.cpp) | Geradeausfahrt mit Gierratenkorrektur, Wegschätzung und überwachte 180°-Wende. Benötigt eine zusätzliche MPU6050. Die IR-Eingänge dienen der Uno-Diagnose. |
| [XIAO ESP32S3](platformio.ini) | Dieselbe Fahrlogik in Release und Debug mit ESP32-Treibern. Eigener Aufbau erforderlich. Die ESP32-CAM des Bausatzes hat eine andere Aufgabe. |
| [Elf Einzelprogramme](examples/README.md) | Sechs Board- und Sensorbeispiele, vier Fahrversuche und eine Gesamtdiagnose. Alle lassen sich getrennt bauen. |
| [Eigenes Dashboard](docs/projekt/Anforderungsauftrag-V0.2.md) | Geplant mit Livebild, Handfahrt, Assistenz, Ausweichen und Objektfolge. Die [Bedienbeispiele von SunFounder](https://docs.sunfounder.com/projects/galaxy-rvr/de/latest/quick_start/quick_start_robopilot.html) dienten als Anregung. |

## Curiosity – Vom Mars zur mobilen Robotik

| Abschnitt im Lernweg | Leitfrage |
|:---|:---|
| I · C01–C03 · Fortbewegung auf dem Mars | Wie wirken Gelände, Schwerkraft und Antrieb am Rad zusammen? |
| II · C04–C06 · Energie und Wahrnehmung | Wann täuscht eine Beschleunigung eine andere Neigung vor? |
| III · C07–C09 · Intelligentes Handeln | Kann der Rover mit dem letzten Bild noch über die Weiterfahrt entscheiden? |
| IV · C10–C12 · Forschen und Überleben | Welche Frage zur Gesteinsschicht lässt sich noch klären, wenn eine Bohrung ausfällt? |

**Zum Einlesen** eignen sich die geplanten Pilotmodule [C05 zur Trägheitsmessung](docs/projekt/Anforderungsauftrag-Curiosity-V0.2.md#c05-sensorik-und-trägheitsmessung) und [C11 zur Probe „John Klein“](docs/projekt/Anforderungsauftrag-Curiosity-V0.2.md#c11-wissenschaftliche-instrumente). In [C12](docs/projekt/Anforderungsauftrag-Curiosity-V0.2.md#c12-langzeitbetrieb-und-verschleiß) geht es um die Wahl zwischen einer Aufnahme im Stand und der Fahrt zu einer neuen Bohrstelle. Was ändert sich, wenn ein Sensor ausfällt?

## Wie ist die Firmware-Entwicklung aufgeteilt?

| Etappe | Prüffähiges Ziel im Entwurf |
|:---|:---|
| AP0 bis AP3 | Aufbau prüfen, Antrieb nach Reset sperren, lokale Kommunikation und Livebild mit Status auf allen drei Geräten. |
| AP4 | Erste eigenständig abnehmbare Handfahrt mit Abstandsschutz. Loslassen löst einen Stopp aus. |
| AP5 und AP6 | Geschwindigkeitsbegrenzung und lokaler CSV-Export sind getrennt bewertbar. |
| AP7 und AP8 | Bei belegtem Freiraum ausweichen oder einem markierten Ziel folgen. Bei Zielverlust und unklarem Weg stoppen. |
| AP9 und AP10 | Visuelle Zielauswahl ausbauen und die Kernfunktionen gemeinsam prüfen. Die KI-Untersuchung bleibt optional. |

MR-01 bis MR-10 sind optionale Versuche am GalaxyRVR. Die [Lernübersicht](docs/projekt/Lernübersicht_eine-seite-din-a4.md) ordnet sie den Lernmodulen zu. Die [Roadmap](docs/steam/Roadmap.md) nennt die Voraussetzungen am Fahrzeug. Für beide Entwürfe stehen Umsetzung und Abnahme aus.

**[Arbeitsplan zur KI-Auswertung am GalaxyRVR](docs/projekt/Arbeitsplan-KI-GalaxyRVR.md) (Entwurf).** Am Beispiel von MR-01 zeigt der Plan, wie sich die Vorschläge der KI anhand der Rohmesswerte unabhängig prüfen lassen. Die KI erhält kein Fahrrecht.

[KI-Planung für Roboterarm, Mars-Rover und AMR · Kurzfassung V0.2](docs/projekt/Gesamtuebersicht-KI-Robotik-V0.2.md)

## Fahrprogramm

1. **Hardware.** [Motor](src/hal/Motor.cpp) setzt die PWM-Befehle für je drei Motoren pro Seite. [Sensor](src/hal/Sensor.cpp) verarbeitet Ultraschall, Akkuspannung und MPU6050. [Actuator](src/hal/Actuator.cpp) bedient die Kameraneigung und am Uno zusätzlich das Licht.
2. **Geradeausfahrt.** [DriveAssistant](src/logic/DriveAssistant.cpp) regelt die Gierrate auf null. Vom PID-Regler ist nur der P-Anteil mit Faktor 0,6 aktiv. Der Trimm von 5 erzeugt ohne weitere Korrektur die Sollwerte 95 und 105. Die PWM-Zahlen sind keine gemessenen Geschwindigkeiten.
3. **Wegschätzung.** [Odometry](src/logic/Odometry.h) schätzt den Weg aus Zeit, Akkuspannung und integriertem Gierwinkel. Die Referenz beträgt 30,40 cm/s bei 8,08 V. Das Programm misst keine Radumdrehungen.
4. **Entscheidung.** [Die Hauptschleife](src/main.cpp) prüft zuerst die IMU und den Status der Frontmessung. Bei einem gültigen Abstand unter 15 cm stoppt der Rover. Nach 500 ms prüft er beide Sensoren erneut und dreht nur, wenn das Hindernis weiterhin zu nah ist. Die Grenzwerte und Fahrgeschwindigkeiten stehen in [Config.h](include/Config.h).

Der [Sensortreiber](src/hal/Sensor.h) misst beim ersten Aufruf und danach frühestens alle 100 ms. Er wartet mit einem Zeitlimit von 18 ms auf das Echo. Zwischen zwei Messungen verwendet er den letzten Status. Ein Fehlversuch macht den Abstand sofort ungültig. Eine Störung zwischen zwei Abfragen kann erst bei der nächsten Messung erkannt werden.

### Überwachung der Wende

`perform_turn_180()` überwacht die Sensoren auch während der Drehung. Die Drehphase endet ab einem integrierten Winkelbetrag von 177,5°. Die verbleibenden 2,5° sind eine Annahme für den Auslauf. Die Grenzen sind vorläufig.

| Abbruch | Vergleich in der Drehphase | Parameter |
|:---|:---|:---|
| Kein Fortschritt | Mehr als 800 ms ohne weiteren Zuwachs um mindestens 5° gegenüber der letzten Marke | `TurnStallTimeoutMs`, `TurnMinProgressDeg` |
| Zeitgrenze | Mehr als 5 s | `TurnTimeoutMs` |
| Kippen | Betrag der Längsneigung über 60° | `TurnMaxPitchDeg` |
| Sensorfehler | IMU-Aktualisierung fehlgeschlagen oder Echo ungültig | `check_sensors` · F1 bis F3 |

Bei einem Abbruch gibt `perform_turn_180()` nach dem Stoppbefehl den Grund als `ManeuverResult` zurück. Die Hauptschleife sperrt weitere Fahrt bis zum Reset und wiederholt die Fehlermeldung. Auch nach einem Reset müssen Initialisierung, Kalibrierung und Sensorprüfung erneut gelingen.

## Anschlüsse am Uno

[Pinzuordnung im Code](include/Pins.h) · [Shield-Handbuch](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_galaxy_shield.html) · [Fahrlektion](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/arduino/lesson5_car_move.html) · [Spannungsmessung](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/arduino/lesson11_solar_panel.html)

| Funktion | Pin im Projekt | Hinweis |
|:---|:---|:---|
| Motor links | D2 vorwärts, D3 rückwärts | Softwarezuordnung |
| Motor rechts | D5 vorwärts, D4 rückwärts | Softwarezuordnung |
| Kamera-Neigung | D6 | Servo |
| IR links / rechts | D8 / D7 | Digitale Hindernismeldung bei LOW |
| Ultraschall | D10 | Trigger und Echo teilen sich eine Leitung |
| RGB | D12 / D13 / D11 | Rot, Grün, Blau |
| Akku | A3 | Spannung über Teiler, kein Stromsensor |
| Zusätzliche MPU6050 | A4 / A5 | SDA / SCL, erwartete Adresse 0x68 |
| ESP32-CAM | D0 / D1 | Gemeinsame serielle Schnittstelle mit USB, Modusschalter beachten |

Die Motorseiten stehen im Shield-Text umgekehrt zur Fahrlektion und zu `Pins.h`. Vor dem ersten Fahrversuch beide Gruppen und deren Drehsinn einzeln am gesicherten Aufbau prüfen. Die frontalen IR-Module liefern keinen Nachweis für eine Absturzsicherung.

## Alternativer Aufbau mit dem XIAO ESP32S3

**Entwurf für die Bauprobe, am Fahrzeug ungeprüft.** Der XIAO braucht eine eigene Beschaltung. Keine 5-V-Signale direkt an die GPIOs legen. Vor dem Anschluss Pegelanpassung, Spannungsteiler und Motorfreigabe anhand des [Prüfprotokolls](docs/projekt/README.md) prüfen.

| Aufgabe | XIAO-Anschluss laut [Pins.h](include/Pins.h) |
|:---|:---|
| Motor links vorwärts / rückwärts | D1 / D3 |
| Motor rechts vorwärts / rückwärts | D8 / D9 |
| MPU6050 | D4 / D5 für SDA / SCL |
| Ultraschall | D10, Trigger und Echo gemeinsam |
| Kameraservo | D7 bei USB-CDC |
| Spannung | A0 mit einem Drittel der Akkuspannung |
| IR und RGB | In diesem Profil unbelegt |

## Verzeichnisse

| Ort | Inhalt |
|:---|:---|
| [src](src/) und [include](include/) | Anwendung, Hardwaretreiber, Logik, Pins und Konfiguration |
| [test/host](test/host/) | Reproduzierbare Tests am Entwicklungsrechner |
| [examples](examples/README.md) | Elf getrennt baubare Einzelprogramme, nach Boards, Sensoren, Diagnose und Fahrversuchen getrennt |
| [messungen](messungen/README.md) | CSV-Vorlage und Auswertungsregeln |
| [docs/projekt](docs/projekt/README.md) und [docs/konventionen](docs/konventionen/) | Prüfbericht, Versuche und die vier Leitfäden aus [schreiben_md_pdf](https://github.com/unger-robotics/schreiben_md_pdf/tree/7edb8b388b6415de7a03ea506e2b4766c46c6655/docs/konventionen) |
| [cad](cad/) | Lernmodell, Zeichnungen, FEM, Animation, Simulation, Quellen und Prüfbericht |
| [docs/hardware](docs/hardware/), [Quellen](docs/hardware/QUELLEN.md) | Hardware-Notizen und Referenzen. Bei Widersprüchen Stand und Revision prüfen. |
| [docs/steam](docs/steam/), [Robotik-Engineering](docs/Robotik-Engineering/), [Archiv](docs/archive/) | Frühere Lernphasen, Ausbauideen zu Kamera, Pi und ROS 2 sowie Lektionscode |

## Bauen und dokumentieren

`make uno` und `make xiao` bauen je Release und Debug in GNU++17 bzw. GNU++20. `make beispiele` baut alle elf Sketches. Die Befehle laden keine Firmware auf ein Board. Der auf diesem ARM-Mac verwendete AVR-Compiler sowie die Bauproben sind im [Prüfprotokoll](docs/projekt/README.md) beschrieben.

`make konventionen` vergleicht die vier Leitfäden mit der Vorlage und prüft die Firmware mit clang-tidy und Doxygen. Am 30.12.2026 ergab der Lauf **0 Namenshinweise und 0 Doxygen-Warnungen**. Die Prüfregeln blieben unverändert. `make leitfaeden` führt nur den Vorlagenvergleich aus.

`make doku` erzeugt die HTML-Dokumentation und sechs PDFs mit der Projektvorlage `schreiben_md_pdf`. `make curiosity` baut den Lernweg V0.2 und `make auftrag` den Firmware-Auftrag V0.2. `make lernuebersicht` prüft das Lernblatt auf genau eine DIN-A4-Seite im Hochformat. Die [Entwicklerinfo](docs/projekt/Entwicklerinfo.md) nennt alle Einzelziele und Voraussetzungen.

`make html` erzeugt mit Doxygen die Startseite `docs/doxygen/html/index.html` und ergänzt fehlende Sprungziele im Buchstabenindex. Unter „Requirements“ stehen die Verweise von F1 bis F4 auf Fahrprogramm und Tests. Die HTML-Ausgabe bleibt lokal. Die sechs aktuellen PDFs und beide Archivfassungen sind in Git versioniert und im Messlabor verfügbar.

[Beitragsleitfaden](CONTRIBUTING.md) · [Änderungsprotokoll](CHANGELOG.md) · [SunFounder-Kurs auf Deutsch](https://docs.sunfounder.com/projects/galaxy-rvr/de/latest/)

## Nutzungsrechte

Eigener Code steht unter [MIT](LICENSE-MIT). Die [CAD-Lernstudie](cad/LICENSE.md) einschließlich Film und Vorschauen bleibt für die eigenen Anteile unter MIT. Für sonstige eigene Lehrinhalte gilt zusätzlich [CC BY 4.0](LICENSE-CC-BY-4.0).

[Geltungsbereiche und Ausnahmen](LIZENZ.md) · [Nutzungsrechte](docs/nutzungsrechte.md) · [Drittlizenzen und KI-Mitwirkung](DRITTLIZENZEN.md)
