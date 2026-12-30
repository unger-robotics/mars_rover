# 📜 CHANGELOG (Änderungsprotokoll)

Alle bemerkenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

Das Format orientiert sich an [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) und die Versionierung folgt **SemVer** (Major.Minor.Patch).

---

## [Unreleased]

### Fahrwerk und Konstruktion am 30.12.2026

- [Unabhängige Lernstudie](cad/README.md) mit FreeCAD, STEP, drei A3-Zeichnungen, FEM und Netzstudie am linken Rocker ergänzt.
- [Interaktive Fahrt](https://www.messlabor.cloud/mars-rover-simulation.html), Offline-Fassung sowie Blender-Szene und Film zeigen drei Hindernisse und sechs Radlasten.
- Eigene Schwingen- und Chassisvariante mit [Lizenzhinweisen](cad/LICENSE.md) und [Prüfbericht](cad/Test/Pruefbericht.json). Maße und Material am Fahrzeug sind noch offen.

### Dokumentation und Planung am 30.12.2026

- [Curiosity – Vom Mars zur mobilen Robotik V0.2](docs/projekt/Anforderungsauftrag-Curiosity-V0.2.md) mit vier Lernabschnitten, zwölf Modulen und 36 offenen Prüffällen aufgenommen. Die [Vorfassung V0.1](docs/projekt/Anforderungsauftrag-Curiosity-V0.1.md) bleibt zum Vergleich erhalten.
- [Firmware-Auftrag V0.2](docs/projekt/Anforderungsauftrag-V0.2.md) mit zwölf Entscheidungen, elf Arbeitspaketen und 20 offenen Abnahmekriterien ergänzt. Der separate Stand V0.1 bleibt erhalten.
- [Benutzerinfo](docs/projekt/Benutzerinfo.md), [Entwicklerinfo](docs/projekt/Entwicklerinfo.md) und [Lernübersicht](docs/projekt/Lernübersicht_eine-seite-din-a4.md) um den Lernweg ergänzt. Die [Dokumentation](docs/README.md) verlinkt alle zwölf Module auf GitHub und in Doxygen.
- `make curiosity` setzt den Lernauftrag. `make doku` baut HTML und die sechs aktuellen PDFs. `make lernuebersicht` prüft das Lernblatt auf genau eine DIN-A4-Seite. Die Fahrfirmware bleibt in dieser Dokumentationsrunde unverändert.

### Fahrprofile und historische Beispiele am 30.12.2026

- XIAO Release und Debug mit gemeinsamer Fahrlogik, LEDC, Wire und separater Pinbelegung gebaut. F4 sperrt bei gemeldeten PWM-Fehlern.
- 22 übergangene Sensorergebnisse und zwei Formatwarnungen behoben. Die IR-Diagnose des Uno ist implementiert. Alle elf Beispiele linken einzeln.
- [Prüfprotokoll](docs/projekt/README.md) mit 95 lokalen Testläufen und [Anforderungsauftrag V0.1](docs/projekt/Anforderungsauftrag-V0.1.md) für das geplante eigene Dashboard ergänzt. Keine Geräteabnahme.

### Konventionen am 30.12.2026

- 36 Bezeichner in der Firmware umbenannt und die Aufrufe in Tests, Beispielen und Lektionen angepasst. Externe Sketches benötigen die [neuen Namen](docs/projekt/README.md).
- Die öffentlichen Schnittstellen sind am Header dokumentiert. Alle 22 Doxygen-Warnungen sind behoben. `make konventionen` besteht mit unveränderten Regeln.
- Vier zusätzliche Tests für PID, Odometrie, PWM und Fahrtrichtung erhöhen die Zahl der Rechnertests auf 27. Die Uno-HEX-Dateien für Release und Debug sind vor und nach der Umbenennung jeweils identisch.

### Sensorfehler am 30.12.2026

- F1 bis F3 sperren den Antrieb bis zum Reset. Die Firmware prüft die MPU6050 einschließlich vollständiger I²C-Pakete. Fehlende und unplausible Ultraschallechos verwerfen den gespeicherten Abstand.
- Vor und während der Wende prüft die Firmware die Sensoren erneut. Die Hauptschleife verwendet die Geschwindigkeiten und Abstandsgrenze aus `Config.h`.
- Zum Abschluss der Fehlerkorrektur bestanden 23 Rechnertests bis zur SoftPWM-Schnittstelle. `make fehlerfaelle` wiederholt F1 bis F3. [Prüfprotokoll](docs/projekt/README.md)

### Projektprüfung am 29.12.2026

- Elf Einzelprogramme aus `test/` nach [examples](examples/README.md) sortiert. Sechs Board- und Sensorbeispiele lassen sich separat bauen. Die bisherigen Fahrversuche bleiben als Referenz erhalten.
- [Rechnertests](test/host/rover_test.cpp), [Praxisheft](docs/projekt/GalaxyRVR-Praxis.md), [Messvorlage](messungen/README.md) und den [Abgleich der vier Leitfäden](docs/projekt/README.md) ergänzt.
- Pinangaben und Roadmap an den aktuellen Stand angepasst. Die Fahrfirmware bleibt unverändert. Das Prüfprotokoll beschreibt drei offene Fehlerreaktionen und die Build-Probleme beider XIAO-Fahrprofile.

### 🩹 Behoben (Fixed)

* **Wende ohne Zeitgrenze:** `performTurn180()` drehte bei ausbleibender Gierrate (blockierte Räder, IMU-Ausfall) unbegrenzt weiter. Die Drehphase wird jetzt auf Höchstdauer (`Config::TurnTimeoutMs`), Drehfortschritt (`Config::TurnMinProgressDeg` innerhalb von `Config::TurnStallTimeoutMs`) und gültige Messwerte überwacht.
* **Weiterfahrt nach Kippen in der Wende:** Nach Überschreiten der Kippgrenze kehrte die Wende zurück und die `loop()` fuhr normal weiter. Jeder Abbruch der Wende stoppt jetzt die Motoren und sperrt den Wiederanlauf bis zum Reset.

### 🔄 Geändert (Changed)

* `performTurn180()` liefert ein `ManeuverResult`. Die Grenzwerte der Wende stehen in `Config.h` und sind vorläufig: am Rover nachmessen.
* **README:** Sicherheitsverhalten der Wende beschrieben, Aussagen zum Non-Blocking-Design an den Code angepasst, Links zu Roadmap und Doxygen sowie Ordnerstruktur korrigiert.

### ➕ Hinzugefügt (Added)

* **`docs/Robotik-Engineering/`:** neun Notizen zum Ausbau (Raspberry Pi 5, ROS 2, Kamera, Mapping, Chassis), bisher nur auf dem Zweig `feature/phase2-interaction`. Dessen übrige Änderungen stehen seit `485aefe` bereits in `main`.

---

## [1.2.0] - 2025-11-25

### 🚀 Phase 1 Finalisierung (Stabilisierung & Doku)

Dieses Release markiert den Abschluss von Phase 1. Der Rover fährt nun stabil geradeaus, kompensiert mechanische Defizite und führt präzise Wenden aus.

### 🎁 Hinzugefügt (Added)

* **Feed-Forward Bias:** Einführung von `BIAS_TRIM` in `DriveAssistant`, um den mechanischen Rechtsdrall (Hardware-Asymmetrie) statisch auszugleichen.
* **Inertia-Kompensation:** Die Funktion `performTurn180` berücksichtigt nun die Massenträgheit des Chassis und stoppt die Motoren bereits bei **177,9°**, um exakt auf 180° auszurollen.
* **Didaktische Dokumentation:** Vollständige Doxygen-Kommentierung (`@safety`, `@unit`, `@hardware`) inkl. LaTeX-Formeln für `DriveAssistant`, `PidController` und `main.cpp`.

### 🔄 Geändert (Changed)

* **PID-Tuning:** Aggressivität drastisch reduziert ($K_p$ von 2.0 auf **0.6**, $K_d$ auf 0.0), um das "Zittern" (Oszillation) auf hartem Untergrund zu eliminieren.
* **Deadzone-Logik:** Der Regler führt nun einen **Reset** durch, wenn er sich in der Totzone befindet, anstatt den Input nur zu ignorieren. Dies verhindert "Integral Windup" (Geister-Drift).
* **Sensitivität:** Deadzone-Schwellenwert von 3.0°/s auf **0.3°/s** gesenkt, um auch feine Drift-Bewegungen zu erfassen.

### 🩹 Behoben (Fixed)

* **Oszillation:** Starkes Rütteln der Motoren bei Geradeausfahrt behoben.
* **Drift:** Konstanter Rechtsdrall durch Kombination aus Bias-Trimmung und PID-Regelung korrigiert.
* **Overshoot:** Wende-Manöver dreht nicht mehr über das Ziel ( > 180°) hinaus.

---

## [1.1.0] - 2025-11-22

### 🎁 Hinzugefügt (Added)

* Einführung der **bedingten Kompilierung** in `src/main.cpp`
  (`#if defined(ARDUINO_ARCH_ESP32) || defined(ARDUINO_ARCH_ESP32S3)`), um STL-Code (`<vector>`) nur auf ressourcenstarken ESP32-Plattformen zu aktivieren.
* Neuer **PYTHONPATH-Workaround** über `extra_scripts = pre:add_python_path.py`, um den `intelhex`-Importfehler in der PlatformIO-Umgebung unter macOS zu umgehen.

### 🔄 Geändert (Changed)

* `platformio.ini`: Der Build-Flag für die `xiao_esp32s3`-Umgebung wurde auf den unterstützten Standard **`-std=gnu++2a` (C++20)** zurückgesetzt (zuvor fehlerhafter Versuch mit C++23).
* `src/main.cpp`: Die Dummy-Funktion `verarbeiteDaten_AVR_Dummy()` wurde für die `uno`-Umgebung ergänzt, um STL-freien Code zu bieten und Kompilierungsfehler bei fehlender `<vector>`-Unterstützung zu vermeiden.

### 🩹 Behoben (Fixed)

* **Fataler Fehler:** `fatal error: vector: No such file or directory` in der `uno`-Umgebung durch saubere Trennung von STL- und Nicht-STL-Code per bedingter Kompilierung behoben.
* **Build-Fehler:** `error: 'class HardwareSerial' has no member named 'printf'` in der `uno`-Umgebung durch plattformspezifische `Serial.print`/`Serial.printf`-Logik behoben.
* **Upload-/Toolchain-Fehler:** `ModuleNotFoundError: No module named 'intelhex'` auf macOS durch explizite Installation (`pip install intelhex --user --break-system-packages`) und korrekte Pfad-Injektion via `add_python_path.py` behoben.

---

## [1.0.0] - 2025-11-20

### 🎁 Hinzugefügt (Added)

* Initialer Release der Firmware mit **Schichten-Architektur** (HAL, Logic, Application).
* Erste Implementierung des Motor-Antriebsstrangs (`HAL::Motor`, `Logic::Motion`).
* Definition der `platformio.ini` mit zwei Environments: `uno` und `xiao_esp32s3`.
* Einführung der Basisdokumentation (`README.md`, `CONTRIBUTING.md`).

### 🩹 Behoben (Fixed)

* Upload-Port-Konflikt auf dem Uno durch explizite Konfiguration von `upload_port` in der `platformio.ini` behoben.
