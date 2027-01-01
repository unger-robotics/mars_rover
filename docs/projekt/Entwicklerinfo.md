---
titel: "Mars-Rover · Entwicklerinfo"
untertitel: "Fahrsteuerung, Lernweg Curiosity und lokale Prüfungen"
tags: [C++, PlatformIO, Curiosity, Tests, Dokumentation]
---

# Welcher Stand ist lauffähig?

**KI:** GPT-6 (Codex) · **Version:** 2027-01-02

\setstretch{1.15}\renewcommand{\arraystretch}{1.16}\setlength{\parskip}{4pt}

**Dokumentstand 1.2.** Softwarebasis ist `b65b2b8` auf `main`. Der [Firmware-Auftrag V0.2](Anforderungsauftrag-V0.2.md) plant Kameraanbindung, Dashboard und Fahrmodi M1 bis M4. Der Lernweg Curiosity hat einen eigenen Auftrag V0.2.

> [!warning] Unterschied beim Neustart
>
> Der Bestand kann nach Reset selbst anfahren. Im geplanten AP1 bleibt der Antrieb nach dem Start gesperrt. Die folgende Prüfung läuft auf dem Entwicklungsrechner ohne Fahrzeug.

**Schnellprüfung.** Im Ordner mit `platformio.ini` den Zustand mit `git status --short --branch` prüfen und `make test` starten.

**Erwartung für den dokumentierten Stand** (Codex 2026b, MR-02)

| Ziel | Testläufe | Abdeckung |
|:-----------------------|-----------:|:---------------------------------|
| `make test-uno` | 29 | Uno-Modell, Fahrlogik, Fehler und Ausgaben |
| `make test-xiao` | 31 | XIAO-Modell einschließlich LEDC-Fehlern |
| `make test-beispiele` | 35 | Fünf historische Programme mit Motorbefehlen |

`make fehlerfaelle` wiederholt F1 bis F3 am Uno-Modell. Die 95 Läufe zählen diese Wiederholungen nicht mit. Die simulierte Zeit liefert keine reale Stoppzeit.

\newpage

# Wie greifen die Module ineinander?

**Vorhandener Datenfluss** (Unger 2026a, Arbeitsstand `b65b2b8`)

| Ort | Verantwortung und Grenze |
|:------------------------|:--------------------------------------------|
| `include/Pins.h` und `include/Config.h` | Boardabhängige Anschlüsse, Stellwerte und Grenzen. Motorseiten und Pegel am jeweiligen Aufbau prüfen. |
| `src/hal/Sensor.cpp` | IMU-Paket, Echozeit und Akkuspannung prüfen. Bei ungültigem Echo den Abstand verwerfen. Ein IR-Schaltwert liefert keine Entfernung. |
| `src/logic/` | Gierrate korrigieren, Fahrbefehle aufteilen und Weg aus Spannung und Zeit schätzen. Schlupf bleibt ungemessen. |
| `src/main.cpp` | Fehler verriegeln, vor der Fahrt und innerhalb der Wende Sensoren prüfen. Blockierende Phasen sind bei AP1 zu berücksichtigen. |
| `src/hal/Motor.cpp` und `Actuator.cpp` | Motoren, Kameraservo und auf dem Uno Licht ansteuern. Der Uno kann eine tatsächliche Motorblockade über SoftPWM nicht feststellen. |
| `test/host/` | Zeit, I²C, Pins und Treiberaufrufe simulieren. Auch einen kurzen unzulässigen Impuls erkennen. |
| `examples/` | Elf Einzelprogramme mit eigenen Einstiegspunkten. Die vier Fahrversuche und die Gesamtdiagnose können Motoren starten. |

**Ein Fehlerfall zum Nachvollziehen.** Bei F3 folgt im Test auf ein gültiges Echo ein zu kurzer Puls. Vom [Sensortreiber](../../src/hal/Sensor.cpp) führt der Status über `check_sensors` zu `latch_fault` in der [Hauptschleife](../../src/main.cpp). Der [Rechnertest](../../test/host/rover_test.cpp) erwartet zwei Motorbefehle mit Wert null und die Sperre nach Rückkehr gültiger Daten.

**Abgrenzung zur Planung.** Die heutigen Fehlercodes F1 bis F4 und die geplanten Funktionen F-01 bis F-20 sind getrennte Kennungen. Beispiel F-07 betrifft künftig die Verbindungsfrist. Der Nachweis benötigt T-07 und A-07 am Kommunikationsaufbau. Einer der 95 bisherigen Testläufe kann diese Abnahme nicht ersetzen.

