# Prüfprotokoll · GalaxyRVR

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

[Projektübersicht](../../README.md) · [Dokumentation](../README.md) · [Benutzerinfo](Benutzerinfo.md) · [Entwicklerinfo](Entwicklerinfo.md) · [Lernübersicht](Lernübersicht_eine-seite-din-a4.md) · [Praxisheft](GalaxyRVR-Praxis.md) · [Rechnertests](../../test/host/rover_test.cpp)

**Ergebnis am 30.12.2026** · 95 Testläufe am Rechner bestanden. Alle vier Fahrprofile und alle elf Beispiele kompiliert und gelinkt, ohne Compilerwarnungen. Die vier Leitfäden sind unverändert. `make konventionen` meldete **0 Namenshinweise und 0 Doxygen-Warnungen**. Kein Upload und keine Messung am Fahrzeug.

**[Lernweg Curiosity V0.2](Anforderungsauftrag-Curiosity-V0.2.md).** Die zwölf Lernmodule C01 bis C12 enthalten 36 geplante fachliche Prüffälle. Die 95 Rechnertests prüfen die vorhandene Fahrsoftware. Sie erfüllen keinen dieser Lernnachweise. Die [Curiosity-Vorfassung V0.1](Anforderungsauftrag-Curiosity-V0.1.md) bleibt zum Vergleich erhalten.

**Abgrenzung zum [Firmware-Auftrag V0.2](Anforderungsauftrag-V0.2.md).** Der geprüfte Fahrprogrammstand ist `b65b2b8`. Die Fehlerkennungen F1 bis F4 sind von F-01 bis F-20 im Entwurf unabhängig. AP0 bis AP10, der gesperrte Neustart, das Dashboard, die Assistenz und die automatischen Fahrfunktionen haben noch keine Abnahme. Die [Vorfassung V0.1](Anforderungsauftrag-V0.1.md) bleibt erhalten.

