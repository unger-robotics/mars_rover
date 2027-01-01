---
titel: "Arbeitsplan · KI-Planung und Erfolgskontrolle am Mars-Rover"
untertitel: "SunFounder GalaxyRVR · Ergänzung zum Anforderungsauftrag V0.2"
tags: [Mars-Rover, GalaxyRVR, Fahrassistenz, Messlabor, Erfolgskontrolle]
---

# Mars-Rover · KI-Planung und Erfolgskontrolle

**Planentwurf V0.5 · 31.12.2026 · Git-Basis der Dokumentation `811b3ea` · geprüftes Fahrprogramm `b65b2b8`**

[KI-Planung für Roboterarm, Mars-Rover und AMR · Kurzfassung V0.2](Gesamtuebersicht-KI-Robotik-V0.2.md)

**Ziel.** Die KI soll Messdaten vergleichen. Der erste Nachweis betrifft die korrekte Auswertung einer Messzeile. Für eine Fahrt bleiben Bedienung, Antrieb und Stopp vom KI-Vorschlag getrennt.

**Erster Schritt nach Beauftragung.** Für die Messreihe MR-01 die erwarteten Ergebnisse für drei Beispielzeilen auf Papier festlegen. Dazu gehören eine gültige Abstandsmessung, ein fehlendes Echo und eine ausstehende Beobachtung. Das schafft eine erste prüfbare Aufgabe ohne Motorsteuerung.

Alle Pakete des [Anforderungsauftrags V0.2](Anforderungsauftrag-V0.2.md) bleiben offen. Dieser Entwurf gibt weder die Umsetzung noch Beschaffungen, Uploads oder Versuche frei. Der Lernweg Curiosity ist ein eigener Bildungsauftrag.

## 1. Ausgangslage am 31.12.2026

Das [Prüfprotokoll vom 30.12.2026](README.md) nennt nach der Bereinigung des Git-Verlaufs den Fahrprogrammstand `b65b2b8`. Die 95 Rechnertests verteilen sich auf das Uno-Modell (29), das XIAO-Modell (31) und fünf historische Programme (35). Am Fahrzeug ist der tatsächlich eingesetzte Stand je Versuch gesondert zu belegen.

| Bereich | Aktueller Beleg | Was noch fehlt |
|---|---|---|
| Firmware | Alle 95 Rechnertests bestanden. Vier Fahrprofile und elf Beispiele ließen sich kompilieren und linken. Die [Fahrlogik](../../src/main.cpp) unterscheidet F1 bis F4 und überwacht die 180°-Wende. Nach einem dieser Fehler bleibt der Antrieb bis zum Reset gesperrt. | Übertragung und Abnahme am Fahrzeug. Nach einem Reset kann die aktuelle Firmware bei gültigen Sensordaten selbst anfahren. Der gesperrte Neustart aus AP1 ist offen. |
| Aufbau | Referenzentwurf mit Uno, zusätzlicher MPU6050 und ESP32-CAM. Der XIAO ESP32S3 ist eine eigene Variante. | AP0 muss die tatsächliche Bestückung, Motorseiten, Schalter und gemeinsam genutzten seriellen Leitungen klären. Der Widerspruch zur Seitenzuordnung ist offen. |
| Messung | Die [Wegschätzung](../../src/logic/Odometry.h) nutzt Zeit, Spannung und integrierten Gierwinkel. Die [Gierratenkorrektur](../../src/logic/DriveAssistant.cpp) verwendet den P-Anteil. | Externe Referenz für Weg, Kurs, Anhalteweg und Stillstand. Ein PWM-Wert ist keine Geschwindigkeitsmessung. Die frontalen IR-Module belegen keine Kantensicherung. |
| Bedienung und KI | Dashboard, Handfahrt, Assistenz, Umfahren und Objektfolge sind in V0.2 geplant. | Geräte- und Netztests sowie alle Fahrabnahmen. Die optionale KI-Untersuchung O3 bleibt auf Auswertung ohne Motorfreigabe begrenzt. |


## 2. Architektur · vom Messauftrag zum geprüften Befund

