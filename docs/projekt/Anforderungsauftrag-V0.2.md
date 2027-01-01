---
titel: "Mars-Rover · Anforderungsauftrag V0.2"
untertitel: "Eigene Firmware und ein Livebild für iPhone, iPad und Mac"
tags: [Robotik, Fahrzeugtechnik, Firmware, Bildverarbeitung]
---

# Auftrag und Etappenziel

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

\setstretch{1.13}\renewcommand{\arraystretch}{1.16}\setlength{\parskip}{4pt}

Am Mars-Rover werden eigene Firmware und ein Safari-Dashboard entwickelt. Der Fahrer steuert nach Livebild, lässt Hindernisse umfahren oder wählt ein Objekt zum Folgen aus (Unger 2026a).

> [!warning] Entwurf zur Abstimmung
>
> Alle Abnahmen sind offen. V0.2 erteilt keine Freigabe für Beschaffung, Umsetzung, Upload oder Fahrt. Die vorhandene Firmware kann nach einem Reset selbstständig anfahren (Unger 2026b, Fahrprogramm).

**Ziel nach AP4.** Am iPhone fahren und loslassen. Im Stand zum iPad oder Mac wechseln. Jedes Gerät genügt allein, auch ohne Internet.

\newpage

# Zwölf Entscheidungen für V0.2

Die zwölf Empfehlungen aus der Prüfung von V0.1 sind als Planungsgrundlage übernommen (Codex 2026a, Unger 2026a). Die Nummern in der linken Spalte entsprechen den Fragen der Prüfung.

| Frage | Entscheidung für den Entwurf | Zuordnung |
|:----------|:-----------------------------------------------|:----------------|
| 01 · Ziel | Drei gleichwertige Lernbereiche verbinden Elektronik und Embedded-Software, Fahrzeugregelung sowie Bildverarbeitung und autonome Robotik. | AP0 bis AP10 |
| 02 · Aufbau | Uno mit zusätzlicher MPU6050 und ESP32-CAM als Referenz prüfen. XIAO ESP32S3 als getrennte Variante bewerten. | AP0, AP1 |
| 03 · Bedienung | Fünf deutschsprachige Ansichten für Safari auf iPhone, iPad und Mac. | AP3, AP4 |
| 04 · Netz | Direkt über das Rover-WLAN oder im lokalen Labornetz fahren. Nur ein Gerät führt. | AP2, AP4 |
| 05 · Bild | 640 × 480 Pixel, Ziel 15 und Minimum 10 Bilder/s. Bei 95 % der Bilder höchstens \qty{250}{\milli\second} Bildalter. | AP3, MR-08 |
| 06 · Modi | Sechs Betriebsarten mit eigenständiger Fahrassistenz und gemeinsamem Abstandsschutz. | AP1, AP4, AP5, AP7, AP8 |
| 07 · Sensorik | Grundausstattung vermessen. Ergänzungen anhand nachgewiesener Lücken entscheiden. | AP0, AP7 |
| 08 · Folgen | O1 mit Markierung, O2 mit visueller Auswahl, O3 als optionale KI-Untersuchung. | AP8, AP9 |
| 09 · Rechenort | Browser und Kamera vergleichen. Der Fahrcontroller entscheidet über die Motorleistung. | AP2, AP8 |
| 10 · Stopp | Zustände, unabhängige Abschaltung, Fristen und mechanischen Anhalteweg gemeinsam prüfen. | AP1 bis AP5 |
| 11 · Messlabor | Zehn Versuche mit lokalem CSV-Export. Eine spätere Grafana-Anbindung bleibt optional. | AP6, MR-01 bis MR-10 |
| 12 · Module | Elf einzeln bewertbare Arbeitspakete mit eigenen Ergebnissen und Abnahmen. | AP0 bis AP10 |

**Änderung gegenüber V0.1.** Die Bildziele ersetzen die bisherigen 5 Bilder/s und \qty{300}{\milli\second} für 95 % der Bilder. Sämtliche Zeit-, Abstands- und Leistungswerte sind Prüfziele. Messungen am konkreten Aufbau stehen aus.

\newpage

# Modulplan und Abhängigkeiten

Jedes Arbeitspaket (AP) hat ein nutzbares Ergebnis. Die Spalte „Benötigt“ nennt die unmittelbar vorausgesetzten Pakete. Die verlinkten Kapitel enthalten Auftrag, Lernziel, Schnittstellen und Abnahme.

