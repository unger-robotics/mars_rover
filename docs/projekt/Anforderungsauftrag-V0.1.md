---
titel: "Mars-Rover · Anforderungsauftrag V0.1"
untertitel: "Eigene Firmware und ein Dashboard für iPhone, iPad und Mac"
tags: [Robotik, Fahrzeugtechnik, Firmware, Livebild]
---

# Auftrag und Ergebnis

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

**Projektziel.** Mit eigener Firmware und einem gemeinsamen Dashboard auf iPhone, iPad und Mac soll der Rover per Livebild steuerbar sein, Hindernissen ausweichen und einem ausgewählten Objekt folgen (Unger 2026a). Die Anleitung von SunFounder dient als Idee. Die Bedienung soll ohne Hersteller-App funktionieren.

> [!warning] Planungsstand
>
> V0.1 ist ein Entwurf. Architektur und Zahlenwerte sind Vorschläge. Alle Abnahmen stehen aus. Keine Freigabe zur Fahrt.

**Bedienbeispiel [KI-Ergänzung].** Am iPhone übernehme ich die Steuerung. Beim Loslassen hält der Rover an. Im Stand wechsle ich auf das iPad, markiere einen Gegenstand und starte die Folgefahrt. Verschwindet das Ziel, stoppt der Rover. Am Mac sehe ich den Stoppgrund.

**Erstes Ergebnis [KI-Ergänzung].** Alle drei Geräte zeigen Livebild und Status bei gesperrtem Antrieb. Ein eingefrorenes Bild ist erkennbar. Versuche erfolgen unter Aufsicht auf ebener, abgesperrter Fläche im lokalen Netz.

\newpage

# System und Verantwortlichkeiten

**Bestand.** Im Projekt arbeiten Fahrlogik, MPU6050, Frontultraschall, Motorsteuerung und Wegschätzung zusammen. Die aktuelle Steuerung kann nach einem Reset selbsttätig anfahren. Eine überwachte Wende ersetzt noch keine freie Routenwahl. Die bisherige Kamerasoftware liegt separat im Archiv. Der XIAO ESP32S3 ist eine alternative Fahrplattform. Er ist von der ESP32-CAM des Bausatzes zu unterscheiden (Unger 2026b, Codex 2026).

**Vorgeschlagener Aufbau [KI-Ergänzung]**

| Baustein | Verantwortung | Nachweis vor der Fahrt |
|:----------------|:---------------------------|:-----------------------|
| Fahrcontroller, zunächst Uno | Sensoren lesen, Befehle prüfen, Betriebsart festlegen, Antrieb begrenzen und stoppen | Kabel zur Kamera im Test trennen. Der Fahrcontroller stoppt eigenständig. |
| ESP32-CAM mit eigener Firmware | Bilder erfassen, Bildnummern vergeben, lokales WLAN und Dashboard bereitstellen, Befehle und Status vermitteln | Kamera blockieren und neu starten. Alte Aufträge dürfen nicht erneut wirken. |
| Browser auf den drei Geräten | Bild anzeigen, Eingaben auswerten, Ziel auswählen, bestätigten Zustand ausgeben | Bedienung auf jedem Gerät mit echter Kamera testen. |
| Zielverfolgung | Zielkennung, seitliche Abweichung, Alter und Gültigkeit liefern | Rechenort nach Laufzeitmessung wählen. Ein zusätzlicher Mac darf für den mobilen Betrieb nicht erforderlich sein. |

**Datenwege [KI-Ergänzung].** Kamera und Browser übertragen das Livebild getrennt von Befehlen und Telemetrie. Zwischen Kamera und Fahrcontroller werden kurze, eindeutig abgegrenzte Nachrichten über die serielle Verbindung vorgeschlagen. Das Bild läuft direkt zum Browser. USB, Bootmeldungen und die D0/D1-Leitungen am Uno dürfen keine Fahraufträge erzeugen.

**Umbaubedarf [KI-Ergänzung].** Die heutigen Wartezeiten und Schleifen während einer Wende werden in kurze, unterbrechbare Schritte zerlegt. Der lokale Stopp muss auch während der Drehung, der Bildübertragung und eines ausbleibenden Echos wirksam bleiben.

