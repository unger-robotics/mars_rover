---
titel: "Mars-Rover im Versuch"
untertitel: "SunFounder GalaxyRVR · Sensoren, Fahrlogik und Wegschätzung"
tags: [Robotik, Arduino, Messtechnik, C++]
---

# Welchen Abstand erkennt der Rover?

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

Ein heller Karton und ein dunkler Stoff können am selben Ort unterschiedliche IR-Signale auslösen. Infrarot meldet eine Schaltschwelle. Ultraschall misst die Laufzeit eines Echos (SunFounder o.\ J. b, d).

> [!warning] Erst im Stand messen
>
> Die korrigierte Firmware sperrt den Antrieb bei F1 bis F4. Nach einem Reset kann sie erneut anfahren (Codex 2026). Für MR-01 den Rover sichern und nur die einzelnen Sensorprogramme verwenden.

**MR-01 · Karton und Stoff vergleichen [KI-Ergänzung]**

1. Eine Platte mit hellem Karton, danach mit dunklem Stoff bedecken. Licht und Einstellung der IR-Module beibehalten.
2. Von der jeweiligen Sensorfront aus \qtylist{10;15;20;30}{\centi\metre} markieren. Die Platte jeweils senkrecht zur Blickrichtung des Sensors ausrichten.
3. Mit `ultraschall` pro Abstand und Material fünfmal Pulsdauer und Abstand erfassen. Bei „Kein Echo“ die Messfelder leer lassen und den Ausfall zählen.
4. Mit `ir` die Reihe für links und rechts getrennt wiederholen. Die Platte dazwischen entfernen. LOW meldet ein Hindernis (SunFounder o.\ J. b).

**Auswertung.** Vom Median der gültigen Ultraschallwerte den Referenzabstand abziehen. Ein positiver Fehler bedeutet, dass der Sensor den Abstand überschätzt. Bei IR die LOW-Meldungen pro fünf Versuchen zählen. Für jede Kombination aus Abstand und Material die Ausfälle separat angeben. Ohne gültige Werte bleibt der Fehler offen.

\newpage

# Wann sperrt die Firmware den Antrieb?

Die eigene Uno-Firmware wertet vorne den Ultraschall aus und verwendet eine zusätzliche MPU6050 für Neigung und Gierrate. Einen IR-Zustand fragt die Hauptschleife bisher nicht ab (Unger 2026a, `main.cpp`, `Sensor.cpp`).

**MR-02 · Fehler am Rechner nachstellen**

`make fehlerfaelle` prüft das Fahrprogramm mit simulierten Eingängen. Die Tabelle vergleicht den ursprünglichen Stand mit der lokalen Korrektur. Angegeben sind die PWM-Befehle für links und rechts. Die Radbewegung wurde nicht gemessen (Codex 2026, F1 bis F3).

| Fall | Eingabe | Vorher | Nachher |
|:-----|:----------------------------------------|----------:|----------:|
| F1 | MPU6050 fehlt beim Start | 95 / 105 | 0 / 0 |
| F2 | Kein vollständiges Echo | 95 / 105 | 0 / 0 |
| F3 | Nahes Echo nach Fernmessung | 95 / 105 | 0 / 0 |

**F1 · IMU.** Der Start erfordert eine erfolgreiche Geräteprüfung und Kalibrierung. Bei einem I²C-Fehler oder weniger als 14 Bytes pro Messpaket sperrt die Firmware den Antrieb. Auch die laufende Wende bricht ab (Codex 2026, F1\_KAL und F1\_WENDE).

**F2 und F3 · Ultraschall.** Früher ersetzte die Firmware ein ausgebliebenes Echo durch \qty{999}{\centi\metre}. Ein Puls von \qty{100}{\micro\second} ergab \qty{1.715}{\centi\metre} und ließ den alten Wert von \qty{34.3}{\centi\metre} stehen. Jetzt verwirft der Treiber in beiden Fällen die Distanz. Die nächste Abfrage ist frühestens nach \qty{100}{\milli\second} fällig (Codex 2026, `ultrasonic_update`).