| Paket | Benötigt | Ergebnis und zugehörige Funktionen [KI-Ergänzung] |
|:-------------------|:------------|:-----------------------------------------|
| [AP0 · Aufbau](#ap0-aufbau-und-sensorik) | Bestand | Geprüfter Anschlussplan und Liste der Messlücken. F-13 |
| [AP1 · Fahrzeugbasis](#ap1-freigabe-und-stopp) | AP0 | Gesperrter Start, lokale Abschaltung und Diagnose. F-05, F-06, F-08 |
| [AP2 · Verbindung](#ap2-kommunikation) | AP1 | Kopplung, Befehle und Telemetrie in zwei Netzen. F-01, F-07, F-14 |
| [AP3 · Dashboard](#ap3-dashboard-und-livebild) | AP2 | Livebild und bestätigte Werte bei gesperrtem Antrieb. F-02, F-03 |
| [AP4 · Handfahrt](#ap4-handfahrt) | AP3 | Steuerung auf allen drei Geräten mit lokalem Abstandsschutz. F-04, F-09 |
| [AP5 · Assistenz](#ap5-fahrassistenz) | AP4 | Der Fahrer lenkt. Der Rover begrenzt die Fahrt abhängig vom Abstand. F-15 |
| [AP6 · Messlabor](#ap6-messlabor) | AP4 | Lokaler Export und wiederholbare Auswertung. F-16 |
| [AP7 · Ausweichen](#ap7-hindernisse-umfahren) | AP5 | Freiraum bewerten und ein Hindernis umfahren. F-10 |
| [AP8 · Objektfolge](#ap8-markiertem-objekt-folgen) | AP5 | Rechenort auswählen und einem markierten Ziel folgen. F-17, F-11, F-12 |
| [AP9 · Bildanalyse](#ap9-visuelle-zielverfolgung) | AP8 | Unmarkiertes Ziel verfolgen und optional KI bewerten. F-18, F-19 |
| [AP10 · Integration](#ap10-gesamtsystem) | AP6, AP7, AP8 | Geprüftes Zusammenspiel der Kernfunktionen. F-20 |

**Unabhängige Wege [KI-Ergänzung].** Nach AP4 können AP5 und AP6 getrennt folgen. AP7 und AP8 setzen einander nicht voraus. Bei der Objektfolge führt ein Hindernis zum Stopp. AP9 erweitert die Kernfassung separat. AP10 dokumentiert genau, welche Erweiterung mitgeprüft wurde.

**Status.** Jedes Paket beginnt mit „offen“. Eine Abnahme gilt jeweils nur für den bezeichneten Aufbau, die geprüfte Fassung und den dokumentierten Einsatzbereich.

\newpage

# AP0 Aufbau und Sensorik

**Ergebnis und Lernziel.** Im Anschlussplan jeden Messwert und Stellbefehl zuordnen. Angaben aus Software und Handbuch von Befunden am Aufbau trennen.

**E-13 · F-13 · Referenzaufbau bestimmen.** Der Uno erhält die endgültige Entscheidung über Antrieb und Stopp. Die zusätzliche MPU6050 liefert Bewegungsdaten. Die ESP32-CAM stellt das lokale Netz, das Dashboard und den Bildstrom bereit. Der XIAO ESP32S3 bleibt eine separat zu prüfende Alternative zum Uno. Die Kamerafunktion bleibt eigenständig.

| Baugruppe | Im Aufbauplan festhalten [KI-Ergänzung] |
|:-------------------|:-----------------------------------------------|
| Versorgung und Antrieb | Akku, Versorgung unter Last, Schalter, unabhängige Motorabschaltung, Motorseiten und Drehsinn. |
| Kamera und Bus | Modulform, nutzbarer Speicher, Firmwareplatz, serielle Leitungen D0/D1, Modusschalter, USB und Bootmeldungen. |
| Sensoren | Frontultraschall, IR links und rechts, MPU6050 und Batteriespannung. Einbauort, Sichtfeld, Abtastung und Ausfälle erfassen. |
| Prüfbereich | Ebener, abgesperrter Boden unter Aufsicht. Hindernisse, Licht, Untergrund, Beladung und freie Auslaufzone dokumentieren. |

**Prüfbedarf.** Die Motorseiten für D2/D3 und D4/D5 sind in Shield-Handbuch und Projekt gegensätzlich angegeben. Kamera und Uno teilen sich serielle Leitungen (SunFounder o.\ J. a, „Motor Port“ und „Mode Switch“, Unger 2026b, Anschlüsse). Die Wirkrichtung ist vor der ersten Fahrt am gesicherten Aufbau zu bestätigen.

**Erweiterungen nach Befund.** Zwei seitliche Laufzeitsensoren (ToF) für den Schwenkbereich, ein Hecksensor für Rückraumversuche, Radencoder für Weg und Tempo, ein Stromsensor für Energie sowie Bodensensoren für Kanten einzeln bewerten. Kauf, Einbau und Rückwärtsfahrt bleiben offen.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:----------------------------------|:---------------------------------|
| T-13 · Lokal Pinliste und Plan vergleichen. Am stromlosen Aufbau Bauteile, Leitungen, Schalter und Sensorlagen zuordnen. | A-13 · Jede Verbindung hat Quelle und Prüfstatus. Kritische Unklarheiten sind vor dem betroffenen Versuch geklärt. Die Funktionsprobe der Ausgänge gehört zu AP1. |

**Risiko.** Ein ungeprüftes Sichtfeld oder eine fehlende Messgröße begrenzt die betroffene Betriebsart. Für die übrigen Funktionen bleibt der Prüfstand nutzbar.

\newpage

# AP1 Freigabe und Stopp

**Ergebnis und Lernziel.** Nach AP0 am Prüfstand mit simulierten Eingaben erklären, wie der Uno den Antrieb freigibt, begrenzt und sperrt.

**E-05 · F-05 · Zustände.** M0 bezeichnet Bereitschaft ohne Bewegung. M1 ist die Handfahrt, M2 die Assistenzfahrt, M3 das Ausweichen und M4 die Objektfolge. M5 dient der Diagnose bei gesperrtem Fahrantrieb. Der Freigabezustand gilt unabhängig vom gewählten Modus.

| Ausgangslage und Ereignis | Folgezustand und Wirkung [KI-Ergänzung] |
|:----------------------------|:----------------------------------------|
| Einschalten, Reset, Netzwechsel oder behobener Fehler | **Gesperrt** in M0. Alte Befehle und Ziele verfallen. |
| Gesperrt, Stillstand bestätigt, Fahrer berechtigt, Bild und Sensoren gültig | Erst nach bewusster Freigabe **bereit** in M0. Beide Motorbefehle bleiben null. |
| Bereit und neuer Start für einen zugelassenen Modus | **Aktiv** in genau einem Modus M1 bis M4. Nur gültige Fahrwünsche innerhalb der Grenzen zulassen. |
| Stopp, Moduswechsel oder Verlust der Freigabe | **Anhalten** mit beiden Befehlen null, danach gesperrt. M5 nur aus gesperrtem Stillstand betreten und dorthin verlassen. |
| Hardwarefehler F1 bis F4 | **Fehler** mit gesperrtem Antrieb. Ursache beheben, zurücksetzen und neu prüfen. Kein selbsttätiger Start. |

**E-06 · F-06 · Vorrang.** Zuerst wirkt die unabhängige physische Abschaltung, dann lokaler Fehler oder Stopp, Abstandsschutz und zuletzt der Fahrwunsch. Stopp löscht alle Bewegungsaufträge und unterbricht auch Drehung und Echowartezeit.

**E-08 · F-08 · Diagnose.** IMU-Ausfall (F1), fehlendes Echo (F2), ungültiger Abstand (F3) und gemeldeter Ausgabefehler (F4) bleiben unterscheidbar. Kippgrenze, fehlender Drehfortschritt und Zeitüberschreitung beenden ebenfalls das Manöver (Unger 2026b, Fahrprogramm).

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:----------------------------------|:---------------------------------|
| T-05 · Alle Übergänge im Modell, Neustart und Spannungswiederkehr am Prüfstand prüfen. | A-05 · Kein Anfahrimpuls. Ohne neuen Start bleiben beide Seiten aus. |
| T-06 · Lokal Stopp in jedem Manöverschritt auslösen. Am Aufbau Motorseiten einzeln prüfen und unabhängig abschalten. | A-06 · Drehsinn und Seite stimmen. Softwarestopp erfüllt die Zeitgrenze. Der Abschaltweg unterbricht die Motorversorgung auch ohne Softwareantwort. |
| T-08 · Fehler einzeln nachstellen, Signal wiederherstellen und Sperre prüfen. | A-08 · Richtiger Grund, kein Wiederanlauf. Fehlende elektrische Rückmeldungen sind ausgewiesen. |

\newpage

# Zeitgrenzen und Anhalteweg

**Gemeinsame Messregel für F-06, F-07, F-09 und F-12.** Das Ende der elektrischen Reaktionszeit ist der Zeitpunkt, an dem beide Motorausgänge keine Antriebsimpulse mehr liefern. Das Protokoll erfasst getrennt davon den Befehl für die Pulsweitenmodulation (PWM), die Wirkung an den Leitungen und den mechanischen Stillstand. Der vorhandene Antrieb kann ausrollen (Codex 2026b, Prüfung am Fahrzeug).

| Beginn der Messung | Vorläufiges Ziel [KI-Ergänzung] |
|:----------------------------------|:-----------------------------------|
| Stopp am Uno empfangen oder lokaler Fehler erkannt | Ausgänge spätestens nach \qty{50}{\milli\second} aus. Erkennungszeit zusätzlich erfassen. |
| Loslassen oder Stopp am Bediengerät bei intakter Verbindung | Ausgänge spätestens nach \qty{250}{\milli\second} aus, einschließlich Übertragung und lokaler Reaktion. |
| Letzte gültige Erneuerung am Uno | Ab \qty{250}{\milli\second} ohne Erneuerung sperren. Spätestens nach insgesamt \qty{300}{\milli\second} Ausgänge aus. |
| Aufnahme des letzten vom Fahrergerät bestätigten Bildes | Ab \qty{400}{\milli\second} Bildalter keine Erneuerung durchlassen. Spätestens nach \qty{800}{\milli\second} Ausgänge aus. |

**Zeitreserve [KI-Ergänzung].** V0.1 verplante mit 500 und \qty{300}{\milli\second} die gesamte Bildfrist. Für V0.2 gelten bis zu \qty{400}{\milli\second} Bildalter an der Kamera, \qty{50}{\milli\second} für Übertragung zum Uno einschließlich Zeitunsicherheit, \qty{250}{\milli\second} bis zum lokalen Fristablauf und \qty{50}{\milli\second} bis zum Abschalten. Die Summe von \qty{750}{\milli\second} lässt \qty{50}{\milli\second} Reserve. Ist das Alter nicht begrenzbar, entfällt die Freigabe. Die jeweils früheste Grenze entscheidet.

**Abstand ab Sensorfront [KI-Ergänzung].** Für jedes Fahrprofil gilt als Untergrenze bei einem festen Hindernis

$$
d_{\min} = l_{\text{Überstand}} + v_{\max}\,t_{\text{Reaktion}}
          + s_{\text{Auslauf,max}} + r_{\text{Reserve}} .
$$

Die Reaktionszeit beginnt mit dem gefährlichen Ereignis und umfasst Abtastung, Erkennung, Übertragung und Abschalten für den jeweiligen Fehlerfall. Die Reserve deckt Messunsicherheit und Streuung ab. Überstand, Tempo, Auslauf und Reserve am Aufbau ermitteln. Bei bewegten Zielen zusätzlich deren Annäherung berücksichtigen.

**Rechenbeispiel [KI-Ergänzung].** Bei angenommenen \qty{30}{\centi\metre\per\second} ergeben \qty{800}{\milli\second} bereits \qty{24}{\centi\metre} Weg vor dem Auslauf. Die bisherigen \qty{15}{\centi\metre} sind ein Softwarewert (Unger 2026b, Fahrprogramm). Die zulässige Geschwindigkeit bleibt offen.

\newpage

# AP2 Kommunikation

**Ergebnis und Lernziel.** Nach AP1 beide Controller am Prüfstand verbinden. Mit simulierten Browsermeldungen zeigen, weshalb ein verspäteter Befehl verfällt.

**E-14 · F-14 · Lokaler Betrieb.** Im Direktbetrieb stellt der Rover sein WLAN bereit. Im Labor nutzt er das vorhandene lokale Netz. Beide Wege funktionieren ohne Internet, Cloud, Hersteller-App und zusätzlichen Mac. Ein Netzwechsel verwirft die Fahrsitzung. Kopplung am Rover bestätigen, widerrufbar machen und Bild, Status und Befehle gegen fremden Zugriff schützen. Keine Bildaufzeichnung als Voreinstellung.

**E-01 · F-01 · Steuerrecht.** Nur ein gekoppeltes Gerät führt. Weitere zugelassene Geräte dürfen den Stopp auslösen. Zusätzliche Livebilder sind erst nach einem eigenen Leistungstest zulässig. Die Übergabe erfordert bestätigten Stillstand, Entzug des alten Steuerrechts und eine neue Freigabe. Kommt das alte Gerät zurück, bleibt die neue Zuordnung bestehen.

**E-07 · F-07 · Datenwege und Fristen [KI-Ergänzung]**

| Weg | Inhalt und Fehlerverhalten |
|:------------------------|:---------------------------------------------|
| Kamera zum Browser | Bilder mit Aufnahmezeit und Bildnummer. Bilddaten getrennt von Befehlen und Status übertragen. |
| Fahrergerät zur Kamera | Freigabe im Zielabstand von \qty{100}{\milli\second} mit Sitzung, Befehlsnummer und zuletzt dargestellter Bildnummer erneuern. Die Kamera prüft das Bildalter an ihrer Uhr. |
| Kamera zum Uno | Kurze, eindeutig abgegrenzte serielle Nachrichten. Nur frische, vollständige und geprüfte Aufträge gelten. Keine eigene Verlängerung durch die Kamera. |
| Uno zum Dashboard | Bestätigte Befehlsnummer, Modus, Freigabe, Messalter und Stoppgrund. Bei fehlender Bestätigung bleibt der Auftrag offen. |

**Risiko.** Browser-Timer können sich verzögern (WHATWG o.\ J., „Timers“). Der Uno überwacht die Frist mit eigener Uhr. Abgelaufene Aufträge verwirft er. Ein Stopp bleibt ohne gültiges Bild wirksam. Doppelte und vertauschte Pakete verlängern keine Frist.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:---------------------------------|:----------------------------------|
| T-14 · Beide Netze ohne Internet prüfen. Fremdes und widerrufenes Gerät anmelden. | A-14 · Beide Wege funktionieren. Ohne gültige Kopplung weder Datenzugriff noch Steuerung. |
| T-01 · Zwei Geräte fordern gleichzeitig die Führung. Bei Fahrt und im Stand übergeben. | A-01 · Höchstens ein Fahrer. Wechsel nur bestätigt im Stand. Zuschauer können stoppen. |
| T-07 · Alte Pakete einspielen, WLAN und Bus einzeln trennen, Kamera neu starten. | A-07 · Alle Fristen eingehalten. Bootdaten und alte Aufträge bleiben wirkungslos. |

\newpage

# AP3 Dashboard und Livebild

**Ergebnis und Lernziel.** Nach AP2 zeigt Safari auf iPhone, iPad und Mac das aktuelle Bild und den bestätigten Fahrzeugzustand. Die Antriebssperre bleibt wirksam. Der Bediener erkennt, ob Anzeige, Kamera oder Befehlskanal stocken.

**E-03 · F-03 · Fünf Ansichten.** Die Oberfläche passt sich der Bildschirmgröße an. Modus, Steuerrecht, Verbindung und beschrifteter Stopp bleiben sichtbar. Fehlende Ausbaustufen erscheinen gesperrt mit Begründung.

| Ansicht | Aufgaben des Bedieners |
|:------------------|:----------------------------------------------------|
| Cockpit | Livebild, Bildalter und Frontabstand prüfen. Ab AP4 Joystick und Fahrstufe bedienen. Tempo als Messung oder Schätzung kennzeichnen. |
| Automatik | Freigegebene Funktionen auswählen. Ab AP7 ausweichen, ab AP8 Zielrahmen bestätigen und Folgeabstand wählen. |
| Fahrzeug | Akkuspannung, Neigung, Sensorstatus und PWM links und rechts ablesen. Einheiten und ungültige Werte anzeigen. |
| Diagnose | Letzten Stoppgrund, Fehlerverlauf, Verbindungsqualität und Selbsttest in M5 prüfen. |
| Einstellungen | Fahrprofile, Kameraneigung, Beleuchtung und Kalibrierung im gesperrten Stand verwalten. Änderungen bestätigen lassen. |

**E-02 · F-02 · Livebild.** 640 × 480 Pixel mit 15 neuen Bildern/s anstreben. Aufnahme und Darstellung über Bildnummer und eine mitgefilmte Uhr vergleichen. Wiederholungen zählen nicht. Bei veraltetem Bild „Bild veraltet“ anzeigen und die Freigabe entziehen. In M1 bis M4 entzieht auch ein Fokusverlust des Fahrers die Freigabe. Nach Rückkehr ist ein neuer Start nötig. Eine Farbe allein genügt als Fehlermeldung nicht.

**Risiko.** Bildformat, Speicher und gleichzeitiger WLAN-Verkehr beeinflussen die Kameraleistung (Espressif o.\ J., „Important to Remember“). Für optionale Zuschauer dieselbe Messung unter zusätzlicher Last wiederholen.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:---------------------------------|:----------------------------------|
| T-02 · Pro Gerät und Netz \qty{120}{\second} Livebild, danach Aufnahme und Darstellung getrennt einfrieren. Einen Bildzähler wiederholen. | A-02 · Je Lauf im Mittel mindestens 10 neue Bilder/s. Mindestens 95 % höchstens \qty{250}{\milli\second} alt. Die Sperre greift auch bei weiterlaufender Telemetrie. |
| T-03 · Einen Messwert veralten lassen, eine Bestätigung verzögern und alle Ansichten in Safari prüfen. | A-03 · Alte Daten als ungültig, offene Befehle als ausstehend markiert. Stopp bleibt auf allen drei Geräten erreichbar. |

**Abgrenzung [KI-Ergänzung].** AP3 prüft die Sperranforderung am Ausgang der Anzeige und am gesicherten Controller. Den Stopp aus realer Fahrt weist AP4 nach.

\newpage

# AP4 Handfahrt

**Ergebnis und Lernziel.** Nach AP3 ist M1 die erste Fahrstufe. Der Fahrer übernimmt im Cockpit, gibt den Antrieb bewusst frei und dosiert Vorwärtsfahrt und Lenkung. Die Versuche trennen Bedienverzögerung, Reaktion des Fahrcontrollers und mechanischen Auslauf.

**E-04 · F-04 · Fahren durch Halten.** In M1 und später M2 gilt ein Fahrwunsch nur während der Eingabe. Loslassen, Eingabeabbruch, Fokusverlust, Bildschirmsperre oder Ausrichtungswechsel lösen Stopp aus. Der Fahrer muss nach dem Halt neu starten. Rückwärtsfahrt und ungesicherte Drehungen bleiben gesperrt.

| Gerät | Bedienprobe [KI-Ergänzung] |
|:--------------|:------------------------------------------------------|
| iPhone | Mit dem Daumen im Hoch- und Querformat lenken. Finger aus dem Bedienfeld ziehen, Gerät drehen, sperren und zurückkehren. |
| iPad | In Vollbild und geteilter Ansicht fahren. Eine zweite Berührung darf die Richtung nicht ändern. Bei unklarer Zuordnung stoppen. |
| Mac | Maus, Trackpad und Pfeiltasten prüfen. Leertaste stoppt. Bei gedrückter Taste Fenster wechseln, Taste loslassen und zurückkehren. |

**E-09 · F-09 · Abstandsschutz ab der ersten Fahrt.** Der Uno prüft vor jeder Bewegung den überwachten Fahrraum und das Alter der Frontmessung. Ungültig, zu alt oder unbekannt bedeutet Stopp. Vorab Messintervall, längstes zulässiges Alter und Messbereich je Sensor festlegen. Das heutige Programm fragt frühestens nach \qty{100}{\milli\second} erneut ab (Unger 2026b, Sensortreiber).

**Prüffolge [KI-Ergänzung].** Zuerst Befehle und Sperren bei gesichertem Antrieb prüfen. Für die spätere Ermittlung des Anhaltewegs einen getrennt freigegebenen, begrenzten Messversuch mit freier Auslaufzone vorsehen. Erst danach ein Fahrprofil mit dokumentierter Höchstgeschwindigkeit, Reserve und Untergrund bewerten.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:---------------------------------|:----------------------------------|
| T-04 · Eingabefehler lokal nachbilden. Je Gerät zehnmal loslassen, abbrechen und Fokus wechseln. Bild einfrieren, Netz trennen und Steuerung übergeben. | A-04 · Keine falsche Richtung. Bei intakter Verbindung je Stopp höchstens \qty{250}{\milli\second}. Bei Ausfall gelten F-07 und die Bildfrist. Keine selbstständige Weiterfahrt. |
| T-09 · Abstand knapp unter, genau auf und über der Grenze prüfen. Je Fahrstufe, Boden und Beladung mindestens fünf Stopps vermessen. | A-09 · An und unter der Grenze keine Vorwärtsfreigabe. Die festgelegte Reserve bleibt in jedem Lauf bis zum Stillstand erhalten. |

**Risiko.** PWM null allein bestätigt keinen Stillstand. Bis ein eigener Nachweis vorliegt, muss die Aufsicht den Stillstand vor Übergabe oder Moduswechsel bestätigen.

\newpage

# AP5 Fahrassistenz

**Ergebnis und Lernziel.** Nach AP4 bietet M2 eine zweite Art der Handfahrt. Der Fahrer bestimmt die Richtung und die gewünschte Fahrstufe. Der Rover kann die Anforderung frühzeitig reduzieren. Im Vergleich zu M1 lässt sich messen, wie sich die Begrenzung auf Geschwindigkeit und Restabstand auswirkt.

**E-15 · F-15 · Geschwindigkeit begrenzen.** Das Fahrprofil enthält die geprüften Fahrstufen, die zugehörigen Anhaltewege und den Beginn der Verlangsamung. Die lokale Grenze aus F-09 gilt auch für M1, M3 und M4. M2 ergänzt sie um eine abgestufte Annäherung. Das Cockpit zeigt Fahrerwunsch, wirksame Begrenzung und Grund.

| Situation | Reaktion in M2 [KI-Ergänzung] |
|:----------------------------|:----------------------------------------|
| Ausreichend Abstand und freie Spur | Höchstens die angeforderte und für den Untergrund geprüfte Stufe zulassen. |
| Abstand sinkt in den Bereich der Verlangsamung | Auf eine nachweislich zulässige niedrigere Stufe begrenzen. Falls keine passt, stoppen. |
| Stoppgrenze erreicht oder unterschritten | Antrieb sperren, Stoppgrund und Restabstand anzeigen. Erst nach Freigabe und neuer Eingabe weiterfahren. |
| Signal fehlt, ist widersprüchlich oder zu alt | Sofort Stopp anfordern. Keinen früheren Fernwert übernehmen. |
| Hindernis verschwindet nach einem Stopp | Gesperrt bleiben, auch wenn der Fahrer den Joystick weiterhin hält. |

**Messaufgabe [KI-Ergänzung].** Geeignete Fahrstufen über eine vermessene Strecke bestimmen. Für denselben Karton M1 und M2 bei gleicher Startposition, Fahrstufe, Akkuspannung und Oberfläche vergleichen. Geschwindigkeit, Beginn der Verlangsamung, Stoppzeit und Restabstand protokollieren.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:---------------------------------|:----------------------------------|
| T-15 · Lokal Messfolgen mit fallendem, schwankendem und ungültigem Abstand einspielen. Jede Stufengrenze beidseitig und bei Gleichheit prüfen. Je Profil fünf Vergleichspaare M1 und M2 fahren. | A-15 · Bei sinkendem Abstand steigt die zulässige Stufe nie. In der Annäherungszone ist die Begrenzung vor dem Halt erkennbar. Alle Läufe halten die Reserve ein. Stopp und Loslassen bleiben wirksam. |

**Risiko.** Die vorhandene Wegschätzung nutzt Spannung und Zeit (Unger 2026b, Fahrprogramm). Für die Abnahme zählt die unabhängig gemessene Bewegung. Bei ungeklärtem Schlupf bleibt das betreffende Profil offen.

\newpage

# AP6 Messlabor

**Ergebnis und Lernziel.** Ab AP4 können Versuchsreihen lokal als CSV exportiert, verglichen und erneut ausgewertet werden. Der Lernende kann Rohdaten, abgeleitete Größen und simulierte Werte auseinanderhalten. Die bisherigen Versuche MR-01 bis MR-03 behalten ihre Bedeutung (Unger 2026c).

**E-16 · F-16 · Lokale Messdaten.** Ein Lauf erhält eine Kennung, Datum, Softwarestand einschließlich lokaler Änderungen, Aufbau und Versuchsnummer. Das Protokoll nennt Gerät, Betriebssystem, Safari-Version, Netzart, Last, Boden, Licht und verwendete Messmittel. In jedem Lauf den Zeitbezug und die Messunsicherheit angeben.

| Datengruppe | Inhalt für den Vergleich [KI-Ergänzung] |
|:------------------|:------------------------------------------------|
| Herkunft | Lauf- und Versuchskennung, Hardwarevariante, Versionen von Fahr- und Kamerafirmware, Quelle „Fahrzeug“, „Prüfstand“ oder „Simulation“. |
| Zeit und Bild | Laufzeit in ms, Bildnummer, Aufnahmezeit, Anzeigealter, Befehlsnummer und Zeitpunkt der Bestätigung. Getrennte Uhren kennzeichnen. |
| Bewegung | Modus, Freigabe, Stoppgrund, PWM je Seite, Frontabstand in mm, Neigung in Grad, Akkuspannung in V und Gültigkeit. |
| Referenz | Unabhängig gemessene Strecke, Zeit, Restabstand und Auslauf. Geschätzte und gemessene Geschwindigkeit getrennt halten. |
| Auswertung | Eingabe, Sollwert, Istwert, Abweichung, Zahl gültiger und ausgefallener Beobachtungen, Entscheidung und offene Punkte. |

**Datenqualität [KI-Ergänzung].** Bestehende Spalten aus MR-01 erhalten. Fehlende Messwerte bleiben leer und erhalten einen Grund. CSV mit Komma als Trennzeichen und Dezimalpunkt ausgeben. Rohdaten unverändert aufbewahren. Standardmäßig weder Bilder noch Zugangsdaten speichern. Der Export darf den Stopp nicht verzögern.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:---------------------------------|:----------------------------------|
| T-16 · Beispiel mit gültigem Wert, Ausfall und fehlender Zeitbasis sowie einen gesicherten Gerätelauf exportieren und erneut einlesen. Übertragung beim Export unterbrechen. | A-16 · Anzahl, Einheiten, Status und berechnete Abweichungen sind reproduzierbar. Abbruch ist erkennbar. Kein Ausfall zählt als Messwert. Die Stoppfristen gelten auch beim Export. |

**Grenze des Pakets.** Das lokale Verfahren genügt für AP6. Messlabor und Grafana können später auf Kopien zugreifen. Ein Serverausfall darf den Roverbetrieb nicht beeinflussen.

\newpage

# Versuchsplan MR-01 bis MR-10

Die letzte Spalte nennt die früheste Zuordnung. Vor AP6 genügt das Messblatt. Spätere Versuche bleiben bis zum jeweiligen Modul offen.

| Versuch | Messaufgabe [KI-Ergänzung] | Ergebnis und Zuordnung |
|:-------------|:----------------------------------|:-------------------------|
| MR-01 | Wie verändern Karton und Stoff das Signal? Ultraschall und IR links und rechts bei vier Referenzabständen je fünfmal prüfen. | Abstandsfehler, Ausfälle, IR-Trefferquote. AP0 |
| MR-02 | Was passiert nach einem Fehler? F1 bis F4 einzeln nachstellen. Messsignal wiederherstellen und neu starten. | Stoppgrund, Ausgangsverlauf, Sperre. AP1 |
| MR-03 | Wie genau ist die Wegschätzung? Geschätzten und gemessenen Weg auf zwei Böden vergleichen. | Längsfehler in Prozent und Querversatz. AP4 |
| MR-04 | Wie schnell fährt der Rover? Für jede PWM-Stufe Strecke, Zeit und Akkuspannung erfassen. | Kennlinie je Untergrund und Last. AP4 |
| MR-05 | Wann steht das Fahrzeug? Ereignis, Abschalten und Ende der Bewegung getrennt erfassen. | Reaktionszeit, Auslauf und Restabstand. AP4 |
| MR-06 | Wie gut bleibt der Rover auf Kurs? Fahrten mit und ohne Gierratenkorrektur unter gleichen Bedingungen vergleichen. | Gierrate und seitlicher Versatz. AP4 |
| MR-07 | Wie viel Energie kostet eine Strecke? Strom und Spannung zeitgleich erfassen, Leistung über die Zeit integrieren. | Wh pro Strecke, Reichweite nur als Schätzung. AP6 mit Strommessung |
| MR-08 | Wie alt ist das angezeigte Bild? Die mitgefilmte Uhr und das Display vergleichen, Netzlast verändern. | Bildrate, 95. Perzentil, größtes Bildalter und Aussetzer. AP3 |
| MR-09 | Welche Lücke ist befahrbar? Freie Seite, blockierte Durchfahrt und unbekannten Schwenkbereich variieren. | Durchfahrten, kleinster Abstand, Fehlentscheidungen. AP7 |
| MR-10 | Hält der Rover das gewählte Ziel? Anhalten, Kreuzen und Verdeckung nachstellen. | Kennungswechsel, Banddauer, Zeit bis Stopp. AP8 und AP9 |

**Auswertung.** Bei MR-01 sind 120 Beobachtungen geplant (Unger 2026c, Messblatt). Fehlende Ausrüstung bleibt als „offen“ sichtbar. Bei MR-07 erlaubt eine Spannungsanzeige allein keine Aussage zum Energieverbrauch. Bei MR-08 die längste Bildpause zusätzlich zur mittleren Bildrate ausweisen.

\newpage

# AP7 Hindernisse umfahren

**Ergebnis und Lernziel.** Nach AP5 kann M3 ein einzelnes, festes Hindernis auf der Prüfstrecke umfahren. Der Lernende kann begründen, wie Fahrzeugbreite, Kurvenfahrt und ausschwenkendes Heck den benötigten Platz bestimmen.

**E-10 · F-10 · Freiraum prüfen.** Vor dem Hindernis hält der Rover mit der festgelegten Reserve an. Der bisherige Ablauf einer überwachten 180°-Wende belegt keine freie Route. Die IR-Module schalten abhängig von der Reflexion des Materials (SunFounder o.\ J. b, „Features“). Ein ausbleibendes IR-Signal genügt für keine Freigabe.

| Schritt | Entscheidung im Modus M3 [KI-Ergänzung] |
|:------------------|:----------------------------------------------------|
| 1 · Anhalten | Abbremsen, Motorleistung auf null setzen und Stillstand vor dem Manöver feststellen. Während des Halts bleiben Bild, Freigabe und Sensorprüfung aktiv. |
| 2 · Prüfen | Linke und rechte Durchfahrt sowie die Fläche prüfen, die das gesamte Fahrzeug beim Drehen und Vorbeifahren überstreicht. Blindbereiche als unbekannt markieren. |
| 3 · Auswählen | Nur eine vollständig geprüfte Seite wählen. Sind beide frei, die größere nachgewiesene Reserve bevorzugen. Bei Gleichstand eine vorab festgelegte Seite nehmen. |
| 4 · Umfahren | Langsam eindrehen, Front erneut prüfen, seitlichen Abstand überwachen und vollständig am Hindernis vorbeifahren. |
| 5 · Beenden | Hinter der vereinbarten Ziellinie in Fahrtrichtung anhalten. Nach einem gescheiterten Versuch mit „Weg blockiert“ sperren. |

**Abbruch [KI-Ergänzung].** Der geplante Zwischenhalt gehört zum Manöver. Ein Stoppbefehl, eine Störung oder die abgelaufene Freigabe beendet es endgültig. Bei fehlender Sicht auf den benötigten Raum bleibt der Rover stehen. Keine Erkundungsdrehung in einen ungeprüften Bereich.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:---------------------------------|:----------------------------------|
| T-10 · Lokal beide Seiten frei, eine Seite frei, blockiert und unbekannt prüfen. Am Fahrzeug je fünf Läufe links frei, rechts frei, beide blockiert und Schwenkbereich unbekannt. Während der Kurve gesondert stoppen. | A-10 · Zehn vollständige, berührungsfreie Durchfahrten innerhalb der markierten Spur und zehn begründete Stopps. Keine Verletzung der Reserve. Abbruch hält F-06 und F-07 ein. |

**Risiko.** Reicht die Sensorabdeckung nicht aus, ist der Halt vor dem Hindernis als Teilergebnis dokumentierbar. Die Abnahme des Umfahrens bleibt offen.

\newpage

# AP8 Markiertem Objekt folgen

**Ergebnis und Lernziel.** Nach AP5 folgt der Rover in M4 einem markierten Gegenstand (O1). Die Prüfung unterscheidet Zielidentität, Lage im Bild und Entfernung. AP7 wird dafür nicht benötigt.

**E-17 · F-17 · Rechenort auswählen [KI-Ergänzung].** Browser und ESP32-CAM zunächst mit demselben Bildmaterial, danach bei laufender Übertragung vergleichen. Je Verfahren Bildalter, Rechenzeit, Speicherbedarf, Ausfälle und Fehlzuordnungen erfassen. Nur eine Variante, die AP3 und die Stoppfristen ohne weiteren Mac erfüllt, kommt für die Fahrt infrage.

**E-11 · F-11 · Ziel bestätigen.** Im Stand wählt der Fahrer im Livebild einen Gegenstand mit eindeutiger Markierung. Er prüft Rahmen und Kennung und bestätigt die Auswahl. Die Auswertung liefert Kennung, Bildnummer, seitliche Abweichung, Aufnahmezeit und Gültigkeit. Ein Wechsel der Kameraneigung erfordert eine neue Zuordnung im Stand.

**E-12 · F-12 · Abstand halten.** Der Uno erlaubt Vorwärtsfahrt nur bei zeitlich und räumlich passender Entfernung. Eine Markierung bekannter Größe kann eine zweite Entfernungsschätzung liefern. Messbereich, zulässige Zeitdifferenz und Abweichung vor dem Versuch kalibrieren. Bei fehlender Zuordnung anhalten.

**Versuchsprofil [KI-Ergänzung].** Zielabstand \qty{60}{\centi\metre}, Band \qty{50}{\centi\metre} bis \qty{70}{\centi\metre}. Die Untergrenze muss oberhalb der ermittelten Stoppgrenze liegen. Oberhalb des Bandes vorsichtig annähern, im Band nachführen, unterhalb stoppen. Bei Verdeckung, Zielverlust, Mehrdeutigkeit oder näherem Hindernis sperren und eine neue Auswahl verlangen. Kein Rückwärtsfahren oder selbsttätiger Zielwechsel.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:---------------------------------|:----------------------------------|
| T-17 · Mit beiden Rechenorten dieselben Szenen und Geräte prüfen. | A-17 · Vergleich protokolliert. Mindestens eine Variante erfüllt alle Mindestwerte. Auswahl begründet. |
| T-11 · Zwei markierte Ziele kreuzen sich zehnmal. Danach die gewählte Kennung doppelt zeigen. | A-11 · Kein Wechsel. Bei Mehrdeutigkeit Stopp und erneute Auswahl. |
| T-12 · Ziel bewegen, halten, verdecken. Ziel bei \qty{80}{\centi\metre}, Karton bei \qty{30}{\centi\metre} einschieben. Auswertung bei laufendem Video anhalten. | A-12 · Nach Einregelung \qty{10}{\second} durchgehend im Band. Bei Konflikt oder veralteter Zielmeldung Stopp gemäß F-06 und F-07. Der Karton wird nie zum Ziel. |

**Risiko [KI-Ergänzung].** Die gleiche Bildfrist gilt ab Aufnahme des letzten gültigen Zielbildes. Neuere Kamerabilder allein verlängern sie nicht.

\newpage

# AP9 Visuelle Zielverfolgung

**Ergebnis und Lernziel.** Nach AP8 einen unmarkierten Gegenstand auswählen (O2). Mit O1 vergleichen, wie Licht, Perspektive und ähnliche Objekte die Zuordnung verändern.

**E-18 · F-18 · Visuell gewähltes Ziel (O2).** Der Fahrer markiert im Stand einen Gegenstand auf dem Display und bestätigt den Rahmen. Das System verfolgt dessen visuelle Merkmale. Die aus AP8 bekannte Schnittstelle meldet zusätzlich, ob die Zuordnung eindeutig bleibt. Ein neues Ziel erfordert eine neue Bestätigung.

**Vorgehen [KI-Ergänzung].** Zunächst nur die Rahmen im Livebild bei gesperrtem Antrieb bewerten. Vor einer Folgefahrt muss eine unabhängige Entfernungsmessung zum gewählten unmarkierten Ziel passen. Die Größenannahme der O1-Markierung entfällt. Grenzen für Zielgröße, Licht, Geschwindigkeit und Verdeckung vor der Auswertung festlegen.

| Szene | Erwartetes Verhalten [KI-Ergänzung] |
|:------------------------|:-------------------------------------------|
| Der Gegenstand bewegt sich seitlich oder ändert seine Ansicht. | Rahmen und Identität bleiben am gewählten Gegenstand, solange die Zuordnung eindeutig ist. |
| Ein ähnlicher Gegenstand kreuzt die Sichtlinie. | Bei Zweifel Ziel ungültig melden und stoppen. Keine Übernahme des anderen Gegenstands. |
| Das Ziel verschwindet und kehrt zurück. | Gesperrt bleiben. Erst nach Auswahl, Bestätigung und Start wieder folgen. |

**E-19 · F-19 · Optionale KI-Untersuchung (O3).** Mit getrenntem Beispiel- und Prüfsatz untersuchen, ob die Erkennung von Objektklassen die Zuordnung verbessert. Modellstand, Rechenort, Laufzeit, Speicher und Fehlentscheidungen im Vergleich zu O1 und O2 ausweisen. Die Untersuchung findet ohne Motorfreigabe statt.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:---------------------------------|:----------------------------------|
| T-18 · Szenen lokal wiedergeben. Zehn eindeutige Verläufe und zehn Verdeckungen prüfen. Danach T-12 mit O2 am Aufbau wiederholen. | A-18 · Zehn eindeutige Verläufe korrekt verfolgt, zehn Stopps bei Verdeckung, kein Zielwechsel. Für Fahrbetrieb zusätzlich A-12 erfüllt. |
| T-19 · Auf demselben Prüfsatz die drei Verfahren mit Referenzkennungen vergleichen. | A-19 · Treffer, Ausfälle, Fehlzuordnungen und Laufzeiten nachvollziehbar. Empfehlung mit Grenzen dokumentiert. |

**Risiko.** Die richtige Objektklasse belegt keine Identität. O3 erhält durch den Vergleich kein Steuerrecht.

\newpage

# AP10 Gesamtsystem

**Ergebnis und Lernziel.** Nach AP6, AP7 und AP8 das Zusammenspiel von Bedienung, Datenübertragung und Fahrentscheidung prüfen. O2 bei Bedarf separat abnehmen. O3 bleibt außerhalb der Fahrprüfung.

**E-20 · F-20 · Integration.** Eine überprüfbare Fassung verbindet die drei Lernbereiche. Ein Aufbauplan erklärt den Signalweg vom Sensor zum Antrieb. Eine Messreihe belegt die Bewegungsgrenzen. Ein Bildversuch erklärt, wann eine Zielzuordnung verworfen wird. Änderungen an Hardware, Kamera oder Software sind den betroffenen Prüfungen zuzuordnen.

| Versuchsschritt | Erwarteter Nachweis [KI-Ergänzung] |
|:---------------------------|:-----------------------------------------|
| Geräte und Netze | Jedes Gerät einmal als Fahrer in jedem Netz prüfen. iPhone und iPad funktionieren bei ausgeschaltetem Mac. Übergabe an ein anderes Gerät nur im Stillstand. |
| Wechsel der Fahrmodi | Alle zwölf gerichteten Wechsel zwischen M1, M2, M3 und M4 einzeln prüfen. M0 und M5 separat betreten und verlassen. |
| Gleichzeitige Belastung | Livebild, Telemetrie und CSV-Export parallel betreiben. Bei zugelassenen Zuschauern deren Bildlast ergänzen. |
| Ausfälle | Je Fahrmodus Stopp, Fokusverlust, Bildstillstand, Netz- und Busausfall prüfen. Im Modell alte Nachrichten und Sensorfehler ergänzen. |
| Wiederkehr | Verbindung, Messwerte, Ziel und Versorgung einzeln wiederherstellen. Keine unaufgeforderte Bewegung. |

**Vollständiger Bedienfall [KI-Ergänzung].** Auf dem iPhone in M1 anfahren und loslassen. Im Stand die Steuerung an das iPad übergeben. In M4 einen markierten Gegenstand wählen und folgen. Beim Verdecken stoppt der Rover. Am Mac anschließend Stoppgrund und Messdaten aufrufen. Ein zweiter Livebildstrom ist dafür entbehrlich.

| Prüfung [KI-Ergänzung] | Abnahmekriterium [KI-Ergänzung] |
|:---------------------------------|:----------------------------------|
| T-20 · Ablauf und Wechsel zunächst lokal, danach auf der Prüfstrecke durchführen. Stopp je zehnmal in Handfahrt, Assistenz, Kurve und Folgefahrt auslösen. | A-20 · Alle sechs Geräte-Netz-Kombinationen und zwölf Wechsel dokumentiert. Alle 40 Stopps halten die einschlägigen Fristen ein. Keine offene Pflichtprüfung und keine ungewollte Bewegung. |

**Grenze der Abnahme.** Das Ergebnis gilt für den geprüften Betriebsbereich. Ein unbeobachteter Einsatz, öffentlicher Verkehr und eine Steuerung aus dem Internet liegen außerhalb dieses Auftrags.

\newpage

# Nachweise und Projektregeln

**Zuordnung [KI-Ergänzung].** E bezeichnet den Entwicklungsauftrag, F die geforderte Funktion, T die Prüfung und A das Abnahmekriterium. Die Nummer verbindet die vier Angaben. E-01 bis E-12 führen die Themen aus V0.1 weiter. Die damaligen Paketnummern sind durch den Modulplan ersetzt. Die Fehlercodes F1 bis F4 gehören zur Bestandsfirmware.

**Für jedes Paket gilt dasselbe Prüfverfahren [KI-Ergänzung]**

| Ebene | Was im Protokoll stehen muss |
|:---------------------|:----------------------------------------------|
| Planung | AP, E, F, Voraussetzung, Schnittstellen, Verantwortlichkeit, Lernziel, Risiko und Versuchsgrenze. |
| Lokaler Nachweis | T, Modell oder Dokumentenvergleich, erwarteter Wert, Grenzfall, Fehlerfall, tatsächlicher Wert und reproduzierbarer Aufruf. |
| Gerät und Fahrzeug | Aufbau, Softwarestände, Messmittel, Zeitbasis, Rohdaten, Abweichungen, Restbewegung und Abbruchgrund. Entfallene Prüfungen begründen. |
| Entscheidung | A, Ergebnis je Versuch, offene Punkte und Datum. „Offen“, „bestanden“ und „nicht bestanden“ getrennt führen. Jede spätere Freigabe mit Umfang festhalten. |

Für jeden neuen Fahrmodus F-05 bis F-09 einschließlich der Ausfallfälle erneut prüfen. Zeitgrenzen mit Werten unmittelbar darunter, darauf und darüber testen. Die Zeitstempel über eine gemeinsame Referenz vergleichen. Ein bestandener Rechnertest lässt die Fahrzeugprüfung offen.

**Vier Konventionen für alle Pakete** (Unger 2026d, Ausgabe 3)

1. **Software und Standards.** Anforderung, Entwurf, Prüfung und Ergebnis in beide Richtungen zuordnen. Übungsgrenzen aus anderen Projekten bleiben dort.
2. **Benennung.** Größen mit Einheit, Messort, Richtung und Bezugssystem benennen. Sollwert, Schätzung und Messwert auseinanderhalten.
3. **Kommentare.** Schnittstellenvertrag, Gültigkeit, Abbruch, Rücksetzen und Herkunft der Grenzwerte an der Deklaration dokumentieren.
4. **Lokale Tests und Git.** Feste Sollwerte, Gegenprobe und Regression je betroffener Funktion festhalten. Änderungen am geprüften Stand ausweisen.

**Für die nächste Abstimmung.** Offen sind die reale Modulrevision, die mechanischen Grenzen, das Übertragungsverfahren, der Rechenort und die gemessenen Grenzwerte. Eine native App, Kartierung und SLAM, GPS, ROS 2, automatische Rückkehr zur Ladestation, Sprachsteuerung, Internetfernsteuerung und ein Linux-Bordcomputer bleiben spätere Optionen.

\newpage

# Quellen

\renewcommand{\UrlFont}{\normalfont\fontsize{8.5}{10.5}\selectfont}

Codex (2026a). *Kritische Prüfung des Anforderungsauftrags V0.1.* GPT-6, OpenAI, 30.12.2026. Zwölf Fragen, Empfehlungen und Arbeitspakete AP0 bis AP10 aus der gemeinsamen Entwurfsprüfung. Vorfassung [Anforderungsauftrag V0.1](Anforderungsauftrag-V0.1.md).

Codex (2026b). *Lokale Prüfung der Mars-Rover-Firmware.* GPT-6, OpenAI, 30.12.2026. [Prüfprotokoll](README.md), Abschnitte „MR-02“ und „Was am Fahrzeug offen bleibt“. Die dortigen Ergebnisse beziehen sich auf die bisherige Fahrsteuerung.

Espressif (o.\ J.). *ESP32 Camera Driver.* README, „Important to Remember“. [Kameratreiber](https://github.com/espressif/esp32-camera), abgerufen am 30.12.2026.

SunFounder (o.\ J. a). *GalaxyRVR Shield.* GalaxyRVR Kit for Arduino, „Motor Port“, „SONAR“ und „Mode Switch“. [Shield-Handbuch](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_galaxy_shield.html), abgerufen am 30.12.2026.

SunFounder (o.\ J. b). *IR Obstacle Avoidance Module.* GalaxyRVR Kit for Arduino, Funktionsprinzip und „Features“. [IR-Modul](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_ir_obstacle_module.html), abgerufen am 30.12.2026.

Unger, J. (2026a). *Mars-Rover mit eigener Firmware.* Projektvorgaben vom 30.12.2026 zur Bedienung über iPhone, iPad und Mac und zur Übernahme der zwölf Empfehlungen in eine getrennte Planungsfassung. Der [SunFounder-Kurs](https://docs.sunfounder.com/projects/galaxy-rvr/de/latest/) dient als Ideengeber.

Unger, J. (2026b). *Mars-Rover · Fahrprogramm und Anschlüsse.* Git-Stand `b65b2b8` vom 30.12.2026, [Projektübersicht](../../README.md), `src/main.cpp`, `src/hal/Sensor.cpp`, `include/Pins.h` und `src/logic/Odometry.cpp`.

Unger, J. (2026c). *GalaxyRVR · Versuche und Messplan.* [Praxisheft](GalaxyRVR-Praxis.md), MR-01 bis MR-03, und [Messblatt MR-01](../../messungen/README.md), Stand 30.12.2026.

Unger, J. (2026d). *Vier Konventionen für Fahrzeugtechnik und Robotik.* Ausgabe 3 vom 28.12.2026, [Übersicht der Leitfäden](../konventionen/Fahrzeugtechnik-Robotik-Software-und-Standards.md), aus `schreiben_md_pdf`, Git-Stand `7edb8b3`.

WHATWG (o.\ J.). *HTML Living Standard.* Abschnitt „Timers“, Ausführungszeit von Timern. [HTML-Standard](https://html.spec.whatwg.org/multipage/timers-and-user-prompts.html#timers), abgerufen am 30.12.2026.