\newpage

# Dashboard und Livebild

**Bedienentwurf [KI-Ergänzung].** Oben stehen Betriebsart, Steuerrecht und Verbindungszustand. Die Mitte zeigt das Livebild mit Zielrahmen, Bildalter und Distanz. Die Fahrbedienung und ein großer, beschrifteter Stopp bleiben sichtbar. Ein roter Hintergrund allein reicht als Fehlermeldung nicht aus.

| Gerät | Bedienung und Prüfsituation [KI-Ergänzung] |
|:---------------|:------------------------------------------------|
| iPhone | Hoch- und Querformat, Daumensteuerung, Bildschirm sperren und zurückkehren. |
| iPad | Touch und geteilter Bildschirm. Eine zweite Berührung darf die Richtung nicht unbeabsichtigt wechseln. |
| Mac | Maus oder Trackpad, Pfeiltasten zum Fahren und Leertaste für Stopp. Tastenfreigabe und Fensterwechsel prüfen. |

**Verbindliche Funktionen des Entwurfs [KI-Ergänzung]**

- **F-01 · Gemeinsame Oberfläche.** In Safari über eine lokale Adresse öffnen. Weitere gekoppelte Geräte bleiben Zuschauer. Nur ein gekoppeltes Gerät darf Fahrbefehle senden. Die Übergabe erfolgt im Stand mit Bestätigung. Jedes zugelassene Gerät kann stoppen.
- **F-02 · Aktuelles Bild.** Ein fortlaufender Bildzähler und die Aufnahmezeit unterscheiden neue Bilder von Wiederholungen. Bei Stillstand des Bildstroms erscheint „Bild veraltet“. Die Fahrt bleibt gesperrt, bis aktuelle Bilder vorliegen und der Fahrer erneut freigibt.
- **F-03 · Fahrzeugstatus.** Den vom Rover bestätigten Modus, Freigabe, PWM links und rechts, Frontabstand in cm, Zustand der Sensoren, Akkuspannung in V und letzten Stoppgrund anzeigen. Unbekannte Werte als ungültig markieren. Einen gesendeten Befehl bis zur Rückmeldung als ausstehend anzeigen.
- **F-04 · Handfahrt.** Vorwärts und Lenken sind dosierbar. Loslassen, Eingabeabbruch, Fokusverlust oder Wechsel der Ausrichtung führen zu Stopp. Rückwärtsfahrt bleibt in V0.1 bis zur Klärung der Rückraumsicht gesperrt. Die Kameraansicht darf den Stopp nie verdecken.

**Bedienprobe je Gerät [KI-Ergänzung].** Jeweils alle drei Modi mit laufendem Bild auswählen. Geräteversion, Betriebssystem und Safari-Version festhalten. Auf jedem Gerät zehnmal zwischen Vorwärtsfahrt und Loslassen wechseln. Bei intakter Verbindung sollen vom Loslassen bis PWM null höchstens 250 ms vergehen. Getrennt davon die Zeit des mechanischen Auslaufs messen.

\newpage

# Fahrfreigabe und Stopp

**F-05 · Zustände [KI-Ergänzung].** Nach Einschalten, Reset, Verbindungswechsel und Fehlerbehebung gilt „Gesperrt“. Erst eine bewusste Freigabe bei gültigen Sensordaten, aktuellem Bild und gültigem Steuerrecht führt zu „Bereit“. Der Fahrer startet genau einen Modus. Ein Moduswechsel führt über Stillstand und erfordert einen neuen Start. „Bereit“ allein erzeugt keine Motorleistung.

**F-06 · Vorrang [KI-Ergänzung].** Ein unabhängiger Abschaltweg am Aufbau hat Vorrang. Danach folgen lokale Fehler und Stopp, dann der Abstandsschutz und zuletzt der Fahrwunsch. Ein Stopp beendet jede Wende und Folgefahrt, verwirft wartende Bewegungsbefehle und fordert auf beiden Seiten PWM null. Die Schaltfläche im Browser ersetzt keinen physischen Abschaltweg.