Ausgangsstand war [38b3b6d auf main](https://github.com/unger-robotics/mars_rover/tree/38b3b6d2f6538c11331fe228ce838597faf304e9) mit den lokalen Tests vom 29.12.2026. Am 30.12.2026 gab es drei getrennte Vergleiche.

1. **Sensorfehler.** F1 bis F3 ließen sich vor der Korrektur reproduzieren. Die erste Tabelle zeigt die Wirkung der Änderungen in [main.cpp](../../src/main.cpp), [Sensor.h](../../src/hal/Sensor.h) und [Sensor.cpp](../../src/hal/Sensor.cpp).
2. **Konventionen.** Der bereits korrigierte Stand mit 23 bestandenen Tests, 36 Namenshinweisen und 22 Doxygen-Warnungen diente als Vergleich für die Umbenennung, die überarbeiteten Kommentare und vier weitere Tests.
3. **Boardprofile und Beispiele.** Nach der Umbenennung bestanden 27 Rechnertests. Der nächste Lauf reproduzierte 22 ignorierte Rückgabewerte, zwei Formatwarnungen und beide gescheiterten XIAO-Builds. Die folgenden Ergebnisse gelten für die darauf aufbauende Treiberänderung.

## MR-02 · Sensorfehler und Wiederanlauf

**Soll für F1 bis F3** · Sobald die Software den Fehler erkennt, muss sie die Motorbefehle auf null setzen und bis zum Reset sperren. Die Störung darf weder eine freie Fahrt noch eine Wende auslösen. Die Zahlen in der Tabelle sind vorzeichenbehaftete PWM-Befehle für links und rechts.

| Fall und Eingabe | Vorher | Nachher | Ergebnis |
|:---|:---|:---|:---|
| F1 · MPU6050 beim Einschalten nicht erreichbar, Echo auf 2 000 µs voreingestellt | Trotz fehlender IMU 95/105 | `setup` sperrt vor dem ersten Ping. Meldung F1 und 0/0 | Bestanden |
| F2 · Erster Echoaufruf liefert 0 µs | Ersatzwert 999 cm und 95/105 | `NoEcho`, Abstand ungültig. Meldung F2 und 0/0 | Bestanden |
| F3 · Erst 2 000 µs, nach dem Messintervall 100 µs | Der alte Abstand von 34,3 cm bleibt stehen, weiter 95/105 | Die erste Messung erlaubt 95/105. Danach 1,715 cm, `OutOfRange` und kein Altwert. Meldung F3 und 0/0 | Bestanden |

**F4 · PWM-Ausgabe.** Die Fahrfirmware prüft die Initialisierung von Motor und Kameraservo. Am XIAO werden auch Ausfälle von `ledcAttach` und `ledcWrite` ausgewertet. Bei einem Motorfehler trennt der Treiber bereits belegte Motorkanäle, setzt alle vier GPIOs auf LOW und sperrt weitere PWM-Befehle. Die Testumgebung beobachtet diese Schritte. Der Uno prüft die Servozuordnung. SoftPWM meldet keine physische Motorstörung zurück.

**Wiederanlauf** · Der Test stellt die simulierte IMU-Verbindung und eine freie Strecke wieder her. Nach 110 ms und nach weiteren 1 100 ms ruft er jeweils `loop()` auf. In allen drei Fällen bleiben sämtliche Motorleitungen auf null. Auch ein kurzer Fahrimpuls zwischen zwei Stoppbefehlen lässt den Test scheitern. Die Sperre wird im Code ausschließlich durch einen Neustart zurückgesetzt. Ein Neustart wiederholt die Sensorprüfung und kann danach selbstständig zur Fahrt führen.

### Welche Entscheidung trifft die Firmware?

1. **IMU** – `setup` initialisiert den Motor im Stillstand. Erst nach erfolgreichem Aufwecken, Gerätekennung 0x68 und 100 vollständigen Kalibrierpaketen darf die erste Fahrentscheidung folgen. `read_registers` prüft Übertragungsstatus, Länge und Lesewerte. Beim Uno kommt das Timeout-Flag hinzu. Am XIAO prüft der Treiber außerdem den Rückgabewert von `Wire.begin`. `read_imu_raw` übernimmt die sechs Achsen erst nach allen 14 Bytes. `imu_update` meldet auch nicht endliche Winkel oder Gierraten als Fehler.
2. **Ultraschall** – `ultrasonic_update` speichert Status, Abstand und Zeitpunkt der Abfrage getrennt. Beim ersten Aufruf und danach ab 100 ms wird gemessen. Dazwischen gilt das vorige Ergebnis. Bei 0 µs oder unplausiblem Puls wird der Abstand zu `NaN`. Die Entscheidung stützt sich auf den Status. Die Zeitdifferenz verwendet vorzeichenlose 32-Bit-Arithmetik.
3. **Grenzen** – Der bisherige Treiberfaktor beträgt 0,01715 cm/µs. Der Filter verlangt mehr als 2 cm und weniger als 400 cm. Zusätzlich gilt das Zeitlimit von 18 000 µs, rechnerisch höchstens 308,7 cm. Ein Ziel außerhalb der Reichweite kann deshalb ebenfalls F2 auslösen. Diese Grenzwerte stammen aus dem Projekt. Zur Einordnung dienen das [Ultraschallmodul von SunFounder](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_ultrasonic_module_xh.html) und die Arduino-AVR-Implementierungen von [pulseIn](https://github.com/arduino/ArduinoCore-avr/blob/master/cores/arduino/wiring_pulse.c) und [Wire](https://github.com/arduino/ArduinoCore-avr/blob/master/libraries/Wire/src/Wire.cpp), abgerufen am 30.12.2026.
4. **Fahrt und Wende** – `check_sensors` prüft die Messungen vor der Fahrt, nach der Standpause von 500 ms und während der Wende. Nur ein gültiger Abstand unter 15 cm löst das Manöver aus. Ist nach der Pause die Strecke frei, bleibt der Rover in diesem Zyklus stehen. Bei einem Fehler setzt `latch_fault` den Stopp vor der seriellen Meldung. Die Hauptschleife nutzt die Werte für Fahrt, Drehung und Abstand direkt aus [Config.h](../../include/Config.h).

## Rechnertests wiederholen

Im Repository auf macOS 27.3.1 mit arm64 und Apple Clang 21.0.0 in C++17 für den Uno und C++20 für den XIAO geprüft.

```bash
git rev-parse --show-toplevel
git status --short --branch
make -B test
make fehlerfaelle
make konventionen
```

| Einzelziel | Anzahl | Umfang |
|:---|---:|:---|
| `make test-uno` | 29 | 27 bisherige Prüfungen sowie BOARD und F4_SERVO am Uno-Modell |
| `make test-xiao` | 31 | Dieselben Fälle mit XIAO-Treibern, zusätzlich F4_START und F4_PWM |
| `make test-beispiele` | 35 | 5 Programme mit je 4 Prüfungen sowie 3 Programme mit je 5 zusätzlichen Echoprüfungen |

`make test` startet alle drei Gruppen. Die Summe zählt Testläufe über mehrere Varianten. `make fehlerfaelle` wiederholt F1 bis F3 am Uno-Modell. Die Rechnertests ersetzen I/O und Zeitbasis. Sie messen keine echte Reaktionszeit.

Jeder Fall startet als eigener Prozess mit der echten `setup`- und `loop`-Implementierung des betreffenden Programms. Die Sensor-, Motor- und Servotreiber sind eingebunden. Die Simulation ersetzt Uhr, Pins, I²C, serielle Ausgabe und die APIs von SoftPWM, Servo und LEDC. Die simulierte Uhr läuft je `millis()`-Abfrage um 10 ms weiter. Die folgenden Zeiten gelten allein für dieses Modell.

| Kennungen | Eingabe | Erwartet und beobachtet |
|:---|:---|:---|
| P | Gierrate +10 °/s, Soll 0 °/s, P-Faktor 0,6 | Korrektur −6 |
| WEG | Je 1 s entlang x, entlang y und im Stand bei 8,08 V | x und y je 30,4 cm |
| PID_SPEICHER | Je 1 s, Regelabweichungen 200, −10 und 2. Nach Schritt 1 die Faktoren von `(0, 1, 0)` auf `(1, 0.5, 1)` ändern, nach Schritt 2 den Speicher löschen. | Stellwerte 100, −175 und 5. Integral begrenzt, Speicher beim Faktorwechsel erhalten, nach Reset leer. |
| WEG_RESET | Je 1 s bei 0° und −90° mit 8,08 V, dann `reset()` | Start bei 0/0 cm, danach 30,4/−30,4 cm, nach Reset wieder 0/0 cm |
| PWM | `set_pwm(300, -301)`, danach `stop()` | Beide Seiten auf 255/−255 begrenzt, danach 0/0 |
| RICHTUNG | Vorwärts, rückwärts, links und rechts mit PWM 73, nach jedem Schritt `stop_move()` | 73/73, −73/−73, −73/73 und 73/−73, nach jedem Stopp 0/0 |
| FREI | Echo 875 µs, rund 15,006 cm | PWM 95/105 ohne Wende |
| WENDE | Echo 874 µs, rund 14,989 cm, dann 90 °/s | Drehphase 1 980 ms, Stopp, nach freiem Echo erneut 95/105 |
| BLOCKADE, ZEIT | Wie WENDE mit 0 bzw. 20 °/s | Stopp bei 810 bzw. 5 010 ms, auch im folgenden Zyklus 0/0 |
| F1_ID, F1_KAL | Gerätekennung 0x69 bzw. nur 13 Bytes beim 50. Kalibrierpaket | Schon beim Start gesperrt |
| F1_BUS, F1_KURZ, F1_TIMEOUT | Verbindung nach Fahrtbeginn weg, 13 statt 14 Bytes oder Timeout-Flag | F1 und 0/0, kein erneutes Anfahren |
| F1_WENDE | Erstes IMU-Paket in der Drehphase verkürzt | Abbruch beim ersten Prüfschritt nach 10 ms, gesperrt |
| F2_FAHRT, F2_PAUSE | Echoverlust nach freier Strecke bzw. nach der Standpause | Stopp und Sperre, kein Drehimpuls |
| F2_WENDE | Dritter Ping ohne Echo | Abbruch nach 90 ms Drehphase, gesperrt |
| F3_START, F3_ZEIT | 116 µs bzw. eingespritzte 18 001 µs | Untergrenze unterschritten bzw. Zeitlimit überschritten, gesperrt |
| PING, UMLAUF | Beginn bei 0 bzw. 4 294 967 246 ms. 117 µs, 0 µs und 18 000 µs | Gültig, kein Echo, wieder gültig. Neue Abfrage bei 100 und 200 ms, keine bei 99 und 199 ms. Getrennter Test des Treibers ohne Motorfreigabe. |
| FREI_PAUSE | Nach der Standpause nun 2 000 µs | Kein Drehimpuls. 95/105 erst im nächsten Fahrzyklus |
| BOARD | Anschluss- und Bereichsprüfung des Servos sowie je Board eigene Peripherie | Uno mit IR links und rechts bei LOW, 20° bis 140°. XIAO mit Servo bei 50 Hz, I²C bei 400 kHz, 3 ms Timeout und 8,1 V aus 2,7 V am ADC. |
| F4_SERVO | Servo-Zuordnung beim Start fehlgeschlagen | F4, keine Fahrt, nach Rückkehr weiter 0/0 |
| F4_START | XIAO kann den dritten Motorkanal nicht belegen | Beide belegten Kanäle freigegeben, alle Motorleitungen LOW, F4 |
| F4_PWM | XIAO-Schreibfehler während der Fahrt an GPIO 7 | Vier Kanäle freigegeben, F4, 0/0 bis Reset |

**Historische Programme.** F1, F1_KAL, ALT_BUS und F4_SERVO prüfen fehlende IMU, verkürztes Kalibrierpaket, Busausfall nach Fahrtbeginn und ausgefallene Servo-Zuordnung. Bei den drei Ausweichversuchen kommen F2, F3, ALT_PAUSE, ALT_IMU_WENDE und ALT_ECHO_WENDE hinzu. Geprüft werden auch die Pause vor der Drehung, der erste IMU-Ausfall in der Drehung sowie der Echoverlust während der Wende. Nach der Rückkehr gültiger Werte muss die Sperre erhalten bleiben.

**Zusatzprüfungen** · Alle 95 Testläufe bestanden auch mit `-O2` sowie mit `-O1 -fsanitize=address,undefined -fno-sanitize-recover=all`. Beim vorangegangenen Test der Sensorfehler erkannten die damaligen Tests alle fünf absichtlich eingebauten Fehler in temporären Kopien.

| Eingebauter Fehler | Fehlgeschlagener Test |
|:---|:---|
| Kurzes IMU-Paket als erfolgreich behandeln | F1_KURZ |
| Sperre nach dem Stopp vergessen | F2 |
| Vorigen Abstand trotz Fehlmessung speichern | F3 |
| Sensorabfrage in der Drehphase umgehen | F2_WENDE |
| Vor der Sperre kurz PWM 1/0 ausgeben | F3_START |

## Was am Fahrzeug offen bleibt

**Kein Fahrversuch und keine Messung der Anhaltezeit.** Die periodische Abfrage, blockierende Echozeit, PWM-Ausgabe und der mechanische Auslauf beeinflussen die reale Reaktion. Der [Motortreiber](../../src/hal/Motor.cpp) schaltet beide Richtungen auf null. Er bremst nicht aktiv. Vor einer freien Fahrt den Aufbau gegen Losfahren sichern und Motorzuordnung, Fehlerreaktionen, Auslauf und Neustart überprüfen. Die älteren Einzelprogramme in [examples](../../examples/README.md) besitzen eigene Ablaufsteuerungen.

- **IR-Schnittstelle.** [Sensor.cpp](../../src/hal/Sensor.cpp) implementiert am Uno beide digitalen IR-Abfragen und `ir_test`. Die [Gesamtdiagnose](../../examples/diagnose/Hardware-Gesamtdiagnose.cpp) lässt sich damit linken. Die Hauptschleife nutzt die Eingänge bisher nicht zur Fahrentscheidung. Die Ausrichtung und die Schaltschwellen müssen am Fahrzeug geprüft werden.
- **Antrieb.** [Pins.h](../../include/Pins.h) und die [Fahrlektion](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/arduino/lesson5_car_move.html) ordnen D2/D3 links und D4/D5 rechts zu. Im Text zum [Shield](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_galaxy_shield.html) steht die umgekehrte Zuordnung. Ohne die tatsächliche Montage lässt sich daraus keine Umpolung ableiten. Vor einem Fahrversuch die Gruppen einzeln am gesicherten Aufbau prüfen.
- **Regelung und Weg.** Der [Fahrassistent](../../src/logic/DriveAssistant.cpp) verwendet `Kp = 0,6`, `Ki = Kd = 0` und einen statischen Trimm von 5. Er reagiert auf die Gierrate. Er vergleicht weder den absoluten Kurs noch die Radgeschwindigkeiten. Die [Odometrie](../../src/logic/Odometry.cpp) integriert ein Spannungsmodell. Die Kalibrierung im Header beträgt 30,40 cm/s bei 8,08 V.

## Vier Leitfäden

Die vier Markdown-Dateien in [docs/konventionen](../konventionen/) sind unveränderte Kopien aus [schreiben_md_pdf, Commit 46c5580](https://github.com/unger-robotics/schreiben_md_pdf/tree/46c5580ef1f998968b8119c840de1b566661b634/docs/konventionen), Ausgabe 3 vom 28.12.2026. Texte von Jan Unger unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de). Die [Lizenz der Vorlage](https://github.com/unger-robotics/schreiben_md_pdf/blob/46c5580ef1f998968b8119c840de1b566661b634/LICENSE) gilt für diese Kopien. Die übrigen Repository-Dateien behalten ihre bisherigen Lizenzbedingungen.

| Leitfaden | Ergebnis und Folgerung |
|:---|:---|
| [Software und Standards](../konventionen/Fahrzeugtechnik-Robotik-Software-und-Standards.md) | Die Anforderungsübersicht von Doxygen verknüpft F1 bis F4 mit der Fahrsteuerung und dem Testprogramm über `@requirement`, `@satisfies` und `@verifies`. Die 200 mm und 50 ms aus CAN-01 sind Übungswerte. Kein Nachweis einer ISO- oder MISRA-Konformität. |
| [Namenskonventionen](../konventionen/namenskonventionen_fahrzeugtechnik_robotik.md) | clang-tidy 23.1.8 meldet **0 statt 36** Stellen. 25 Funktionen und 3 Methoden verwenden nun `snake_case`. 8 private Felder enden auf einen Unterstrich. Die Namen der Klassen sowie vorgegebene Aufrufe wie `setup`, `loop` und `SoftPWMSet` blieben erhalten. |
| [Kommentarregeln](../konventionen/kommentar_konventionen_fahrzeugtechnik_robotik.md) | Doxygen 1.18.0 meldet bei strenger Prüfung **0 statt 22** Warnungen. Die Header erklären Einheiten, Wertebereiche, Voraussetzungen und Rücksetzverhalten. Jede Parameterbeschreibung steht nur einmal an der Deklaration. |
| [Lokal testen und Git](../konventionen/Python-C-Cpp-lokal-testen-mit-Git.md) | Die 95 Testläufe und die früheren fünf Gegenproben sind oben dokumentiert. Am 29.12.2026 bestanden zusätzlich alle 10 CAN-01-Fälle in Python 3.9.6, C17 und C++17. Eine temporäre Änderung von `>= 50` auf `> 50` ließ T06 wie erwartet fehlschlagen. Die CAN-01-Fälle zählen separat. |

Am 29.12.2026 wurden zusätzlich die Beispiele zu Messwertalter, Anhalteweg, Begrenzung, Spurabweichung und Gierrate aus den beiden Stilblättern separat geprüft. Der automatische Namenslauf erfasst die im Leitfaden angegebenen vier Kategorien. Einheit, Messort, Vorzeichen und physikalische Gültigkeit erfordern eine fachliche Prüfung.

`make leitfaeden` vergleicht die vier Dateien mit den Git-Objekten des festgelegten Stands. `make konventionen` prüft zusätzlich die acht Übersetzungseinheiten in `src/` samt Headern. Doxygen liest auch das Testprogramm für die Anforderungsübersicht. Der Lauf endete mit Status 0. Beide Berichte `.pio/konventionen/namen.txt` und `.pio/konventionen/kommentare.txt` sind leer. Die Prüfregeln in `.clang-tidy` und `scripts/konventionen.sh` blieben unverändert. Das `Doxyfile` bindet zusätzlich den Anforderungsauftrag ein. Für den XIAO-Zweig wurden die Namensregeln mit C++20 und den simulierten Headern sowie die strenge Doxygen-Prüfung mit `ARDUINO_XIAO_ESP32S3` separat wiederholt. Beide ohne Befund.

**Gegenprobe der Prüfregeln.** In einer temporären Kopie wurden `get_x_cm` wieder in `getX` umbenannt und das alte Tag `@use` in `Pins.h` eingesetzt. `make konventionen` meldete genau diese beiden Stellen und brach wie erwartet mit Fehlerstatus ab.

Für die Wiederholung werden clang-tidy mit AVR-Unterstützung, Doxygen und die Uno-Header aus `pio pkg install -e uno` benötigt. Bei Bedarf `CLANG_TIDY` auf den absoluten Programmpfad setzen. Den Pfad zur Vorlage beschreibt der Abschnitt „Dokumentation bauen und prüfen“.

### Ursachen der 22 Doxygen-Warnungen

| Stelle | Vorher | Änderung |
|:---|---:|:---|
| [Odometrie](../../src/logic/Odometry.h) | 8 | Klasse, Startposition, Koordinatenbezug und Reset dokumentiert |
| [PID-Regler](../../src/logic/PidController.h) | 9 | Klasse beschrieben, doppelte Parametertexte zu Konstruktor und `compute` entfernt |
| [Motor](../../src/hal/Motor.h) | 3 | Beide PWM-Parameter einmalig im Header erklärt |
| [Fahrassistent](../../src/logic/DriveAssistant.cpp) | 1 | Zeitbezug und Einheit von `last_update_ms` angegeben |
| [Pins](../../include/Pins.h) | 1 | Unbekanntes Tag `@use` durch den vorhandenen Alias `@hardware` ersetzt |

### Umbenennungen für bestehende Sketches

Wer diese Schnittstellen in eigenen Sketches nutzt, muss die Namen an den Aufrufstellen ersetzen. Namensräume und Reihenfolge der Argumente bleiben gleich. Es gibt keine Aliase für die alten Namen. Alle 27 Einträge wurden mit den Deklarationen in den Headern abgeglichen.

Die drei IR-Funktionen und `rgb_test` sind nur am Uno verfügbar. Bei `HAL::Sensor::init`, `imu_calibrate` und `imu_update` den Erfolg prüfen. Nur `EchoStatus::Valid` erlaubt die Verwendung des Abstands.

| Modul oder Klasse | Bisher | Jetzt |
|:---|:---|:---|
| `HAL::Actuator` | `setCameraAngle` | `set_camera_angle_deg` |
| `HAL::Actuator` | `rgbTest` | `rgb_test` |
| `HAL::Actuator` | `servoTest` | `servo_test` |
| `HAL::Motor` | `setSpeed` | `set_pwm` |
| `HAL::Motor` | `motorTestLogic` | `motor_test_logic` |
| `HAL::Sensor` | `getBatteryVoltage` | `get_battery_voltage_v` |
| `HAL::Sensor` | `getBatteryPercentage` | `get_battery_percent` |
| `HAL::Sensor` | `imuCalibrate` | `imu_calibrate` |
| `HAL::Sensor` | `imuUpdate` | `imu_update` |
| `HAL::Sensor` | `getPitch` | `get_pitch_deg` |
| `HAL::Sensor` | `getRoll` | `get_roll_deg` |
| `HAL::Sensor` | `getYawRate` | `get_yaw_rate_dps` |
| `HAL::Sensor` | `imuTest` | `imu_test` |
| `HAL::Sensor` | `ultrasonicUpdate` | `ultrasonic_update` |
| `HAL::Sensor` | `getUltrasonicDistance` | `get_ultrasonic_distance_cm` |
| `HAL::Sensor` | `ultrasonicTest` | `ultrasonic_test` |
| `HAL::Sensor` | `irLeftBlocked` | `is_left_ir_blocked` |
| `HAL::Sensor` | `irRightBlocked` | `is_right_ir_blocked` |
| `HAL::Sensor` | `irTest` | `ir_test` |
| `Logic::Motion` | `moveForward` | `move_forward` |
| `Logic::Motion` | `moveBackward` | `move_backward` |
| `Logic::Motion` | `turnLeft` | `turn_left` |
| `Logic::Motion` | `turnRight` | `turn_right` |
| `Logic::Motion` | `stopMove` | `stop_move` |
| `Logic::Odometry` | `getX` | `get_x_cm` |
| `Logic::Odometry` | `getY` | `get_y_cm` |
| `Logic::PidController` | `setTunings` | `set_tunings` |

Die neun übrigen Änderungen betreffen interne Namen. Der Motortreiber verwendet `drive_single_motor`. Die Odometrie speichert `x_cm_` und `y_cm_`, der Regler `kp_`, `ki_`, `kd_`, `previous_error_`, `integral_` und `integral_limit_`.

**Ältere Aufrufer.** Die vier [Fahrversuche](../../examples/fahrversuche/), die [Gesamtdiagnose](../../examples/diagnose/Hardware-Gesamtdiagnose.cpp) und zwei [Lektionen](../archive/) bestanden die Syntaxprüfung mit `avr-g++ -Os -std=gnu++17 -Wall -Wextra -Werror -fsyntax-only` und den Uno-Headern. Die fünf historischen Programme unter `examples/` sind jetzt außerdem eigene PlatformIO-Ziele. Die beiden Archivlektionen wurden nur auf Syntax geprüft.

| Beispiel | Vorher | Jetzt | Änderung |
|:---|---:|---:|:---|
| Autonomer Modus | 5 | 0 | Status der IMU und des Echos auch beim Drehen prüfen |
| Odometrie-Kalibrierung | 4 | 0 | Bei fehlerhafter IMU abbrechen, Schenkel gesperrt lassen |
| PID-Geradeausfahrt | 5 | 0 | Aktuelle Frontmessung und vollständige IMU verlangen |
| Phase 1 | 5 | 0 | Messwerte vor der Odometrie und Wende prüfen |
| Gesamtdiagnose | 3 | 0 | Bei Fehlern vor und während der Motorprobe stoppen |
| XIAO-Boardtest | 2 | 0 | `PRIu32` für Takt und Flash-Größe sowie `%zu` für die Vektorlänge |

Die 22 Meldungen aus `-Wunused-result` und die zwei aus `-Wformat` sind behoben. Die [gemeinsame Sperre](../../examples/experiment_guard.h) verwirft Fehler vor der Auswertung alter Messwerte. Die beiden Programme ohne Frontüberwachung, Odometrie und Gesamtdiagnose, sind ausschließlich für gesicherte Versuche vorgesehen.

### HTML-Dokumentation und Testverweise

`make html` erzeugt `docs/doxygen/html/index.html`. Doxygen liest die Projektunterlagen aus `docs/projekt/`. Im Seitenindex stehen Lernweg und Firmware-Auftrag jeweils mit Versionsnummer. Die [Dokumentation](../README.md) führt direkt zu C01 bis C12. Unter „Requirements“ lassen sich F1 bis F4 zur Implementierung und zum Testprogramm verfolgen. Das tatsächliche Ergebnis liefert `make test`.

Der [Markdown-Filter](../../scripts/doxy_markdown.py) bereitet Überschriften, Einheiten, Formeln und lokale Pfade ausschließlich für den HTML-Build auf. Dazu werden Python 3, Graphviz und LaTeX mit `amsmath` verwendet. Bei der vollständigen HTML-Erzeugung sank die Zahl der Warnungen von 12 auf 0. Die früheren 12 Warnungen waren bereits in den 22 Meldungen der strengen Prüfung enthalten.

**Buchstabenindex.** Doxygen 1.18.0 erzeugt in vier kurzen Funktionslisten 20 Buchstabenlinks ohne Sprungziel. Das trat bereits vor der Umbenennung auf. Nach `doxygen Doxyfile` ergänzt [doxy_index.py](../../scripts/doxy_index.py) das jeweilige Ziel am ersten passenden Eintrag. Der Schritt verändert ausschließlich die erzeugten HTML-Listen. Ein zweiter Lauf lässt vorhandene Ziele unverändert.

Beim Stand V0.1 erreichte die Linkprüfung 108 HTML-Dateien. Alle 2 064 internen HTML-Sprungverweise und 149 lokale Verweise in 19 Markdown-Dateien führten zu vorhandenen Zielen. Die Prüfung zur Fassung V0.2 steht am Ende dieses Protokolls.

## Bauproben ohne Upload

PlatformIO Core 6.2.0 verwendete für Uno Atmel AVR 5.3.0, Arduino-AVR 5.4.0, SoftPWM 1.0.1 und Servo 1.3.0. Auf diesem ARM-Mac ließ sich das voreingestellte x86_64-Programm avr-g++ 7.3.0 nicht starten. Im ursprünglichen Release-Befehl folgte auf GNU++17 noch GNU++11. Die Uno-Profile entfernen den zweiten Sprachschalter in `platformio.ini`. Beide Plattformen und alle Einzelbeispiele verwenden für die Projektquellen `-Wall -Wextra -Werror`.

Für die erfolgreiche Probe stand die [AVR 8-Bit Toolchain 4.0.0 für macOS von Microchip](https://www.microchip.com/en-us/tools-resources/develop/microchip-studio/gcc-compilers) mit avr-g++ 15.1.0 temporär zur Verfügung. Beim Wiederholen mit einer passenden Standardinstallation genügt `make uno`. Andernfalls `AVR_BIN` auf den entpackten Ordner mit `avr-g++` setzen. Das Projekt ändert keine systemweiten Compilerpfade.

Für dieselbe Bauprobe auf dem Mac das [macOS-Archiv von Microchip](https://ww1.microchip.com/downloads/aemDocuments/documents/DEV/ProductDocuments/SoftwareTools/avr8-gnu-toolchain-4.0.0.52-darwin.any.universal.tar.gz) in `Downloads` ablegen. Die Prüfsumme stammt von der hier getesteten Datei. Folgende Befehle vergleichen die Datei, entpacken sie in einen neuen temporären Ordner und bauen die Programme ohne Upload.

```bash
archiv="$HOME/Downloads/avr8-gnu-toolchain-4.0.0.52-darwin.any.universal.tar.gz"
sha256=e6db3e9712ff85778384c2622859d737d23455e79e3362e8616a8ae836c772c1
printf '%s  %s\n' "$sha256" "$archiv" | shasum -a 256 -c - &&
  werkzeuge="$(mktemp -d)" &&
  tar -xzf "$archiv" --strip-components=1 -C "$werkzeuge" &&
  make uno beispiele AVR_BIN="$werkzeuge/bin"
```

### Vier Fahrprofile und elf Beispiele

| PlatformIO-Ziel | Sprache | Flash in Byte | Statischer RAM in Byte |
|:---|:---|---:|---:|
| `uno` | GNU++17 | 14 648 | 776 |
| `uno-debug` | GNU++17 | 19 708 | 790 |
| `xiao_esp32s3` | GNU++20 | 326 267 | 24 464 |
| `xiao_esp32s3-debug` | GNU++20 | 327 255 | 24 464 |

**Ergebnis.** `make uno`, `make xiao` und `make beispiele` bauten zusammen 15 Programme ohne Compilerwarnungen. Alle [elf Beispiele](../../examples/README.md) haben einen eigenen Einstiegspunkt. Der getrennte XIAO-Boardtest ist in den elf Beispielen enthalten.

**XIAO-Fehlerbild.** In beiden Profilen verlangte ESP32Servo 3.2.1 den fehlenden Header `driver/mcpwm.h`. Der Quellfilter schloss zusätzlich die Treiber aus, Debug auch die Logik. Der Debug-Build definierte `CORE_DEBUG_LEVEL` mehrfach. Die neuen Profile verwenden Espressif 32 9.0.0, Arduino-ESP32 4.0.0 und Xtensa GCC 15.2.0. Debug erbt die gemeinsame Konfiguration. Der Board-Support liefert die USB-Einstellungen. Die Quellen verwenden direkt LEDC und Wire. Es gibt keinen Ausschluss der Fahrlogik und keine Abhängigkeit von ESP32Servo.

```bash
make xiao
# Gleicher Build direkt mit PlatformIO
pio run -e xiao_esp32s3 -e xiao_esp32s3-debug
```

**Linknachweis.** `xtensa-esp32s3-elf-nm -C --defined-only` fand in beiden ELF-Dateien `setup`, `loop`, `HAL::Motor::set_pwm`, `HAL::Sensor::imu_update`, `HAL::Actuator::init`, `ledcAttach`, den Fahrassistenten, den PID-Regler und die Odometrie. Das lokale Modell bindet den XIAO-Zweig derselben Quelldateien mit nachgebildeten Hardwareaufrufen ein.

**Wiederholung.** In leeren Build-Verzeichnissen bauten alle 15 Ziele erneut ohne Compilerwarnungen. Bei den Uno-Varianten stimmten die HEX-Dateien mit dem regulären Build bytegenau überein. Das ausführliche Compilerprotokoll für beide XIAO-Fahrprofile zeigt pro Variante acht Übersetzungseinheiten. Der ESP32-Core hängt mehrere Sprachschalter an. Mit dem letzten Schalter `-std=gnu++2a` meldete der eingesetzte Compiler `__cplusplus = 202002L`.

### XIAO-Belegung und Prüfgrenzen

**Annahme für einen separaten Aufbau [KI-Ergänzung].** Es lag kein bestätigter Verdrahtungsplan für den XIAO vor. Die folgenden Werte beschreiben die lokale Implementierung in [Pins.h](../../include/Pins.h). Die Anschlüsse wurden mit der [Seeed-Pinübersicht](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) und der installierten Variante `XIAO_ESP32S3/pins_arduino.h` abgeglichen.

| Signal | XIAO / GPIO | Annahme der Firmware |
|:---|:---|:---|
| Links vorwärts und rückwärts | D1 / 2 und D3 / 4 | Externe H-Brücke, je 1 kHz und 8 Bit |
| Rechts vorwärts und rückwärts | D8 / 7 und D9 / 8 | Gleiche PWM. Eine Richtungsumkehr nimmt die Gegenrichtung zuerst auf null. |
| MPU6050 | D4 / 5 und D5 / 6 | SDA und SCL bei 400 kHz. Wire-Timeout 3 ms, am Uno 3 000 µs. |
| Ultraschall | D10 / 9 | Gemeinsame Leitung für Senden und Empfangen. Pegelanpassung in beiden Richtungen prüfen. |
| Kamera-Neigung | D7 / 44 | 50 Hz, 14 Bit, Mittelwert 1,5 ms. Serieller Monitor über USB-CDC. |
| Akkuspannung | A0 / 1 | Eingang erhält ein Drittel der Akkuspannung. Bei 8,4 V sind das 2,8 V. |
| IR und RGB | Unbelegt | Diese Diagnosefunktionen sind nur im Uno-Profil verfügbar. |

**Vor Anschluss prüfen.** Das [Ultraschallmodul](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_ultrasonic_module_xh.html) wird mit 5 V versorgt. Keine 5-V-Signale direkt an die GPIOs des XIAO legen. Pegel, Pull-ups, Spannungsteiler und Abschaltung der Motorstufe am Aufbau prüfen. Die Software kann diese elektrischen Bedingungen nicht verifizieren. Siehe [Espressif zu GPIO-Grenzen](https://docs.espressif.com/projects/esp-faq/en/latest/hardware-related/hardware-design.html), [LEDC](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/ledc.html), [ADC](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html) und [Wire](https://github.com/espressif/arduino-esp32/blob/master/libraries/Wire/src/Wire.h), abgerufen am 30.12.2026.

### Prüfsummen dieses lokalen Builds

Der frühere Bytevergleich bezog sich allein auf die Umbenennung. Mit den neuen Treibern und den zusätzlichen Fehlerprüfungen haben sich die Uno-Dateien geändert. Die folgenden SHA-256-Werte kennzeichnen die lokal gebauten Dateien unter `.pio/build/<Ziel>/`. Die ESP32-Binärdateien können Build-Metadaten enthalten.

| Variante | SHA-256 der Datei |
|:---|:---|
| Uno, firmware.hex | `6643bdd4cd59d2b17eefad90e6fdd9eb9b526593492957034bfd0ee17eafce63` |
| Uno-Debug, firmware.hex | `65623f9c2993e29eafa319071a2e657352a7690fbe3316af66457f81b7815a5e` |
| XIAO, firmware.bin | `b976f814650b9ce695fb8ecac08f6acdfe08ea7b59c32e5dc9066d5b05f7b878` |
| XIAO-Debug, firmware.bin | `eff023a86bebb430e9db1e412745a78fc5877f4a331ddd7271007f8ef36a0676` |

## Dokumentation bauen und prüfen

`make doku` baut die HTML-Seiten und alle aktuellen PDFs. Für die PDFs liest der Build aus dem lokalen Git-Klon von `schreiben_md_pdf` nur Makefile und LaTeX-Werkzeuge des geprüften Commits. Der Standardpfad ist `../../../latex/schreiben_md_pdf_github` relativ zum Rover-Repository. Für einen anderen Klon bei den betroffenen Make-Zielen `VORLAGE="/Pfad/zum/Klon"` ergänzen. Benötigt werden Git, GNU Make, Python 3, Pandoc, XeLaTeX, qpdf und pdfinfo. Für HTML zusätzlich Doxygen, Graphviz und LaTeX einrichten.

Der Satz erfolgt unter `.pio/satz/`. Die PDFs stehen nach Struktur- und Linkprüfung neben ihren Markdown-Quellen. Das Lernblatt erhält eine eigene Prüfung von Seitenzahl, Format und Ausrichtung.

| Dokument | Einzelaufruf | A4-Seiten |
|:---|:---|---:|
| [Curiosity V0.2](Anforderungsauftrag-Curiosity-V0.2.md) | `make curiosity` | 21 |
| [Firmware-Auftrag V0.2](Anforderungsauftrag-V0.2.md) | `make auftrag` | 18 |
| [Praxisheft](GalaxyRVR-Praxis.md) | `make pdf` | 5 |
| [Benutzerinfo](Benutzerinfo.md) | `make benutzerinfo` | 4 |
| [Entwicklerinfo](Entwicklerinfo.md) | `make entwicklerinfo` | 5 |
| [Lernübersicht](Lernübersicht_eine-seite-din-a4.md) | `make lernuebersicht` | 1 |

**Vorfassungen einzeln setzen**

```bash
make curiosity CURIOSITY=docs/projekt/Anforderungsauftrag-Curiosity-V0.1
make auftrag AUFTRAG=docs/projekt/Anforderungsauftrag-V0.1
```

### Frühere Dokumentprüfung zum Firmware-Auftrag V0.2 am 30.12.2026

| Prüfung | Beobachtung |
|:---|:---|
| Markdown und PDF von V0.1 | Beide SHA-256-Prüfsummen vor und nach der Bearbeitung identisch. |
| Struktur von V0.2 | Pandoc liest 18 Kapitel und 26 Tabellen. Alle zwölf Entscheidungen und zehn Versuchsnummern sind vorhanden. AP0 bis AP10 hängen nur von früheren Paketen ab. |
| Rückverfolgbarkeit | 20 eindeutige Zuordnungen von Entwicklungsauftrag, Funktion, Test und Abnahmekriterium. Jede Zuordnung stimmt mit dem Modulplan überein. Alle Abnahmen stehen aus. |
| PDF und Verweise | Fünf aktuelle PDFs im A4-Format. qpdf meldet keine Strukturfehler. Alle 55 internen Sprungverweise und 31 lokalen Dateiverweise haben ein Ziel. Seitenumbrüche und Tabellen in der gerenderten Fassung kontrolliert. |
| Gegenprobe für das Lernblatt | In einer separaten Kopie eine zweite Seite ergänzt. Das Make-Ziel bricht vor der Übernahme ins Ausgabeverzeichnis ab. Das Original besteht die Prüfung auf eine DIN-A4-Seite im Hochformat. |
| HTML und Markdown | In einem leeren Ausgabeverzeichnis 117 HTML-Dateien erzeugt. Alle elf Sprungziele des Modulplans, die Verweise auf die verschiedenen README-Dateien und die lokalen Pfade in 30 Markdown-Dateien einschließlich der äußeren Projektübersicht geprüft. Keine fehlenden Ziele. |
| Regression der vorhandenen Software | 29 Uno-, 31 XIAO- und 35 Beispieltestläufe erneut bestanden. F1 bis F3 separat wiederholt. Vier Leitfäden bestätigt, jeweils null Namenshinweise und Doxygen-Warnungen. Die vier vorhandenen Firmwaredateien stimmen mit den oben protokollierten Prüfsummen überein. |

Die Dokumentprüfung und die Rechnertests ergeben keine Fahrzeugabnahme. In dieser Iteration blieb die Fahrfirmware unverändert. Es gab keinen Firmware-Upload und keine Bedienprobe des geplanten Dashboards auf iPhone, iPad oder Mac.

### Dokumentprüfung zum Lernweg Curiosity V0.2 am 30.12.2026

**Ausgangsstand** · `04864b1` auf `main`. Die Markdown-Fassungen des Lernwegs V0.1 und V0.2 wurden mit ihren vor der Einbindung ermittelten SHA-256-Prüfsummen verglichen. Beide Texte blieben unverändert.

| Prüfung | Beobachtung |
|:---|:---|
| Modulplan | Zwölf Entscheidungen, vier Abschnitte und zwölf Module. Je Modul zwei Fachziele, eine Langzeitfrage, vier Kennungen für Lernziele, Ergebnis, Prüfung und Kriterium sowie drei Prüffälle. Sechs Transferfragen verbinden je zwei Module. |
| Versuchszuordnung | Alle zehn Zuordnungen von MR-01 bis MR-10 zu den Lernmodulen stimmen zwischen Lernübersicht und Lernweg überein. Alle zugehörigen Arbeitspakete entsprechen dem Firmware-Auftrag. |
| PDF-Satz mit `schreiben_md_pdf` | `make doku` erzeugte sechs PDFs mit zusammen 54 DIN-A4-Seiten. qpdf meldete keine Strukturfehler. Alle 105 internen Sprungverweise und 42 lokalen Dateiverweise haben ein Ziel. Tabellen, Umbrüche und Quellen in der gerenderten Fassung kontrolliert. |
| Lernübersicht | Der erste Entwurf mit zehn einzelnen Versuchszeilen benötigte zwei Seiten. `make lernuebersicht` lehnte ihn vor der Übernahme ab. Mit zwei Spalten für die Versuche passen alle zwölf Module, Einstieg und Abschluss auf eine DIN-A4-Seite im Hochformat. |
| Markdown und HTML | In 18 Markdown-Dateien einschließlich der lokalen Projektübersicht alle relativen Ziele geprüft. Doxygen erzeugte für die ausgewählten Projektdateien 121 HTML-Dateien ohne Warnungen. Alle lokalen Verweise einschließlich der zwölf Modulsprünge aus der Dokumentation führen zum Ziel. |
| Lokale Regression | `make test` bestand mit 29 Uno-, 31 XIAO- und 35 Beispieltestläufen. `make fehlerfaelle` bestätigte F1 bis F3 separat. `make konventionen` bestätigte alle vier Leitfäden, 0 Namenshinweise und 0 Doxygen-Warnungen. |

**Offen bleiben** die fachliche Prüfung der Hefte, die Lernkontrollen und die Fahrzeugabnahmen. Die Fahrfirmware blieb unverändert. Es gab weder einen Upload noch eine Messfahrt.