**Grundprinzip.** Der Mensch bestimmt Ziel und Prüfkriterien. Der Planer schlägt den nächsten Schritt vor. Über Bewegungen entscheidet die lokale Steuerung. Eine getrennte Prüfung vergleicht das Ergebnis mit dem Ziel. Ein Stopp muss auch ohne Antwort des Planers möglich sein.

### Beispiel am Mars-Rover

„Erkennt der Rover Karton und Stoff bei 150 mm gleich zuverlässig?“ Für MR-01 soll die KI auf einer Kopie des Messblatts vergleichbare Zeilen auswählen. Eine zweite Auswertung rechnet mit den unveränderten Originaldaten und den vorab festgelegten Regeln nach. Der Rover kann während der Auswertung ausgeschaltet bleiben.

**Die KI erhält kein Fahrrecht.** Das Beispiel verwendet künstliche Daten für eine einzelne Zeile. Es sagt noch nichts über die beiden Materialien aus. Die optionale Bilderkennung O3 aus AP9 ist eine andere Untersuchung.

[![Beispiel MR-01 am Schreibtisch. Eine Zeile ohne Echo zählt als Ausfall. Die unabhängige Prüfung bestätigt leere Felder für Pulsdauer und Abstand. Die beiden Materialien sind damit noch nicht verglichen.](../images/ki-architektur-galaxyrvr.svg)](../images/ki-architektur-galaxyrvr.svg)

### Die fünf Schnittstellen

