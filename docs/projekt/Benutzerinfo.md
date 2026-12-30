---
titel: "Mars-Rover · Benutzerinfo"
untertitel: "Erste Versuche, Fehlermeldungen und geplante Bedienung"
tags: [GalaxyRVR, Bedienung, Diagnose]
---

# Was kann ich heute ausprobieren?

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

Die eigene Firmware ist ein Fahrversuch mit Geradeausregelung, Wegschätzung und überwachter Wende. Für den Einstieg genügt der Mac. Das Dashboard mit Livebild auf iPhone, iPad und Mac ist ein Entwurf. Es gibt noch keine eigene Bedienadresse und keine Freigabe zur Fahrt.

> [!warning] Einschalten und Reset
>
> Der Rover kann bei gültigen Sensorwerten selbstständig anfahren. Vor dem Einschalten oder Neustart gegen Losfahren sichern. Beim Sensorversuch den Antrieb unabhängig stilllegen. Eine Meldung „PWM 0/0“ beschreibt die Ansteuerung. Das Fahrzeug kann noch ausrollen.

**Erste Probe ohne Rover**

1. Im Terminal den Projektordner `mars_rover_github` mit der Datei `Makefile` öffnen. Benötigt werden GNU Make und ein C++-Compiler, siehe [Entwicklerinfo](Entwicklerinfo.md).
2. `make fehlerfaelle` ausführen. Die drei simulierten Störungen F1, F2 und F3 sollen jeweils mit `OK` enden. Der Rechner überträgt dabei nichts auf das Fahrzeug.
3. Im [Prüfprotokoll](README.md) bei MR-02 nachsehen, wie die Steuerung auf das nächste gültige Signal reagiert. Die Sperre bleibt bis zum Reset bestehen.

**Welches Programm ist geeignet?** Die [Sensorbeispiele](../../examples/README.md) `ultraschall` und `ir` lesen die Frontsensoren aus. Die Gesamtdiagnose und die historischen Fahrversuche können Motoren starten. Beim Kompilieren bleibt das bereits aufgespielte Programm aktiv. Bei unbekanntem Stand den Antrieb gesperrt lassen.

\newpage

# Wie deute ich die Anzeigen?

**MR-01 · Erstes Messblatt.** Für einen später freigegebenen Versuch im Stand das jeweilige Sensorprogramm und den seriellen Monitor mit 115200 Baud verwenden. Kamera und USB teilen sich die serielle Verbindung am Uno. Bei ausbleibender Ausgabe zuerst Programm, Anschluss, Modusschalter und Baudrate prüfen (Unger 2026a).

1. Die [CSV-Vorlage](../../messungen/MR-01-Vorlage.csv) kopieren. Eine Platte mit hellem Karton, danach mit dunklem Stoff bedecken. Licht und Sensoreinstellung gleich lassen.
2. Von der jeweiligen Sensorfront \qtylist{10;15;20;30}{\centi\metre} abmessen. Je Material und Abstand fünf Beobachtungen pro Sensor eintragen.
3. Beim Ultraschall von cm in mm umrechnen. Bei „Kein Echo“ die Messfelder leer lassen und `no_echo` vermerken. Bei IR bedeutet `LOW` einen Treffer. „Frei“ ist keine Bestätigung für den gesamten Fahrweg.

**Fehler der Fahrfirmware** (Codex 2026, MR-02)

| Meldung | Bedeutung | Am gesicherten Aufbau prüfen |
|:-----------|:--------------------------|:------------------------------------|
| F1 | Bewegungsdaten fehlen oder sind ungültig. | MPU6050, Verbindung und Stillstand während der Kalibrierung. |
| F2 | Kein vollständiges Echo. | Ausrichtung, Anschluss und eine ebene Reflexionsfläche in Reichweite. |
| F3 | Abstand unplausibel. | Hindernis im Nahbereich oder verdeckte Sensorfront. Der letzte gute Wert verfällt. |
| F4 | Ausgabe meldet Fehler. | Variante und betroffenen Motor- oder Servokanal feststellen. Die Software erkennt nicht jeden mechanischen Defekt. |

**Wenn der Grund unklar ist.** Antrieb ausgeschaltet lassen. Programmname, Board, Meldung, letzte gültige Anzeige und Beobachtung beim Auftreten notieren. Wiederholte Neustarts können eine neue Fahrentscheidung auslösen.

**Lesebeispiel [KI-Ergänzung].** Vier gültige Ultraschallwerte und ein fehlendes Echo ergeben vier Werte für den Median und einen Ausfall. Den Ausfall separat zählen. Er darf den Abstand weder auf null noch auf einen fiktiven Fernwert setzen.

\newpage

# Wie soll die spätere Bedienung aussehen?

**Geplanter Ablauf aus V0.2** (Unger 2026b). Diese Bedienproben werden erst mit den jeweiligen Modulen möglich. Der Entwurf sieht eigene Firmware, Safari und eine lokale Verbindung vor. Das iPhone oder iPad soll ohne zusätzlichen Rechner und ohne Hersteller-App genügen.

| Arbeitspaket | Bedienprobe und gewünschte Rückmeldung |
|:-------------------|:----------------------------------------------------|
| AP2 und AP3 | Rover-WLAN oder Labornetz auswählen. Am Rover koppeln. Im Cockpit Bildalter, Verbindungszustand und Stoppgrund prüfen. Der Antrieb bleibt gesperrt. |
| AP4 | Im Stand das Steuerrecht übernehmen und bewusst freigeben. Auf iPhone oder iPad den Joystick halten, am Mac die Pfeiltasten verwenden. Loslassen löst Stopp aus. |
| AP5 | Assistenz auswählen. Der Fahrer lenkt. Die Anzeige erklärt, wann der Rover die Fahrt wegen eines Hindernisses begrenzt. |
| AP7 | Ausweichen starten. Bei unklarem Schwenkbereich stehen bleiben und „Weg blockiert“ anzeigen. |
| AP8 | Im Stand ein markiertes Objekt auswählen, Rahmen und Kennung bestätigen. Bei Verdeckung oder einem näheren Hindernis stoppen und das Ziel neu wählen. |

**Gerätewechsel.** Erst anhalten und den Stillstand bestätigen. Dann das Steuerrecht übergeben. Nur ein Gerät darf fahren. Zugelassene Zuschauer dürfen stoppen. Ein eingefrorenes Bild oder eine unterbrochene Verbindung erfordert nach der Wiederkehr eine neue Freigabe.

**Grenze der Bedienung.** Rückwärtsfahrt bleibt gesperrt. Der Stopp auf dem Display ergänzt die unabhängige Abschaltung am Aufbau. Eine Kartenansicht oder Internetfernsteuerung ist nicht vorgesehen.

# Quellen

Codex (2026). [Prüfprotokoll](README.md), MR-02 und Grenzen der Fahrzeugprüfung. GPT-6, OpenAI, 30.12.2026.

Unger, J. (2026a). [Einzelprogramme](../../examples/README.md), [Praxisheft](GalaxyRVR-Praxis.md) und [Messblatt MR-01](../../messungen/README.md). Projektstand `a1e5ea2`, 30.12.2026.

Unger, J. (2026b). [Anforderungsauftrag V0.2](Anforderungsauftrag-V0.2.md), AP2 bis AP8. Planungsstand vom 30.12.2026.
