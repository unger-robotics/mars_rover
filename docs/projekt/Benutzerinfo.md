---
titel: "Mars-Rover · Benutzerinfo"
untertitel: "Curiosity, erste Versuche und geplante Bedienung"
tags: [GalaxyRVR, Curiosity, Bedienung, Diagnose]
---

# Was kann ich heute ausprobieren?

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

\setstretch{1.15}\renewcommand{\arraystretch}{1.16}\setlength{\parskip}{4pt}

**Ohne Hardware einsteigen.** Im Abschnitt zum Lernweg Curiosity lässt sich eine Forschungsfrage auswählen. Für die vorhandene Fahrsteuerung gibt es am Mac eine erste Probe mit drei simulierten Störungen.

Die eigene Firmware regelt die Geradeausfahrt, schätzt den Weg und überwacht eine Wende. Das Dashboard mit Livebild auf iPhone, iPad und Mac ist ein Entwurf. Es gibt noch keine eigene Bedienadresse und keine Freigabe zur Fahrt.

> [!warning] Einschalten und Reset
>
> Der Rover kann bei gültigen Sensorwerten selbstständig anfahren. Vor dem Einschalten oder Neustart gegen Losfahren sichern. Beim Sensorversuch den Antrieb unabhängig stilllegen. Eine Meldung „PWM 0/0“ beschreibt die Ansteuerung. Das Fahrzeug kann noch ausrollen.

**Erste Probe ohne Rover**

1. Im Terminal den Projektordner `mars_rover_github` mit der Datei `Makefile` öffnen. Benötigt werden GNU Make und ein C++-Compiler, siehe [Entwicklerinfo](Entwicklerinfo.md).
2. `make fehlerfaelle` ausführen. Die drei simulierten Störungen F1, F2 und F3 sollen jeweils mit `OK` enden. Der Rechner überträgt dabei nichts auf das Fahrzeug.
3. Im [Prüfprotokoll](README.md) bei MR-02 nachsehen, wie die Steuerung auf das nächste gültige Signal reagiert. Die Sperre bleibt bis zum Reset bestehen.

**Welches Programm ist geeignet?** Die [Sensorbeispiele](../../examples/README.md) `ultraschall` und `ir` lesen die Frontsensoren aus. Die Gesamtdiagnose und die historischen Fahrversuche können Motoren starten. Beim Kompilieren bleibt das bereits aufgespielte Programm aktiv. Bei unbekanntem Stand den Antrieb gesperrt lassen.

\newpage

# Wie steige ich in den Lernweg Curiosity ein?

**[Curiosity – Vom Mars zur mobilen Robotik](Anforderungsauftrag-Curiosity-V0.2.md)** beschreibt zwölf geplante Module. Jedes verbindet eine Entscheidung des Roverteams mit einer naturwissenschaftlichen Frage. Die einzelnen Hefte und Musterlösungen stehen noch aus. Für den Kern sind Papier und Taschenrechner vorgesehen (Codex 2026a, Lernabschnitte).

| Was interessiert mich? | Einstieg im Auftrag V0.2 |
|:----------------------------|:--------------------------------------------|
| Wie kommt der Rover über einen Stein? | C01–C03 · Vom Missionsziel über das Fahrwerk bis zur Kraft am Rad. |
| Warum ändert sich ein Messwert, obwohl der Rover gleich geneigt bleibt? | C04–C06 · In C05 die Winkelreferenz und die Anzeige des Beschleunigungssensors vor, während und nach einem kurzen Beschleunigungsstoß vergleichen. |
| Kann ich dem letzten Kamerabild trauen? | C07–C09 · In C08 prüfen, wie alt das Bild ist. Eine neue Statusmeldung kann auch bei eingefrorenem Bild eintreffen. |
| Was lässt sich aus einem Bohrloch lernen? | C10–C12 · Der Probe „John Klein“ von der Entnahme bis zur Analyse folgen. In C11 prüfen, was für Wasser spricht und welche andere Erklärung möglich bleibt. |

**So lese ich eine Prüfzeile.** Die zweite Zeile in C05 verbindet die Aufgabe C05-T.02 mit dem Kriterium C05-A.02. Die Neigung bleibt gleich. Woran wäre die vorgetäuschte Winkeländerung erkennbar? Erst eine Vermutung aufschreiben, dann mit der rechten Spalte vergleichen. Für Geologie eignet sich die dritte Zeile in C11. Welche Aussage über die Probe wäre allein mit einem Foto möglich?