**F4 · PWM-Ausgabe.** Die Software sperrt auch bei gemeldeten Fehlern der Servo- oder Motorausgabe. Die elektrische Wirkung ist am Aufbau zu prüfen (Codex 2026).

**Wiederanlauf.** Auch nach Rückkehr gültiger Signale bleiben beide Befehle auf null. Vor einem Reset die Ursache klären und den Rover sichern. Der Neustart prüft die Sensoren erneut und kann selbstständig zur Fahrt führen (Codex 2026, `setup` und `loop`).

**Weitere Abbruchgründe während der Wende**

Die Drehphase hat eigene Grenzen. Bei einer simulierten Gierrate von null sperrte die Firmware den Wiederanlauf nach \qty{810}{\milli\second}. Bei stetigem, aber zu langsamem Fortschritt griff die Zeitgrenze nach \qty{5010}{\milli\second}. Im Test läuft die Uhr je Abfrage um \qty{10}{\milli\second} weiter. Der Code vergleicht strikt mit „größer als“. Die Zeiten gelten nur für diesen Test (Codex 2026, BLOCKADE und ZEIT).

\newpage

# Welche Erweiterung lohnt sich?

**MR-03 · Wegschätzung überprüfen**

Die Software schätzt die Geschwindigkeit aus Spannung und Kalibrierwert. Schlupf bleibt unberücksichtigt. Die frühere Notiz nennt geschätzte \qty{200}{\centi\metre} und tatsächlich zurückgelegte \qty{193}{\centi\metre} (Unger 2026a, „Phase 1.2 Odometry“).

$$
\frac{193-200}{200}\cdot 100\,\% = -3{,}5\,\%, \qquad
31{,}50\,\frac{\mathrm{cm}}{\mathrm{s}}\cdot\frac{193}{200} \approx 30{,}40\,\frac{\mathrm{cm}}{\mathrm{s}}.
$$

Der gemessene Weg lag damit um \qty{7}{\centi\metre} unter dem Ziel. Die Firmware enthält bereits den korrigierten Wert von \qty{30.40}{\centi\metre\per\second} bei \qty{8.08}{\volt}. Erst eine unabhängige Wiederholung zeigt die verbleibende Abweichung (Unger 2026a, `Odometry.h`).

**Versuchsplan [KI-Ergänzung].** Nach Prüfung der Fehlersperre und der Motorrichtung am Fahrzeug auf einer abgesicherten, ebenen Strecke je fünf Läufe auf glattem Boden und Teppich vergleichen. Akkuspannung, tatsächliche Längsstrecke, seitlichen Versatz und Auslauf nach dem Stopp getrennt erfassen. Den Korrekturfaktor vor dem Vergleich festhalten.

**Vom Bausatz zur eigenen Funktion**

| Ziel | Was bereits vorhanden ist | Nächster Nachweis [KI-Ergänzung] |
|:--------------|:----------------------------|:-----------------------------|
| Eigenes Dashboard | Die App von SunFounder liefert Ideen für die Bedienung (SunFounder o.\ J. c). | Erst Livebild und Status auf iPhone, iPad und Mac bei gesperrtem Antrieb prüfen. |
| Einer Wand folgen | Zwei digitale IR-Signale und ein Frontabstand. | Seitliche Ausrichtung prüfen. Für einen Sollabstand in Zentimetern seitlich messen. |
| Energiebedarf | A3 liefert einen Spannungswert (Unger 2026a, `Pins.h`). | Für Wattstunden zusätzlich den Strom über die Zeit erfassen. |
| Eine Karte aufbauen | Die Software schätzt eine Position. | Wegschätzung prüfen. Räumliche Sensordaten und Rechenleistung einplanen. |

\newpage

# Vier Konventionen im Projekt

Die Leitfäden verbinden Anforderung, Benennung, Schnittstellenvertrag und Test. Die Übungsgrenzen aus CAN-01 gehören zum Lernprüfstand. Die Rover-Software entscheidet mit eigenen Grenzwerten (Unger 2026b, Abschnitte zu CAN-01 und C++).