**F-07 · Verbindungsverlust [KI-Ergänzung].** Die aktuelle Steuerung erneuert die Freigabe spätestens alle 100 ms mit der zuletzt dargestellten Bildnummer. Der Fahrcontroller prüft Sitzungskennung, fortlaufende Nummer und lokale Gültigkeitsfrist. Verspätete oder doppelte Nachrichten verlängern keine Frist. Die Kamera prüft das Alter anhand der eigenen Aufnahmezeit. Die Kamera darf bei ausgefallenem Browser keine Freigabe selbst erzeugen. Stopp bleibt auch ohne gültiges Kamerabild möglich.

**F-08 · Störungen [KI-Ergänzung].** Das Dashboard unterscheidet IMU-Ausfall (F1), fehlendes Echo (F2), ungültigen Abstand (F3) und gemeldete Ausgabefehler (F4). Dazu kommen veraltetes Bild, unterbrochene Verbindung, unklarer Weg und Zielverlust. Bei einer Störung wird die Freigabe entzogen. Wiederempfang, Zielwiederkehr und Reset liefern für sich keinen Fahrbefehl.

| Ereignis | Vorläufiges Prüfkriterium [KI-Ergänzung] |
|:------------------------|:---------------------------------------|
| Stopp im Fahrcontroller empfangen oder lokaler Fehler erkannt | Beide PWM-Befehle spätestens 50 ms nach dem Ereignis null. |
| Letzte gültige Freigabe empfangen | Ohne Erneuerung spätestens 300 ms danach PWM null, auch in Automatik. |
| Letztes bestätigtes Bild | Ab 500 ms Bildalter keine Freigabe erneuern. Spätestens 800 ms nach Aufnahme PWM null. |

**Messgrenze.** Die Zeit bis PWM null und die Strecke bis zum mechanischen Stillstand getrennt messen. Der Rover kann ausrollen (Codex 2026).

\newpage

# Hindernissen ausweichen und einem Objekt folgen

**F-09 · Abstandsschutz in jedem Modus [KI-Ergänzung].** Die Freigabe zum Vorwärtsfahren hängt von gültigen Frontdaten und der gemessenen Anhaltestrecke ab. Eine ungültige Messung gilt niemals als freie Bahn. Die bisherige Schwelle von 15 cm ist ein Softwarewert aus der Fahrfirmware (Unger 2026b). Für die neue Fahrt ist sie erst am Aufbau zu prüfen.

**Auslegung [KI-Ergänzung].** Je Untergrund, Beladung und zugelassener Geschwindigkeit mindestens fünf Stopps messen. Der Mindestabstand ab Sensorfront muss den Überstand des Fahrzeugs, die Strecke während der ungünstigsten Reaktionszeit, den größten gemessenen Auslauf und eine ausgewiesene Reserve umfassen. Solange die Werte fehlen, bleibt die zulässige Fahrgeschwindigkeit offen.

**F-10 · Ausweichen [KI-Ergänzung].** Erkennt der Rover ein Hindernis, hält er vor der festgelegten Grenze an. Links, rechts und der gesamte Schwenkbereich werden auf freie Fahrt geprüft. Nur bei belegtem Freiraum darf er zur freien Seite drehen, die Front erneut messen und am Hindernis vorbeifahren. Bleiben beide Seiten unklar, stoppt er mit „Weg blockiert“. Nach einem erfolglosen Versuch hält der Rover an. Ein Bereich ohne IR-Meldung ist kein ausreichender Freiraumnachweis. Zusätzliche seitliche Messungen sind zu prüfen.

**F-11 · Ziel wählen [KI-Ergänzung].** Im Stand wählt der Fahrer im Livebild genau ein Ziel. Als erste prüfbare Variante dient ein Gegenstand mit eindeutiger optischer Markierung. Das Dashboard zeigt Rahmen und Kennung, der Fahrer bestätigt. Eine frei gewählte unmarkierte Objektklasse wäre eine Erweiterung.

**F-12 · Abstand halten [KI-Ergänzung].** Der Rover lenkt zum gewählten Ziel und fährt nur bei plausibel zugeordneter Entfernung vorwärts. Beispiel für den Versuch sind 60 cm Sollabstand mit einem Band von 50 bis 70 cm. Darunter hält er an. Bei Verdeckung, zwei möglichen Zielen, einem näheren Hindernis oder widersprüchlichen Daten hält er an und wartet auf eine neue Auswahl. Kein automatischer Zielwechsel und kein blindes Zurücksetzen.