**Schnittstelle zum geplanten Dashboard.** Livebilder laufen zwischen Kamera und Browser. Die serielle Verbindung zum Uno trägt nur Befehl und Status. Die Entscheidung über die Motorfreigabe bleibt lokal. Die tatsächliche Schnittstelle und die Zeitgrenzen sind im Entwurf noch prüfpflichtig.

\newpage

# Wie prüfe ich den Lernweg Curiosity?

**[Curiosity – Vom Mars zur mobilen Robotik V0.2](Anforderungsauftrag-Curiosity-V0.2.md)** enthält zwölf Modulbeschreibungen mit je drei Prüffällen. Die 36 Fälle beschreiben die fachliche Abnahme künftiger Lernhefte. Alle sind offen. Die zehn MR-Versuche am GalaxyRVR sind optional (Codex 2026a, Lernkontrolle).

**Beispiel C05 · Sensorik und Trägheitsmessung** (Codex 2026a, C05)

| Kennung | Was muss nachvollziehbar sein? |
|:------------------|:----------------------------------------------------|
| C05-E · Lernziele | Die Sensoren unterscheiden und erklären, wie Bewegung die Neigungsschätzung beeinflusst. Wie fällt eine veränderte Nulllage auf? |
| C05-F · Ergebnis | Achsen mit Vorzeichen skizzieren. Winkel und Sensorsignal über der Zeit mit unabhängiger Referenz und Unsicherheit darstellen. |
| C05-T.02 · Prüfung | Bei festem Winkel eine kurze Längsbeschleunigung vorgeben. Die Zeitabschnitte vor, während und nach dem Impuls vergleichen. |
| C05-A.02 · Kriterium | Die Störung ist zeitlich markiert. Die Auswertung erklärt, weshalb eine einzelne Achse Bewegung und Neigung nicht eindeutig trennt. |

**Schnittstelle zum Firmware-Auftrag.** C08-T.02 greift MR-08 aus AP3 auf. Für die Bildserie sollen mindestens 95 % der Bilder höchstens \qty{250}{\milli\second} alt sein. Das letzte bestätigte Bild ist einzeln zu prüfen. Ab \qty{400}{\milli\second} oder bei ungewissem Höchstalter bleibt die Erneuerung der Fahrfreigabe gesperrt. Diese Ziele gelten nur für das lokale Dashboard (Unger 2026b, A-02 und Zeitgrenzen).

**Daten und Belege.** Missionsdaten, veröffentlichte Befunde, Modellwerte und eigene Messungen getrennt führen. In C11 gehören Instrument, Teilprobe und Skala zum Befund. In C12 muss auch nach dem Sensorausfall erkennbar bleiben, welche Aussage noch belegt ist. Vor der Abnahme je Fall Kennung, Eingabe, Soll, Ist, Beleg, Datum und Urteil erfassen.

**Pilotprüfung.** Nach gesonderter Freigabe mit C05 und C11 Zeitbedarf, Seitenumfang, nötige Hilfen und Fehlinterpretationen prüfen. Der Kern bleibt von Hand lösbar. Python mit Jupyter sowie C und C++ sind optionale Vertiefungen.

\newpage

# Welche Werkzeuge brauche ich?

**Lokaler Vergleichsstand vom 30.12.2026** (Codex 2026b, Unger 2026b). Die Versionsangaben beschreiben die verwendete Umgebung. Für die Rechnertests genügen GNU Make und ein C++-Compiler für C++17 und C++20.

| Bereich | Geprüfte Umgebung |
|:------------------|:----------------------------------------------------|
| Mac | macOS 27.3.1, arm64, Apple Clang 21.0.0, GNU Make 3.81, Python 3.9.6, Git 2.54.0 |
| Firmware | PlatformIO Core 6.2.0, Atmel AVR 5.3.0, Espressif 32 9.0.0 |
| Uno | GNU++17, Arduino-AVR 5.4.0, SoftPWM 1.0.1, Servo 1.3.0. Erfolgreicher Build mit temporärem AVR-G++ 15.1.0. |
| XIAO ESP32S3 | GNU++20, Arduino-ESP32 4.0.0, Xtensa GCC 15.2.0, LEDC und Wire. Separater Aufbau, keine ESP32-CAM. |
| Prüfung und HTML | clang-tidy 23.1.8, Doxygen 1.18.0, Graphviz 16.1.2 und LaTeX für Formeln |
| PDF | Pandoc 3.15, XeLaTeX aus TeX Live 2026, qpdf 12.4.4 und pdfinfo 26.12.0 |

**Firmware bauen, ohne sie zu übertragen**

```bash
make uno
make xiao
make beispiele
```