**Zum Abschluss in C12** eine Aufnahme im Stand mit der Fahrt zu einer neuen Bohrstelle vergleichen. Welche Beobachtung beantwortet die Frage zur Gesteinsschicht noch, wenn Energie knapp ist, der Antrieb geschont werden muss und ein Sensor ausfällt?

**Am eigenen Rover.** Die [Lernübersicht](Lernübersicht_eine-seite-din-a4.md) zeigt passende Versuche. MR-01 vergleicht beispielsweise die Frontsensoren am selben Ziel. Die Neigungsmessung in C05 bleibt eine eigene Aufgabe. Alle Fahrzeugversuche sind freiwillig und erfordern eine gesonderte Freigabe.

\newpage

# Wie deute ich die Anzeigen?

**MR-01 · Erstes Messblatt.** Für einen später freigegebenen Versuch im Stand das jeweilige Sensorprogramm und den seriellen Monitor mit 115200 Baud verwenden. Kamera und USB teilen sich die serielle Verbindung am Uno. Bei ausbleibender Ausgabe zuerst Programm, Anschluss, Modusschalter und Baudrate prüfen (Unger 2026a).

1. Die [CSV-Vorlage](../../messungen/MR-01-Vorlage.csv) kopieren. Eine Platte mit hellem Karton, danach mit dunklem Stoff bedecken. Licht und Sensoreinstellung gleich lassen.
2. Von der jeweiligen Sensorfront \qtylist{10;15;20;30}{\centi\metre} abmessen. Je Material und Abstand fünf Beobachtungen pro Sensor eintragen.
3. Beim Ultraschall von cm in mm umrechnen. Bei „Kein Echo“ die Messfelder leer lassen und `no_echo` vermerken. Bei IR bedeutet `LOW` einen Treffer. „Frei“ ist keine Bestätigung für den gesamten Fahrweg.

**Fehler der Fahrfirmware** (Codex 2026b, MR-02)

| Meldung | Bedeutung | Am gesicherten Aufbau prüfen |
|:-----------|:--------------------------|:------------------------------------|
| F1 | Bewegungsdaten fehlen oder sind ungültig. | MPU6050, Verbindung und Stillstand während der Kalibrierung. |
| F2 | Kein vollständiges Echo. | Ausrichtung, Anschluss und eine ebene Reflexionsfläche in Reichweite. |
| F3 | Abstand unplausibel. | Hindernis im Nahbereich oder verdeckte Sensorfront. Der letzte gute Wert verfällt. |
| F4 | Ausgabe meldet Fehler. | Variante und betroffenen Motor- oder Servokanal feststellen. Die Software erkennt nicht jeden mechanischen Defekt. |

**Wenn der Grund unklar ist.** Antrieb ausgeschaltet lassen. Programmname, Board, Meldung, letzte gültige Anzeige und Beobachtung beim Auftreten notieren. Wiederholte Neustarts können eine neue Fahrentscheidung auslösen.

**Rechenprobe zu MR-01 [KI-Ergänzung].** Bei \qty{200}{\milli\metre} Referenz haben die Werte \qtylist{198;201;202;203}{\milli\metre} den Median \qty{201,5}{\milli\metre}. Der Sensor überschätzt den Abstand um \qty{1,5}{\milli\metre}. Fehlt beim fünften Versuch das Echo, beträgt der Ausfallanteil \qty{20}{\percent}. Der Ausfall geht nicht in den Median ein.

\newpage

# Wie soll die spätere Bedienung aussehen?

**Firmware-Auftrag V0.2** (Unger 2026b). Die Bedienproben werden erst mit den jeweiligen Arbeitspaketen möglich. Der Entwurf sieht eigene Firmware, Safari und eine lokale Verbindung vor. Das iPhone oder iPad soll ohne zusätzlichen Rechner und ohne Hersteller-App genügen.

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

Codex (2026a). *Curiosity – Vom Mars zur mobilen Robotik.* Anforderungsauftrag V0.2, C01–C12 und Versuchsplan. GPT-6, OpenAI, 30.12.2026.

Codex (2026b). [Prüfprotokoll](README.md), MR-02 und Grenzen der Fahrzeugprüfung. GPT-6, OpenAI, 30.12.2026.

Unger, J. (2026a). [Einzelprogramme](../../examples/README.md), [Praxisheft](GalaxyRVR-Praxis.md) und [Messblatt MR-01](../../messungen/README.md). Projektstand `b65b2b8`, 30.12.2026.

Unger, J. (2026b). [Firmware-Auftrag V0.2](Anforderungsauftrag-V0.2.md), AP2 bis AP8. Planungsstand vom 30.12.2026.