| Prüffrage | Befund am Rover (Codex 2026) |
|:-------------------|:--------------------------------------------|
| Welche Anforderung gilt? | F1 bis F3 verlangen einen Stopp und eine Sperre bis zum Reset. Die Wende überwacht zusätzlich Zeit und Fortschritt. |
| Welche Namen sind eindeutig? | Alle 36 Namenshinweise sind behoben. `get_yaw_rate_dps` liefert die Gierrate in Grad pro Sekunde, `get_x_cm` die Längsposition in Zentimetern. |
| Was garantiert der Aufruf? | Alle 22 Doxygen-Warnungen sind behoben. Die Header erklären Einheiten, Fehlerreaktionen und welche Werte ein Reset löscht. |
| Wie wird getestet? | 95 Testläufe bestanden. Davon 29 am Uno-Modell, 31 am XIAO-Modell und 35 in den fünf historischen Programmen. |

**Welche Software wurde gebaut?**

Die eigene Fahrsteuerung baut für Uno und XIAO ESP32S3 jeweils in Release und Debug. Auch die elf Einzelprogramme bauen ohne Compilerwarnungen. Die XIAO-Pinbelegung setzt einen separaten Aufbau voraus. Die Abnahme am Fahrzeug steht aus (Codex 2026).

**Was muss am Aufbau geprüft werden?**

Das Shield-Handbuch und die Programmierlektion ordnen die Motorseiten unterschiedlich zu. Die lokale Firmware verwendet D2/D3 links und D4/D5 rechts. Vor einer Fahrt müssen Seite und Richtung am konkreten Aufbau feststehen (SunFounder o.\ J. a, e und Unger 2026a, `Pins.h`).

Die Frontsensoren melden reflektiertes Licht. Aus einem ausbleibenden Signal folgt weder eine sichere Fahrbahn noch eine erkannte Kante. Für einen Versuch zur Bodenerkennung zuerst die Blickrichtung und den Wechsel zwischen hellen und dunklen Flächen im Stand untersuchen [KI-Ergänzung].

\newpage

# Quellen

\renewcommand{\UrlFont}{\normalfont\fontsize{8.5}{10.5}\selectfont}

Codex (2026). *GalaxyRVR, lokale Softwareprüfung.* GPT-6 (OpenAI), 29. und 30.12.2026. Lokale Prüfung von F1 bis F4. C++17- und C++20-Rechnertests, PlatformIO, clang-tidy und Doxygen. Prüfprotokoll in `docs/projekt/README.md`. Keine Fahrzeugmessung.

SunFounder (o.\ J. a). *GalaxyRVR Shield.* Abschnitte „Motor Port“, „Camera Servo“, „LEFT/RIGHT IR“ und „SONAR“. [Shield-Handbuch](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_galaxy_shield.html), abgerufen am 29.12.2026.

SunFounder (o.\ J. b). *IR Obstacle Avoidcance Module.* Ausgang und Reflexion. [IR-Modul](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_ir_obstacle_module.html), abgerufen am 29.12.2026.

SunFounder (o.\ J. c). *Quick Play with APP.* Abschnitt „Avoid Mode & Follow Mode“. [RoboPilot](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/quick_start/quick_start_robopilot.html), abgerufen am 29.12.2026.

SunFounder (o.\ J. d). *Ultrasonic Module.* Prinzip der Laufzeitmessung. [Ultraschallmodul](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_ultrasonic_module_xh.html), abgerufen am 29.12.2026.

SunFounder (o.\ J. e). *Unleashing Mars Rover Mobility.* Vorwärtsfahrt mit vier Steuersignalen. [Lektion 5](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/arduino/lesson5_car_move.html), abgerufen am 29.12.2026.

Unger, J. (2026a). *GalaxyRVR, Firmware und Projektnotizen.* [Quellstand 0d8ca8c](https://github.com/unger-robotics/mars_rover/tree/0d8ca8c28f5fb3be0e4d8e70666c4dd76f55bfaf), geprüft am 29.12.2026.

Unger, J. (2026b). *Vier Projektleitfäden für Fahrzeugtechnik und Robotik.* Ausgabe 3, 28.12.2026. [Konventionen](https://github.com/unger-robotics/schreiben_md_pdf/tree/46c5580ef1f998968b8119c840de1b566661b634/docs/konventionen), geprüft am 29.12.2026.