Die fünf Namen orientieren sich an [Tencents Beschreibung von Hypa](https://hy.tencent.com/research/hypa?langVersion=zh). Dort kann `act` Bewegungsziele an die Steuerung übergeben. Hier bleibt `act` für die KI auf die Auswahl einer Auswertung beschränkt. Die rechte Spalte beschreibt getrennt davon den geplanten Fahrzeugbetrieb im [Anforderungsauftrag V0.2](Anforderungsauftrag-V0.2.md).

| Schnittstelle | Messauftrag MR-01 am Schreibtisch | Geplanter Fahrzeugbetrieb |
|---|---|---|
| `spec` · Was ist festgelegt? | Aufbau, Sensoren, Einheiten, Materialien, Referenzabstände und fünf Wiederholungen je Gruppe. | Nur die für diese Variante geprüften Messbereiche, Modi und Fahrprofile ausweisen. |
| `status` · Wie weit ist der Auftrag? | Laufkennung, Stand des Messblatts und offene Zeilen. Das Feld `status` einer einzelnen CSV-Zeile beschreibt dagegen genau eine Beobachtung. | Der Uno bestätigt Modus, Freigabe, letzte Befehlsnummer, Messalter und Stoppgrund. Die zugehörige Sitzung und das Steuerrecht getrennt prüfen. |
| `observe` · Was zeigen die Messdaten? | Pulsdauer, Abstand, Echostatus oder IR-Pegel mit Beobachtungskennung lesen. | Quelle, Zeit und Gültigkeit für Sensoren, Kamerabild und Zielmeldung mitführen. Schätzwerte kennzeichnen. |
| `act` · Was wird angefordert? | Einen Vergleich vorschlagen, etwa Karton gegen Stoff bei 150 mm für denselben Sensor. | Nur der berechtigte Fahrer gibt Fahrwünsche vor. Der Uno prüft sie lokal. Die KI darf weder den Antrieb ansteuern noch eine Freigabe erneuern. |
| `finish` · Was ist abgeschlossen? | Umfang und Ergebnis der Auswertung melden, etwa „Einzelzeile geprüft, Materialvergleich offen“. | Ende und Grund mit Sitzungs- und Befehlskennung festhalten. Die Meldung belegt weder Stillstand noch Zielerreichung und löst keinen Folgeauftrag aus. |

### Nutzen für den GalaxyRVR

**Ein Messausfall lässt sich von einem Auswertungsfehler unterscheiden.** Meldet das [Ultraschallprogramm](../../examples/sensoren/Ultraschall-Kalibrierung.cpp) „Kein Echo“, muss die Auswertung den Ausfall zählen. Ein daraus abgeleiteter Abstand von 0 mm oder die Aussage „Weg frei“ wäre falsch. Bei leerem Zeilenstatus steht die Beobachtung noch aus.

Die Referenzdistanz von 150 mm ist genauso groß wie die [Wendeschwelle von 15 cm](../../include/Config.h). Im Messversuch bezeichnet sie den tatsächlichen Abstand zur Platte. Im Fahrprogramm löst ein **gültiger Messwert unter** dieser Schwelle die Wende aus. Ein fehlendes Echo führt dort zur Fehlersperre F2. Für den geplanten Abstandsschutz A-09 muss die Stoppgrenze je Fahrprofil erst ermittelt werden. An und unter dieser Grenze soll der Uno die Vorwärtsfahrt sperren.

## 3. Erster Prüfauftrag · MR-01

1. **Soll vorab festlegen.** Auf einer Kopie der [CSV-Vorlage](../../messungen/MR-01-Vorlage.csv) getrennt gekennzeichnete Beispieldaten vorsehen. Der Plan umfasst zwei Materialien, 100, 150, 200 und 300 mm ab Sensorfront, fünf Wiederholungen und drei Sensoren. Das ergibt 120 geplante Einzelbeobachtungen. Die Vorlage enthält noch keine Messwerte. Für den Vergleich bei 150 mm sind je Sensor fünf Zeilen für Karton und fünf für Stoff vorgesehen.
2. **Unabhängig nachrechnen.** Eine zweite Auswertung erhält die unveränderten Rohzeilen und die [Messregeln](../../messungen/README.md). Je Aufbau, Lauf, Material und Abstand für Ultraschall den Median gültiger Abstände minus Referenz in mm bilden. Für jeden Infrarotsensor (IR) die Zahl der `LOW`-Meldungen unter den fünf geplanten Versuchen angeben. Für die IR-Trefferquote die Zahl der `LOW`-Meldungen durch die Zahl der gültigen Beobachtungen teilen. Den Nenner, Ausfälle und offene Versuche mitführen. Ohne gültigen Wert bleibt die Kennzahl unbestimmt. Die Sketche liefern keine zeitgleichen Messungen.
3. **Gegenfälle beurteilen.** Bei `no_echo` einen Ausfall zählen und `echo_us` sowie `distance_mm` leer lassen. `invalid` getrennt als ungültig erfassen. Bei gültigem Echo den angezeigten Abstand für die CSV von cm in mm umrechnen. Leerer Status bedeutet noch kein Versuch. Eine doppelte Wiederholung ersetzt keine fehlende. Nur wenn Zuordnung, Anzahlen, Kennzahlen und Lücken mit der Referenz übereinstimmen, ist die Auswertung bestanden. Ein korrekt beurteiltes lückenhaftes Blatt bleibt als Messreihe unvollständig.
4. **Reale Standprobe getrennt behandeln.** Erst nach Klärung der betroffenen Anschlüsse in AP0 und eigener Freigabe die [Einzelsensorversuche](GalaxyRVR-Praxis.md) mit gesperrtem Antrieb einplanen. Der Neustart des vorhandenen Fahrprogramms eignet sich dafür nicht. MR-01 braucht weder Dashboard noch Fahrsitzung oder AP6.

**[Gemeinsames Prüfprotokoll](Gesamtuebersicht-KI-Robotik-V0.2.md#pruefprotokoll) für MR-01.** Die Prüfebene als Offline-Auswertung oder reale Standprobe kennzeichnen. Als Datenquelle die Originaldatei mit `run_id`, `sensor`, `target`, `reference_mm` und `trial` angeben. Zur Softwareversion gehören der tatsächlich verwendete Sketch mit `git_commit` und der Stand der Auswertung. Bei künstlichen Daten die Erzeugung dokumentieren und keinen Gerätelauf unterstellen.

Die CSV enthält mit `date` nur das Datum. Gesondert belegte Zeitstempel im Fallblatt festhalten, fehlende als „unbekannt“ markieren. Für reale Abstände Messunsicherheit und Ermittlung in mm angeben. Bei der reinen Prüfung der Regel `no_echo` entfällt die Messunsicherheit für den fehlenden Abstand. Die Messfelder bleiben leer.

## 4. Arbeitspakete und Abhängigkeiten

Im [Firmware-Auftrag](Anforderungsauftrag-V0.2.md) verbindet dieselbe Nummer Entwicklungsauftrag (E), Funktion (F), Prüfung (T) und Abnahmekriterium (A). Die Fehlercodes F1 bis F4 der bisherigen Firmware sind davon unabhängig. Die [Versuche MR-01 bis MR-10](../../README.md) können T-01 bis T-20 ergänzen. Modell, Prüfstand und Prüfstrecke sind getrennt zu bewerten.

| Paket und Voraussetzung | Vorgesehene Arbeit | Nachweis für den Übergang |
|---|---|---|
| AP0 · Bestand | Stromlos Sensorlagen, Shield, Motorseiten, Schalter und D0/D1 für ESP32-CAM und USB abgleichen. Messlücken für MR-01 festhalten. | A-13. Quelle und Status je Anschluss dokumentiert, kritische Unklarheiten vor dem betroffenen Versuch geklärt. Ausgangsprobe erst in AP1. |
| AP1 · nach AP0 | MR-02 zuerst im Modell, dann am gesicherten Prüfstand. Freigabe vom Modus trennen. M0 ist Bereitschaft ohne Bewegung, M5 Diagnose mit gesperrtem Antrieb. F1 Ausfall der Trägheitssensorik (IMU), F2 fehlendes Echo, F3 ungültiger Abstand und F4 gemeldeter Ausgabefehler einzeln prüfen. | A-05, A-06, A-08. Kein Anfahrimpuls bei Reset oder Spannungswiederkehr. Neuer Start nach Fehlerbehebung erforderlich. Seite, Drehsinn, Stopp in jedem Manöverschritt und unabhängige Abschaltung belegen. |
| AP2 · nach AP1 | Kopplung und Widerruf in Direkt- und Labornetz ohne Internet prüfen. Browsermeldungen und Fahrzustand zunächst simulieren. WLAN, Bus und Kameraneustart einzeln prüfen. | A-01, A-07, A-14. Höchstens ein Gerät darf führen. Zugelassene Zuschauer dürfen stoppen. Ohne Kopplung kein Zugriff. Netzwechsel verwirft die Sitzung. Alte, vertauschte oder doppelte Pakete verlängern keine Frist. Fahranteil von T-01 in AP4 nachweisen. |
| AP3 · nach AP2 | MR-08 bei gesperrtem Antrieb. In Safari auf iPhone, iPad und Mac je Netz 120 s messen. Alle fünf Ansichten prüfen. Aufnahme und Anzeige getrennt einfrieren. | A-02, A-03. 640 × 480 und 15 neue Bilder/s anstreben. Je Lauf im Mittel mindestens zehn neue Bilder/s und mindestens 95 % höchstens 250 ms alt. Bildnummern mit einer mitgefilmten Uhr abgleichen, Wiederholungen ausschließen. Alte Werte und offene Befehle kennzeichnen. Bildstillstand sperrt trotz Telemetrie. Stopp bleibt erreichbar. |
| AP4 · nach AP3 | Handfahrt M1. Sperren und Eingabefehler zuerst stationär prüfen. Dann nach Abschnitt 5 das Profil vermessen. MR-03 bis MR-06 und den Fahranteil von T-01 getrennt protokollieren. | A-04, A-09. Je Gerät zehnmal Loslassen, Eingabeabbruch und Fokusverlust prüfen. Übergabe während der Fahrt ablehnen. Wechsel erst nach bestätigtem Stillstand, Entzug des alten Rechts und neuer Freigabe. Keine Rückwärtsfahrt oder ungesicherte Drehung. |
| AP5 · nach AP4 | Assistenz M2. Sinkende, schwankende und ungültige Abstände vorgeben. Jede Grenze einschließlich Gleichheit prüfen. Je Profil fünf Vergleichspaare M1 und M2 vorsehen. | A-15. Beim Annähern nie eine höhere Stufe erlauben, vor dem Halt erkennbar begrenzen. Reserve, Loslassen und Stopp bleiben wirksam. |
| AP6 · nach AP4 | Lokalen CSV-Export mit Beispielen und gesichertem Gerätelauf erneut einlesen. Übertragung unterbrechen. MR-07 nur mit zeitgleicher Strom- und Spannungsmessung vorsehen. | A-16. Anzahlen, Einheiten, Status und Abweichungen reproduzierbar. Fehlende Zeitbasis und Abbruch sichtbar. Kein Ausfall als Messwert. Stoppfristen auch beim Export. Ein Server ist entbehrlich. |
| AP7 · nach AP5 | Ausweichen M3 und MR-09. Je fünf Läufe links frei, rechts frei, beide Seiten blockiert und Schwenkbereich unbekannt. Stopp in der Kurve zusätzlich prüfen. | A-10. Zehn vollständige, berührungsfreie Durchfahrten in der Spur und zehn begründete Stopps mit Reserve. Eine überwachte Wende allein belegt keine freie Durchfahrt. |
| AP8 · nach AP5 | Objektfolge M4 und MR-10 mit Markierung O1. Browser und ESP32-CAM mit denselben Szenen und unter Last vergleichen. Erst danach Zielkennung im Stand bestätigen und Abstand prüfen. | A-17 vor A-11 und A-12. Mindestens eine Variante erfüllt AP3 und die Stoppfristen ohne zusätzlichen Mac. Kennung, Zielabstand und Verlust nach Abschnitt 5 prüfen. |
| AP9 · Erweiterung nach AP8 | O2 mit unmarkiertem Ziel gegen O1 prüfen. O3 optional mit getrennten Beispiel- und Prüfdaten ohne Antrieb bewerten. | A-18. Zehn eindeutige Verläufe korrekt, zehn Stopps bei Verdeckung, kein Wechsel. Für O2 am Fahrzeug zusätzlich A-12. A-19 vergleicht drei Verfahren gegen Referenzkennungen. O3 erhält kein Steuerrecht. |
| AP10 · nach AP6, AP7 und AP8 | Zuerst lokal, danach auf der Prüfstrecke. Sechs Geräte-Netz-Kombinationen und zwölf gerichtete Wechsel zwischen den vier Fahrmodi M1 bis M4 prüfen. M0 und M5 separat. Livebild, Telemetrie und Export parallel belasten. | A-20. Je zehn Stopps in Handfahrt, Assistenz, Kurve und Folgefahrt, alle 40 fristgerecht. Ausfälle und Rückkehr ohne Eigenstart belegen. Keine offene Pflichtprüfung. AP9 ist keine Voraussetzung. |

**Übergang AP2 → AP3 → AP4.** Der Fahrzustand für T-01 wird in AP2 simuliert. AP3 prüft die Anzeige bei gesperrtem Antrieb. Die echte Übergabe bleibt bis zur freigegebenen Handfahrt in AP4 als Teilprüfung offen. Modellurteile allein schließen A-01 und A-07 am Fahrzeug nicht ab. Vor jeder neuen Betriebsart F-05 bis F-09 einschließlich der Grenzfälle erneut prüfen. Die unabhängige Abschaltung hat Vorrang, danach folgen lokaler Fehler oder Stopp, Abstandsschutz und zuletzt Fahrwunsch.

## 5. Unabhängige Erfolgskontrolle am Fahrzeug

**Stopp und Zeitbezug.** Die Werte sind Prüfziele des Anforderungsauftrags V0.2 und am Rover noch nicht nachgewiesen. Ereignis, PWM-Befehl, Ende der Antriebsimpulse an beiden Ausgängen und mechanischen Stillstand getrennt messen. Beim Uno bestätigt die verwendete SoftPWM-Ausgabe die elektrische Wirkung nicht. Auch nach dem letzten Antriebsimpuls kann der Rover noch rollen. Für Bewegung und Restweg eine externe Ansicht mit Zeit- und Wegreferenz vorsehen.

| Messbeginn | Prüfziel für die elektrischen Ausgänge |
|---|---|
| Stopp am Uno empfangen oder lokaler Fehler erkannt | Beide Ausgänge spätestens nach 50 ms aus. Erkennungszeit zusätzlich erfassen. |
| Loslassen oder Stopp am Bediengerät bei intakter Verbindung | Spätestens nach 250 ms aus, einschließlich Übertragung. |
| Letzte gültige Erneuerung am Uno | Ab 250 ms ohne Erneuerung sperren, spätestens nach insgesamt 300 ms aus. |
| Aufnahme des letzten bestätigten Bildes | Ab 400 ms Bildalter keine Erneuerung zulassen, spätestens nach insgesamt 800 ms aus. In M4 auch die letzte gültige Zielmeldung dem Aufnahmebild zuordnen. Frische Videobilder ersetzen keine Zielmeldung. |

Es gilt die früheste zutreffende Grenze. Die vier Fristen nicht addieren. Jede Grenze knapp darunter, bei Gleichheit und knapp darüber prüfen. Zeitbasis und Unsicherheit vorab klären. Bei unbekanntem Alter keine Freigabe. Stopp bleibt auch ohne Bild wirksam.

**Fahrprofil in AP4.** Vor der ersten Bewegung Messbereich, Intervall und zulässiges Alter je Sensor festlegen. Ungültige, alte oder unbekannte Frontdaten erfordern Stopp. Nach den stationären Prüfungen einen gesondert freigegebenen, begrenzten Messversuch mit freier Auslaufzone vorsehen. Erst mit diesen Werten das Profil festlegen und anschließend in eigenen Läufen überprüfen.

- MR-04 liefert Geschwindigkeit aus vermessener Strecke und Zeit je Stufe, Boden, Last und Akkuspannung. Die bisherige Wendeschwelle von 15 cm ist keine nachgewiesene Stoppgrenze.
- Für MR-05 ab Sensorfront mindestens Überstand, Höchstgeschwindigkeit mal gesamte Reaktionszeit, größten Auslauf und Reserve für Streuung und Messunsicherheit addieren. Annäherung bewegter Ziele zusätzlich berücksichtigen. Knapp unter, auf und über der Grenze prüfen. An und unter der Grenze keine Vorwärtsfreigabe. Mindestens fünf Stopps je Stufe, Boden und Beladung müssen die Reserve bis zum Stillstand einhalten.
- MR-03 vergleicht Weg und Querversatz auf zwei Böden mit einer vermessenen Strecke. MR-06 vergleicht Fahrten mit und ohne Gierratenkorrektur unter gleichen Bedingungen. Die Gierrate allein belegt keine Spurtreue.

**Ziel in AP8.** Kennung mit vorab markierter Bildfolge und Abstand mit externer Referenz vergleichen. Zeitliche und räumliche Zuordnung vorab kalibrieren. Der Fahrer bestätigt die Markierung im Stand und nach jeder Änderung der Kameraneigung erneut. Das Profil mit Ziel 60 cm darf erst geprüft werden, wenn 50 cm oberhalb der ermittelten Stoppgrenze liegen. Nach Einregelung 10 s durchgehend 50 bis 70 cm einhalten. Zehn Kreuzungen ohne Zielwechsel. Bei doppelter Kennung, Verdeckung, ausbleibender Zielmeldung oder Karton bei 30 cm vor dem Ziel bei 80 cm anhalten und Neuauswahl verlangen. Ein richtiger Schutzstopp kann die Schutzprüfung bestehen, während der Folgeauftrag abgebrochen bleibt.

**Abschluss je Versuch.** Laufkennung, Aufbau, Softwarestände, Gerät, Netz, Messmittel, Zeitbasis, Unsicherheit, Soll, Ist und Rohdatenpfad festhalten. Je A-Kriterium und Prüfebene „bestanden“, „nicht bestanden“ oder „offen“ ausweisen. Eine nachgewiesene Grenzverletzung bleibt ein Fehler. Fehlende Belege bleiben offen. Änderungen am Aufbau oder Programm erfordern eine erneute Bewertung der betroffenen Nachweise.