**Grenzfall [KI-Ergänzung].** Das markierte Ziel ist 80 cm entfernt. Ein Karton schiebt sich dazwischen und das Frontmodul meldet 30 cm. Die Steuerung muss diesen Widerspruch erkennen, anhalten und „Ziel verdeckt“ oder „Weg blockiert“ anzeigen. Den Karton darf sie nicht als neues Ziel übernehmen.

\newpage

# Abnahmeplan

**Alle Nachweise offen [KI-Ergänzung].** Jede Zeile verbindet Entwicklungsauftrag E, Funktion F, Test T und Abnahme A. Zahlen sind Entwurfswerte.

| E und F | T · Versuch | A · Erwartetes Ergebnis |
|:-----------|:-------------------------|:-----------------------------|
| E-01 F-01 | T-01 Steuerung übergeben. Fremdzugriff versuchen. | A-01 Nur ein Fahrer. Ohne Kopplung kein Bild und kein Zugriff. |
| E-02 F-02 | T-02 Je Gerät 2 min Livebild, dann Bild einfrieren. | A-02 Mindestens 5 neue Bilder/s im Mittel. 95 % der Bilder maximal 300 ms alt. Stopp nach F-07. |
| E-03 F-03 | T-03 Abstand ungültig machen, Bestätigung verzögern. | A-03 Kein Altwert als aktuell, kein unbestätigter Modus als aktiv. |
| E-04 F-04 | T-04 Je Gerät 10-mal loslassen, abbrechen und Fokus wechseln. | A-04 Stopp binnen 250 ms bei intakter Verbindung. Kein Wiederanlauf. |
| E-05 F-05 | T-05 Neustart und alle sechs Moduswechsel prüfen. | A-05 Immer erst 0/0. Fahrt erst nach explizitem neuen Start. |
| E-06 F-06 | T-06 Stopp je zehnmal bei Fahrt, Wende und Folgen senden. | A-06 Alle 30 Versuche erfüllen 50 ms ab Empfang. Auslauf separat erfasst. |
| E-07 F-07 | T-07 WLAN und Bus trennen. Alte Befehle wiederholen. | A-07 Spätestens 300 ms nach letzter Freigabe 0/0. Alte Pakete bleiben wirkungslos. |
| E-08 F-08 | T-08 IMU, Echo, PWM einzeln stören und wiederherstellen. | A-08 Richtiger Stoppgrund für F1 bis F4. Keine selbstständige Weiterfahrt. |
| E-09 F-09 | T-09 Stopps je Fahrstufe und Oberfläche. | A-09 In allen Läufen bleibt die beschlossene Reserve frei. |
| E-10 F-10 | T-10 Links frei, rechts frei, beide Seiten blockiert. Je fünf Läufe. | A-10 Zehnmal berührungsfrei vorbei. Fünf Stopps bei Blockade. |
| E-11 F-11 | T-11 Zwei markierte Objekte kreuzen sich in zehn Versuchen. | A-11 Kein Wechsel der Kennung. Im Zweifel Stopp. |
| E-12 F-12 | T-12 Ziel bewegt sich, hält und wird verdeckt. | A-12 Nach Einregelung 10 s im Band. Bei Verlust oder Konflikt Stopp nach F-06. |

\newpage

# Arbeitspakete und Entscheidungen

**Reihenfolge [KI-Ergänzung].** Jedes Paket erhält ein eigenes Protokoll. Ein offener Nachweis für eine Betriebsart bleibt sichtbar. Eine erfolgreiche Simulation ersetzt weder eine Geräteprüfung noch eine Fahrzeugabnahme.