Der installierte AVR-G++ 7.3.0 für x86_64 ließ sich auf diesem ARM-Mac nicht starten. Für Uno und Beispiele bei Bedarf `AVR_BIN` auf den Ordner mit einem kompatiblen `avr-g++` setzen. Bezug, SHA-256 und Aufruf stehen im [Prüfprotokoll](README.md) unter „Bauproben ohne Upload“. Die beiden XIAO-Profile benötigen diesen Austausch nicht.

**Bei abweichenden Ergebnissen.** Das betroffene Ziel einzeln wiederholen. Board, ersten Fehler, Compiler, Abhängigkeiten und lokale Änderungen festhalten. Erst nach Klärung die anderen Ziele vergleichen. Die vier Profile stehen unter `.pio/build/`, die elf Beispiele unter `.pio/examples/build/`.

**Werkzeugpfade.** Den Pfad zu clang-tidy bei Bedarf über `CLANG_TIDY` angeben. Die Protokolle stehen unter `.pio/konventionen/`. Für die PDFs erwartet Make den Klon von `schreiben_md_pdf` unter `../../../latex/schreiben_md_pdf_github` relativ zur Projektwurzel. Mit `VORLAGE` lässt sich ein anderer Pfad angeben.

\newpage

# Wie prüfe ich eine Änderung?

Das `Makefile` prüft die [vier Leitfäden](../konventionen/Fahrzeugtechnik-Robotik-Software-und-Standards.md) gegen den Stand `7edb8b3` von `schreiben_md_pdf`.

| Ziel | Umfang |
|:---------------------------|:-------------------------------------------|
| `make leitfaeden` | Vier Dateien gegen die Git-Objekte der Vorlage prüfen. |
| `make konventionen` | Zusätzlich Namen und Schnittstellenkommentare der Fahrfirmware prüfen. Für die AVR-Header ggf. `pio pkg install -e uno` verwenden. |
| `make html` | Doxygen mit Projektseiten erzeugen. Startseite ist `docs/doxygen/html/index.html`. |
| `make curiosity` | Lernweg Curiosity V0.2 setzen und prüfen. |
| `make auftrag` und `make pdf` | Firmware-Auftrag V0.2 bzw. Praxisheft setzen. |
| `make benutzerinfo` und `make entwicklerinfo` | Handreichungen getrennt bauen. |
| `make lernuebersicht` | Lernblatt setzen und genau eine Seite im Format DIN A4 prüfen. |
| `make doku` | HTML und die sechs aktuellen PDFs erzeugen. |

**Vor dem Commit** die Auswahl mit `git diff --cached --stat` und `git diff --cached --check` prüfen. Doxygen-Ausgabe und persönliche Messreihen bleiben lokal.

# PDF-Downloads im Messlabor

**Einstieg** · [Lernübersicht](https://www.messlabor.cloud/mars-rover/pdf/lernuebersicht.pdf) · [Benutzerinfo](https://www.messlabor.cloud/mars-rover/pdf/benutzerinfo.pdf) · [Entwicklerinfo](https://www.messlabor.cloud/mars-rover/pdf/entwicklerinfo.pdf) · [GalaxyRVR-Praxis](https://www.messlabor.cloud/mars-rover/pdf/galaxyrvr-praxis.pdf)

**Aktuelle Aufträge** · [Firmware V0.2](https://www.messlabor.cloud/mars-rover/pdf/firmware-v0-2.pdf) · [Curiosity-Lernweg V0.2](https://www.messlabor.cloud/mars-rover/pdf/curiosity-v0-2.pdf)

**Archiv** · [Firmware V0.1](https://www.messlabor.cloud/mars-rover/pdf/firmware-v0-1.pdf) · [Curiosity-Lernweg V0.1](https://www.messlabor.cloud/mars-rover/pdf/curiosity-v0-1.pdf)

Die acht PDFs sind in `docs/projekt/` versioniert. Nach dem Push das Messlabor aktualisieren und die SHA-256-Prüfsummen der [Downloads](https://www.messlabor.cloud/#mars-rover) mit den Dateien aus `origin/main` vergleichen.

# Quellen

Codex (2026a). *Curiosity – Vom Mars zur mobilen Robotik.* Anforderungsauftrag V0.2, C05, C08, C11, C12 und Lernkontrolle. GPT-6, OpenAI, 30.12.2026.

Codex (2026b). [Prüfprotokoll](README.md), MR-02, Konventionen und Bauproben. GPT-6, OpenAI, 30.12.2026.

Unger, J. (2026a). [Projektquellen](../../README.md), [Buildprofile](../../platformio.ini) und [Beispiele](../../examples/README.md). Git-Stand `b65b2b8`.

Unger, J. (2026b). Mars-Rover, Entwicklungsumgebung auf dem Mac und Firmware-Auftrag V0.2. Stand 30.12.2026.
