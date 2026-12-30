# Einzelne Sketches bauen

Alle elf Dateien enthalten eigene Einstiegspunkte. Die elf Ziele aus [platformio.ini](platformio.ini) bauen jeweils genau einen Sketch. Das Fahrprogramm in `src/main.cpp` bleibt dabei unberührt. Vom Wurzelverzeichnis des Repositories aus arbeiten.

```bash
pio run -c examples/platformio.ini -e ir -e ultraschall
pio run -c examples/platformio.ini -e xiao-hallo
```

Für alle elf Beispiele zusammen gibt es `make beispiele`. Braucht der Mac einen anderen AVR-Compiler, gilt derselbe [Hinweis wie für die Uno-Firmware](../docs/projekt/README.md). Die Befehle kompilieren nur. Beim Betrieb mit dem Uno die gemeinsame serielle Schnittstelle von Kamera und USB beachten. Der Monitor ist für 115200 Baud eingerichtet.

| Ziel | Plattform und Ausgabe |
|:---|:---|
| [uno-hallo](boards/hallo-welt.cpp) | Uno, Text über die serielle Schnittstelle |
| [ir](sensoren/IR-Kalibrierung.cpp) | Uno, digitale Eingänge D8 links und D7 rechts direkt auslesen |
| [ultraschall](sensoren/Ultraschall-Kalibrierung.cpp) | Uno, D10 für Trigger und Echo. Ausgabe von Pulsdauer, Abstand oder „Kein Echo“. Das Zeitlimit von 30 ms weicht von den 18 ms der Fahrfirmware ab. |
| [imu-filter](sensoren/MPU6050_Rover_Filtered.cpp) | Uno mit zusätzlicher MPU6050, gefilterte Orientierungswerte |
| [imu-logik](sensoren/MPU6050_Rover_LogicTest.cpp) | Uno mit zusätzlicher MPU6050, simulierte Motorreaktion |
| [xiao-hallo](boards/ESP32S3_hello_world.cpp) | Separates Seeed-Board, LED und serielle Ausgabe. Typgerechte Ausgabe von Takt, Flash-Größe und Vektorlänge. |

## Ältere Programme mit Motorbefehlen

**Am gesicherten Aufbau prüfen.** Die vier Fahrversuche und die Gesamtdiagnose können die Motoren selbstständig starten. Für Versuche im Stand die separaten Sensorziele verwenden.

| Ziel | Funktion |
|:---|:---|
| [autonom](fahrversuche/Autonomer_Modus.cpp) | Hinderniserkennung und Wende |
| [geradeaus](fahrversuche/PID-geregelte-Geradeausfahrt.cpp) | Geregelte Geradeausfahrt und Wende |
| [phase1](fahrversuche/Phase1_PID_Regelung.cpp) | Geradeausfahrt und Wende mit Wegschätzung |
| [odometrie](fahrversuche/Odometrie-Kalibrierung.cpp) | Vier Schenkel mit 90°-Drehungen, ohne Frontüberwachung |
| [diagnose](diagnose/Hardware-Gesamtdiagnose.cpp) | Motoren, Servo, RGB, Ultraschall, IR und IMU nacheinander testen, ohne Frontüberwachung bei der Motorprobe |

Alle fünf Programme nutzen die [gemeinsame Fehlersperre](experiment_guard.h). Bei fehlender IMU oder fehlgeschlagener Kalibrierung und bei einem IMU-Ausfall im Betrieb stoppt der Antrieb bis zum Reset. Die drei Programme mit Hinderniserkennung prüfen auch den Echostatus vor und während der Wende. Die 5-s-Zeitgrenze begrenzt die blockierende Drehung. Die vollständige Fortschrittskontrolle der Hauptfirmware ist davon getrennt.

Mit `make test-beispiele` laufen die 35 Fehlerproben am Rechner. `pio run -c examples/platformio.ini -e diagnose` baut beispielsweise nur die Gesamtdiagnose.

[Rechnertests und Grenzen](../docs/projekt/README.md) · [SunFounder zum Modusschalter](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_galaxy_shield.html)