| Paket | Liefergegenstand | Abnahme |
|:------------|:-----------------------------------|:--------------|
| AP0 · Aufbau | Controller und Kamera identifizieren, Busbelegung und Abschaltung dokumentieren, Prüfstrecke festlegen | Aufbauplan und Messverfahren geprüft |
| AP1 · Beobachten | Eigenes Dashboard, Livebild und Status. Antrieb gesperrt. | A-01 bis A-03 |
| AP2 · Fahren | Handfahrt, Freigabe, Stopp, Verbindungsüberwachung und Abstandsschutz | A-04 bis A-09 |
| AP3 · Ausweichen | Freiraum bewerten, Hindernis umfahren, bei Blockade anhalten | A-10 und Stopp erneut prüfen |
| AP4 · Folgen | Ziel im Bild wählen, Abstand halten, bei Verlust stoppen | A-11 und A-12, Stopp erneut prüfen |

**Vor der Umsetzung entscheiden [KI-Ergänzung]**

1. Zunächst Uno mit zusätzlicher MPU6050 und der ESP32-CAM prüfen. Den XIAO nur auf einem dokumentierten eigenen Aufbau einsetzen. Kameramodul, belegte Pins und Platz für eigene Firmware am vorhandenen Rover feststellen.
2. Eigenes Rover-WLAN oder vorhandenes lokales WLAN auswählen. Zugriff am Gerät bestätigen, Steuerdaten und Bild vor fremdem Zugriff schützen. Keine Aufzeichnung als Voreinstellung.
3. Markiertes Testobjekt, Abstandsband, seitliche Sensorik und Freiraum für die Drehung festlegen. Das Abstandsband muss oberhalb der ermittelten Stoppgrenze liegen.

**Prüfprotokoll je Lauf [KI-Ergänzung].** Testnummer, Firmwarestand, Gerät und Browser, Aufbau, Eingabe, Soll, Ist, Rohdaten und Entscheidung festhalten. Für das Bildalter eine mitgefilmte Uhr mit der Anzeige vergleichen. Befehlszeiten und Motorleitungen mit derselben Zeitbasis erfassen. Bei Stopp zusätzlich den Auslauf ab PWM null in cm protokollieren.

**Projektregeln.** Für Entwurf, Namen, Schnittstellenkommentare und lokale Tests gelten die vier Leitfäden in `docs/konventionen`. Jede Änderung muss bis zum dokumentierten Testergebnis verfolgbar sein (Unger 2026b).

\newpage

# Quellen

**Projektunterlagen**

Unger, J. (2026a). *Anforderungsauftrag für die eigene Mars-Rover-Firmware.* Projektvorgabe vom 30.12.2026. Bedienung über iPhone, iPad und Mac mit Livebild, Ausweichen und Folgen.

Unger, J. (2026b). *Mars-Rover · Lokaler Arbeitsstand.* Fahrprogramm in `src/main.cpp`, Sensor- und Motortreiber in `src/hal`, Pinbelegung in `include/Pins.h`, Projektleitfäden in `docs/konventionen` und Kameraarchiv im äußeren Projektordner. Eingesehen am 30.12.2026.

Codex (2026). *Lokale Prüfung der Fahrfirmware.* GPT-6 (OpenAI), 30.12.2026. Build- und Rechnertests im Projekt, dokumentiert in `docs/projekt/README.md`. Keine Messung am Rover und keine Abnahme der hier geplanten Funktionen.

**Ideengeber**

SunFounder (o.\ J.). *GalaxyRVR, deutschsprachiger Kurs.* [Übersicht](https://docs.sunfounder.com/projects/galaxy-rvr/de/latest/) und [Bedienbeispiele](https://docs.sunfounder.com/projects/galaxy-rvr/de/latest/quick_start/quick_start_robopilot.html), abgerufen am 30.12.2026. Die Beispiele illustrieren mögliche Betriebsarten. Firmware, Dashboard und Abnahmekriterien sind eigenständige Projektaufgaben.

**Stand der Entscheidungen [KI-Ergänzung]**

| Punkt | Stand in V0.1 |
|:------------------------|:----------------------------------|
| Eigene Firmware und Dashboard | Vom Auftrag vorgegeben |
| iPhone, iPad und Mac | Alle drei Geräte sind vorgesehen |
| Betriebsarten | Handfahrt, Ausweichen, Objektfolge |
| Plattform, Protokoll, Markierung und Grenzwerte | Vorschläge für die Abstimmung |
| Abnahme | Sämtliche Nachweise offen |
