---
titel: "Curiosity – Vom Mars zur mobilen Robotik"
untertitel: "Anforderungsauftrag V0.1 · Lernweg mit zwölf Modulen"
tags: [Mobile Robotik, Naturwissenschaften, Mars, GalaxyRVR]
---

# Auftrag und Lernziel

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

\setstretch{1.13}\renewcommand{\arraystretch}{1.16}\setlength{\parskip}{4pt}

**Wie kann Curiosity nach mehr als vierzehn Jahren auf dem Mars noch Gestein untersuchen?** Seit der Landung 2012 hat das Team die Radregelung und das Bohrverfahren verändert (JPL 2017, 2018, 2026a). Der Lernweg soll erklären, wie solche Entscheidungen den Forschungsbetrieb verlängern und welche Aussagen die Messungen erlauben. Der GalaxyRVR dient als Vergleichsmodell (Unger 2026a, Codex 2026).

> [!warning] Entwurf zur Abstimmung
>
> Alle zwölf Module sind offen. V0.1 beauftragt weder die Ausarbeitung des Lernhefts noch Änderungen an der Firmware, Beschaffung, Upload oder Fahrversuche. Der eigenständige Rover-Auftrag V0.2 bleibt unverändert.

\newpage

# Wie der Lernweg aufgebaut ist

**Zielgruppe [KI-Ergänzung].** Deutschsprachiges Selbststudium mit Grundkenntnissen in Algebra, Einheiten und Diagrammen. Das Lernheft soll alle Daten enthalten, die für die Kernaufgaben mit Papier und Taschenrechner nötig sind. Programmierung und ein fahrbereiter Rover sind optional.

**Ergebnis [KI-Ergänzung].** Am Ende kann der Lernende an einem konkreten Befund erklären, welche technische Entscheidung ihn ermöglicht hat, wie belastbar die Deutung ist und wo die Übertragung auf den GalaxyRVR endet.

**Acht Schritte je Modul** (Codex 2026, Lernmethodik)

| Schritt | Anforderung an das spätere Lernheft [KI-Ergänzung] |
|:-----------------------|:----------------------------------------------------|
| 1 · Forschungsfrage | Eine überprüfbare Vermutung und eine mögliche Gegenbeobachtung formulieren lassen. |
| 2 · Mission | Ein Ereignis, Bild oder Messprotokoll von NASA oder JPL mit Ort, Zeitpunkt und Fundstelle zuordnen. |
| 3 · Naturwissenschaft | Die physikalische oder chemische Ursache und eine konkurrierende Erklärung untersuchen. |
| 4 · Mathematik | Mit Einheiten rechnen oder ein Diagramm auswerten. Vorzeichen, Größenordnung und Annahmen prüfen. |
| 5 · Mobile Robotik | Vom Messwert über die Entscheidung zur Wirkung am Rover gehen. Einen Ausfall betrachten. |
| 6 · Experiment | Eine Einflussgröße variieren, die übrigen festhalten. Einen Vergleich am Fahrzeug getrennt ausweisen. |
| 7 · Messlabor | Herkunft, Referenz, Abweichung und Messgrenze protokollieren. Modellwerte als solche kennzeichnen. |
| 8 · Lernkontrolle | Einen veränderten Fall selbst begründen. Lösungsweg und Bewertung getrennt zugänglich machen. |

**Reihenfolge [KI-Ergänzung].** C01 eröffnet zwei unabhängige Themenbereiche. C02 bis C04 behandeln die Fahrt und ihren Energiebedarf. C05 bis C08 klären, was der Rover wahrnimmt und übermittelt. C09 verbindet beide Bereiche. C10 und C11 verfolgen den Weg einer Gesteinsprobe. C12 führt die Ergebnisse zusammen.

**Kennungen [KI-Ergänzung].** Die Modulnummer verbindet Lernziel (E), gefordertes Ergebnis (F), Prüfung (T) und Abnahmekriterium (A). Die Kennungen C01-E bis C12-A gelten nur für diesen Lernweg. Je zwei Module haben eine gemeinsame Transferfrage.

\newpage

# C01 · Mission und Systemarchitektur

**Was zählt beim Langzeitrekord?** Am 23. Dezember 2026 erreichte Curiosity im Gale-Krater seinen 5.112. Marstag. Ein Marstag (Sol) dauert rund \qty{24}{\hour} und \qty{39}{\minute}. Opportunity kam auf 5.111 Sols. Am Mount Sharp hatte Curiosity bereits \qty{1}{\kilo\metre} Höhe gewonnen (JPL 2026a, Abs. 1–3, JPL 2026b, Missionsvergleich).

| Bezug | Erde, Mars und Missionsbetrieb [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C01-E · Ziel | Erklären, wie ein Forschungsteam auf der Erde einen Auftrag plant und der Rover ihn vor Ort ausführt. |
| C01-F · Ergebnis | Zeitstrahl mit Sol und Erddatum sowie ein Blockbild für Energie, Antrieb, Sensoren, Rechner und Funk. |
| C01-T · Prüfung | Ein Messprogramm im Stand mit einem Fahrtag vergleichen. Die Dauer eines Sols in Erdstunden umrechnen. |
| C01-A · Kriterium | Die Differenz von einem Sol ist belegt. Zeit, Strecke und Höhengewinn sind getrennt. Das Blockbild zeigt, wie ein Messwert bei ruhendem Antrieb zur Erde gelangt. |

# C02 · Rocker-Bogie-Fahrwerk

**Bleiben sechs Räder immer am Boden?** Wippen und Drehgestelle gleichen Höhenunterschiede aus. Trotz dieser Geometrie kann ein Rad abheben. Dann tragen die übrigen Räder mehr Last (NASA/JPL 2012, S. 38, JPL 2017, Abschnitt zu abhebenden Rädern).

| Bezug | Kräfte, Hebelgesetz und Statik [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C02-E · Ziel | An einer Seitenansicht erklären, wie Gelenke und Hebelarme die Stützkräfte beeinflussen. |
| C02-F · Ergebnis | Beschriftete Skizze einer ebenen und einer gestuften Auflage mit Drehpunkt, Kraftpfeilen und Hebelarmen. |
| C02-T · Prüfung | In einem vereinfachten Wippenmodell einen Hebelarm ändern. Anschließend den Kontakt an einer Stütze aufheben. |
| C02-A · Kriterium | Kräfte und Momente im ruhenden Modell sind ausgeglichen. Am freien Rad wirkt keine Stützkraft. Die Beobachtung erlaubt keine allgemeine Klettergrenze. |

> [!question] Transferfrage für C01 und C02 [KI-Ergänzung]
>
> Welche Daten müsste Curiosity zur Erde senden, damit das Team ein abgehobenes Rad von einem durchdrehenden Rad mit Bodenkontakt unterscheiden kann?

\newpage

# C03 · Motoren und Antrieb

**Wie schützt Software ein Rad vor einem spitzen Stein?** Die Traktionsregelung schätzt aus der Bewegung des Fahrwerks die Radkontakte und passt die einzelnen Drehzahlen an. So drücken die anderen Räder das kletternde Rad weniger stark gegen den Stein (JPL 2017, Traktionsregelung).

| Bezug | Drehmoment, Leistung und Reibung [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C03-E · Ziel | Aus Motormoment und Übersetzung die Kraft am Rad ableiten und die Haftgrenze berücksichtigen. |
| C03-F · Ergebnis | Weg aus den Radumdrehungen mit der gemessenen Strecke vergleichen. Leistung und Verluste am Rad bilanzieren. |
| C03-T · Prüfung | Bei gleicher Raddrehzahl und gleichem Radmoment den Radius im Modell verdoppeln. Einen Fall mit Schlupf ergänzen. |
| C03-A · Kriterium | Im Idealfall verdoppelt sich die Umfangsgeschwindigkeit und die Umfangskraft halbiert sich. Die Leistung bleibt gleich. Bei Schlupf weichen Radweg und Bodenstrecke ab. |

# C04 · Energieversorgung

**Warum braucht Curiosity Akkus, obwohl er laufend Strom erzeugt?** Der Radioisotopengenerator wandelt einen Teil der Zerfallswärme von Plutonium-238 in Strom um. Ein Teil der Abwärme heizt den Rover. Die Akkus decken Lastspitzen, die über der Generatorleistung liegen (NASA/JPL 2012, S. 41).

| Bezug | Radioaktivität und Thermodynamik [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C04-E · Ziel | Wärmefluss, elektrische Leistung und gespeicherte Energie unterscheiden. Den Einfluss von Ruhezeiten auf den Ladezustand erklären. |
| C04-F · Ergebnis | Energieflussbild und Bilanz für einen Modelltag mit Fahrt, Messung, Funk und Ruhe. Anfangsladung und Verluste angeben. |
| C04-T · Prüfung | Einen Messvorgang in die Fahrzeit verschieben. Danach dieselbe Bilanz mit verringerter Generatorleistung beurteilen. |
| C04-A · Kriterium | Die Bilanz zeigt den höchsten Leistungsbedarf und den niedrigsten Ladestand. Die nutzbare Abwärme bleibt von der elektrischen Energie getrennt. |

> [!question] Transferfrage für C03 und C04 [KI-Ergänzung]
>
> Kurzer Weg über spitze Steine oder längerer Weg auf ebenem Boden? Welche Daten braucht das Team, um Energiebedarf und Radverschleiß abzuwägen?

\newpage

# C05 · Sensorik und Trägheitsmessung

**Was verrät ein stehender Rover über einen Berg?** Forschende werteten mehr als 700 Messungen der Navigationssensoren aus. Sie korrigierten Einflüsse von Neigung und Temperatur. Der Vergleich mit Schwerefeldmodellen und Mineraldaten spricht für poröse Schichten am Mount Sharp (JPL 2019, Messmethode).

| Bezug | Beschleunigung und Gravitation [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C05-E · Ziel | Erklären, wie die Trägheitsmesseinheit (IMU) eine Neigung im Stand erfasst und was sich während der Fahrt ändert. |
| C05-F · Ergebnis | Achsenskizze und Diagramm der Längskomponente des Sensorsignals über dem Neigungswinkel. Positive Richtung festlegen. |
| C05-T · Prüfung | Waagerechte Lage sowie gleich große positive und negative Winkel vergleichen. Einen konstanten Sensorfehler ergänzen. |
| C05-A · Kriterium | Die idealen Werte wechseln mit der Neigung das Vorzeichen. Der konstante Fehler bleibt. Die Neigung allein erlaubt keine Aussage zur Gesteinsdichte. |

# C06 · Kameras und Bildverarbeitung

**Welche Farben hatte der Stein vor der Kamera?** Die Mastkamera beobachtet ausgewählte Wellenlängen. Das Team setzte das Rekordbild aus Aufnahmen zweier Kameras zusammen und passte die Farben an irdische Lichtverhältnisse an (NASA/JPL 2012, S. 12, JPL 2026a, Bildverarbeitung).

| Bezug | Optik, Licht und Spektrum [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C06-E · Ziel | Beleuchtung, Reflexion, Filter und digitale Verarbeitung als Einflüsse auf die Bildwerte unterscheiden. |
| C06-F · Ergebnis | Vergleich zweier Aufnahmen desselben Motivs mit markierter Referenzfläche, Kanalwerten und Bearbeitungsstand. |
| C06-T · Prüfung | Bei sonst gleichen Bedingungen Bilder unter zwei Lichtfarben auswerten. Die Deutung mit und ohne neutrale Referenzfläche vergleichen. |
| C06-A · Kriterium | Änderungen der Kanalwerte sind nachvollziehbar. Die Auswertung nennt eine alternative Ursache der Farbänderung und begründet, weshalb eine Mineralbestimmung offenbleibt. |

> [!question] Transferfrage für C05 und C06 [KI-Ergänzung]
>
> Im Bild verläuft eine Gesteinsschicht schräg. Wie lässt sich mit den zeitgleichen Lagedaten des Rovers prüfen, welchen Anteil die Kameraneigung daran hat?

\newpage

# C07 · Navigation und Hindernisse

**Wie findet Curiosity einen Weg durch unbekanntes Gelände?** Aus Stereobildern leitet der Bordcomputer Geländeformen ab. Er bewertet mögliche Wege zu einem vorgegebenen Ziel (JPL 2013a, Beschreibung der autonomen Navigation).

| Bezug | Geometrie und Trigonometrie [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C07-E · Ziel | Erklären, wie zwei Blickrichtungen die Entfernung eingrenzen und wie Fahrzeugbreite und Kurvenfahrt den Platzbedarf bestimmen. |
| C07-F · Ergebnis | Maßstäbliche Draufsicht mit Sichtstrahlen, Hindernis, Fahrzeugumriss, überstrichener Fläche und unbekannten Bereichen. |
| C07-T · Prüfung | Eine breite und eine schmale Lücke sowie eine verdeckte Kurveninnenseite vergleichen. Die Messunsicherheit vergrößern. |
| C07-A · Kriterium | Der Schnittpunkt der Strahlen ist geometrisch prüfbar. Die Entscheidung berücksichtigt die gesamte Fahrzeugkontur. Unbekannter Raum gilt im Modell als gesperrt. |

# C08 · Kommunikation und Telemetrie

**Wann ist ein Bild für eine Fahrentscheidung zu alt?** Curiosity funkt direkt zur Erde oder über Satelliten in der Marsumlaufbahn (NASA/JPL 2012, S. 41–42). Wie alt ein Bild bei Empfang ist, hängt auch von Wartezeiten ab.

| Bezug | Elektromagnetische Wellen und Laufzeit [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C08-E · Ziel | Signallaufzeit, Übertragungsdauer, Wartezeit und Verarbeitung auseinanderhalten. Die Folgen für die Aufgabenverteilung erklären. |
| C08-F · Ergebnis | Zeitdiagramm von der Aufnahme bis zur Anzeige und vom neuen Befehl bis zur Bestätigung. Zeitbasis und Datenmenge angeben. |
| C08-T · Prüfung | Datenrate und Entfernung einzeln verdoppeln. Danach einen Fall ohne Empfangsbestätigung prüfen. |
| C08-A · Kriterium | Bei gleicher Datenmenge halbiert sich die reine Sendedauer im ersten Fall. Im zweiten verdoppelt sich die Signallaufzeit. Ohne Bestätigung bleibt der Empfang offen. |

> [!question] Transferfrage für C07 und C08 [KI-Ergänzung]
>
> Eine Kante wird erst nach der Bildübertragung sichtbar. Was muss der Rover vor Ort entscheiden und welche Daten braucht das Team auf der Erde?

\newpage

# C09 · Autonomie und Regelung

**Wer setzt das Ziel und wer regelt die Räder?** Die Wahl eines Fahrwegs und die Anpassung der Raddrehzahlen lösen unterschiedliche Aufgaben (JPL 2013a, Wegwahl, JPL 2017, Traktionsregelung).

| Bezug | Dynamik und Rückkopplung [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C09-E · Ziel | Planung, laufende Regelung und Schutzfunktion trennen. Erklären, wie ein verzögerter Messwert die Gegensteuerung beeinflusst. |
| C09-F · Ergebnis | Regelkreis für die Gierrate mit Sollwert, Messwert, Stellgröße und Störung. Wegentscheidung und Stopp separat einzeichnen. |
| C09-T · Prüfung | Eine Störung mit und ohne Korrektur vergleichen. Verzögerung, falsches Vorzeichen und Messausfall einzeln prüfen. |
| C09-A · Kriterium | Die Korrektur wirkt dem Fehler entgegen. Die verspätete Reaktion ist im Zeitverlauf erkennbar. Ein falsches Vorzeichen verstärkt den Fehler. Bei Messausfall fordert das Modell einen Stopp. |

# C10 · Roboterarm und Bohrtechnik

**Wie konnte Curiosity trotz eines Defekts wieder bohren?** Nach einem mechanischen Problem nutzte das Team den Arm für den Vorschub des ausgefahrenen Bohrers. Im Mai 2018 gelang damit die Probenahme bei „Duluth“. „Nazca“ war 2026 die 49. erfolgreiche Bohrung (JPL 2018, PIA22326, JPL 2026b, Bild „Nazca“).

| Bezug | Werkstoffkunde und Geologie [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C10-E · Ziel | Den Kraftfluss vom Gelenk bis zum Gestein erklären. Vorschub, Drehung und Materialwiderstand getrennt betrachten. |
| C10-F · Ergebnis | Zwei Prinzipskizzen für ursprünglichen und geänderten Vorschub. Kraft, Hebelarm und mögliche Verunreinigung der Probe markieren. |
| C10-T · Prüfung | Im Modell bei gleicher Kraft den senkrechten Hebelarm ändern. Danach lockeres und festes Material gegenüberstellen. |
| C10-A · Kriterium | Die Momentenänderung folgt aus dem Hebelarm. Der Arm übernimmt den Vorschub. Die Bewertung nennt eine mechanische Grenze und eine mögliche Verfälschung der Probe. |

> [!question] Transferfrage für C09 und C10 [KI-Ergänzung]
>
> Der Bohrer kommt kaum voran. Wie könnte das Team einen höheren Gesteinswiderstand von einer blockierten Armbewegung unterscheiden?

\newpage

# C11 · Wissenschaftliche Instrumente

**War Yellowknife Bay früher bewohnbar?** In Yellowknife Bay fand das Team unter anderem Tonminerale und chemische Verbindungen in unterschiedlichen Oxidationsstufen. Daraus leitete es günstige Bedingungen für Mikroorganismen ab (JPL 2013b, Auswertung der Bohrprobe).

| Bezug | Chemie, Mineralogie und Astrobiologie [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C11-E · Ziel | Die Mineralanalyse durch Röntgenbeugung (CheMin) von der chemischen Probenanalyse (SAM) unterscheiden (NASA/JPL 2012, S. 16–17). |
| C11-F · Ergebnis | Für zwei Befunde jeweils Probe, Instrument, Beobachtung, Schlussfolgerung und verbleibende Unsicherheit zuordnen. |
| C11-T · Prüfung | Zwei Entstehungsorte der Tonminerale vergleichen. Prüfen, ob ein Foto dieselbe Aussage tragen würde wie die Probenanalyse. |
| C11-A · Kriterium | Die Deutung stützt sich auf beide Befunde und nennt eine alternative Erklärung. Frühere Bewohnbarkeit lässt offen, ob dort Leben existierte. |

# C12 · Langzeitbetrieb und Verschleiß

**Wie schont das Team den Rover?** Für das Rekordfoto änderte das Team die Armbewegungen, um die Bremsen zu schonen. Die Belastung durch energiereiche Teilchen misst das Instrument RAD (JPL 2026a, Armbremsen, NASA/JPL 2012, S. 20).

| Bezug | Alterung, Strahlung und Zuverlässigkeit [KI-Ergänzung] |
|:-------------------|:-------------------------------------------------------|
| C12-E · Ziel | Mechanischen Verschleiß, verfügbare Energie und Strahlenbelastung unterscheiden. Für jede Größe einen beobachtbaren Hinweis nennen. |
| C12-F · Ergebnis | Zwei Tagespläne für dieselbe Forschungsfrage vergleichen. Fahrweg, Armbewegungen, Energiereserve, Datenqualität und Ausfallfolgen ausweisen. |
| C12-T · Prüfung | Die verfügbare Energie verringern und einen Antrieb als eingeschränkt markieren. Eine Beobachtung auswählen, die im Stand möglich bleibt. |
| C12-A · Kriterium | Der geänderte Plan ermöglicht eine auswertbare Beobachtung und benennt den Verzicht. Eine Strahlungsmessung allein belegt keine Ursache eines Defekts. |

> [!question] Transferfrage für C11 und C12 [KI-Ergänzung]
>
> Der Arm muss geschont werden. Was verrät die Mastkamera über eine Gesteinsschicht und welche Frage bleibt ohne Bohrprobe offen?

\newpage

# Was lässt sich am GalaxyRVR prüfen?

**Optionale Vertiefung.** Die Versuche MR-01 bis MR-10 und die Arbeitspakete (AP) stammen aus dem [Rover-Auftrag V0.2](Anforderungsauftrag-V0.2.md) (Unger 2026b, Versuchsplan). Die Tabelle nennt die früheste Zuordnung im Entwurf. Die Lernziele lassen sich unabhängig davon am Modell prüfen.

| Modul | Versuch und Paket | Vergleich und Grenze [KI-Ergänzung] |
|:------------|:--------------------|:----------------------------------------|
| C05, C07 | MR-01 · AP0 | Karton und Stoff bei gleichem Abstand vergleichen. Das IR-Modul meldet nur einen Schaltzustand. |
| C09, C12 | MR-02 · AP1 | Sensorausfall und Wiederkehr betrachten. Ein Stoppbefehl belegt noch keinen Stillstand. |
| C02, C03 | MR-03 · AP4 | Wegschätzung auf zwei Böden mit einer unabhängigen Messung vergleichen. Die Abweichung allein belegt keinen Schlupf. |
| C03 | MR-04 · AP4 | Strecke, Zeit, Last und Spannung vergleichen. Der Stellwert allein verrät die Drehzahl nicht. |
| C07, C09 | MR-05 · AP4 | Stoppanforderung, Abschalten und Ende der Bewegung auf derselben Zeitachse markieren. |
| C05, C09 | MR-06 · AP4 | Seitlichen Versatz mit und ohne Korrektur der Gierrate vergleichen. |
| C04, C12 | MR-07 · AP6 | Für die Energie je Strecke zusätzlich den Strom messen und die Leistung über die Zeit integrieren. |
| C06, C08 | MR-08 · AP3 | Alter des Livebilds am iPhone, iPad oder Mac prüfen. Das lokale Netz bildet die Signallaufzeit zum Mars nicht ab. |
| C07, C09 | MR-09 · AP7 | Freie, blockierte und verdeckte Durchfahrt unterscheiden. Ein Frontabstand genügt für den Schwenkbereich nicht. |
| C06, C09 | MR-10 · AP8 und AP9 | Markiertes und unmarkiertes Ziel getrennt betrachten. Die Objektfolge ist eine eigene Anwendung des Lernprojekts. |

**Grenzen des Vergleichs.** Die eigene Steuerung steuert die Räder seitenweise an (Unger 2026c, Antrieb). Für C05 ist die zusätzliche MPU6050 zur Neigungsmessung vorgesehen. C01 bleibt ein Systemvergleich. Für C10 und C11 genügen Skizzen und veröffentlichte Befunde. Ein Bohrer und ein Chemielabor gehören nicht zum vorgesehenen Aufbau (Unger 2026b, AP0).

\newpage

# Vier Konventionen und Abnahme

**Gemeinsame Grundlage.** Die vier Leitfäden gelten in Ausgabe 3. Für Lehrtexte sind die Fachbegriffe und die Herkunft der Angaben maßgeblich. Codevorgaben greifen, sobald ein späterer Auftrag Programmbeispiele vorsieht (Unger 2026d).

| Konvention | Nachweis je betroffenem Modul [KI-Ergänzung] |
|:-----------------------|:----------------------------------------------------|
| [Software und Standards](../konventionen/Fahrzeugtechnik-Robotik-Software-und-Standards.md) | Vom Lernziel über Ergebnis und Prüfung zum Kriterium und zurück verweisen. Die Werte der CAN-Übung bleiben auf diese Übung begrenzt. |
| [Namenskonventionen](../konventionen/namenskonventionen_fahrzeugtechnik_robotik.md) | Messwert und Schätzung trennen. `measured_distance_m` und `estimated_distance_m` haben dieselbe Einheit. Messstelle, Zeitbezug und Achsen angeben. |
| [Kommentarregeln](../konventionen/kommentar_konventionen_fahrzeugtechnik_robotik.md) | Gültigkeit, Einheiten, Fehlerreaktion und Grenzfälle einmal an der öffentlichen Schnittstelle erklären. Dazu dienen in C++ Doxygen-Kommentare im Header und in Python Docstrings. |
| [Lokale Tests und Git](../konventionen/Python-C-Cpp-lokal-testen-mit-Git.md) | Sollwerte unabhängig festlegen. Grundfall, Grenze und Ausfall prüfen. Nach einer Korrektur erneut prüfen. Werkzeugversion, Git-Stand und lokale Abweichungen protokollieren. |

**Bewertung eines Moduls [KI-Ergänzung]**

1. **Fachlich.** Der Lernende erklärt die technische Entscheidung und das Naturgesetz am selben Beispiel. Der Quellenbeleg ist auffindbar.
2. **Rechnerisch.** Eine zweite Person kann das Ergebnis mit den angegebenen Eingaben reproduzieren. Einheit und begründete Toleranz stehen vor der Prüfung fest.
3. **Kritisch.** Die Gegenprobe ist ausgewertet. Das Urteil benennt eine Unsicherheit und eine Grenze des Vergleichs mit dem GalaxyRVR.

**Quellen und Satz.** Das Projekt verwendet Einheiten an Messwerten, Kurzbelege nach Autor und Jahr sowie eine Kennzeichnung für KI-Ergänzungen (Unger 2026d, Schreibregeln). **Bildprüfung [KI-Ergänzung].** Bei NASA-Aufnahmen Bildkennung, Urheber, Bearbeitung und Fundstelle angeben. Markdown und A4-PDF auf gleiche Inhalte und erreichbare Verweise prüfen.

**Prüfstatus [KI-Ergänzung].** Je Kennung Eingabe, Soll, Ist, Beleg und Datum festhalten. „Bestanden“ erfordert alle drei Punkte und das zugehörige A-Kriterium. Bei einem belegten Verstoß lautet das Urteil „nicht bestanden“. Fehlende Nachweise bleiben „offen“. Abnahmen am Fahrzeug werden separat geführt.

\newpage

# Abschluss und offene Entscheidungen

**Abschlussfrage [KI-Ergänzung].** Welcher wissenschaftliche Befund wäre trotz knapper Energie und zunehmenden Verschleißes noch erreichbar?

Für C12 soll der Lernende an zwei belegten Änderungen erklären, wie das Team Curiosity über Jahre einsatzfähig hielt. Dann vergleicht er für dieselbe Forschungsfrage eine Beobachtung im Stand mit einer Fahrt zur nächsten Probe. Er begründet seine Wahl anhand von Energiebedarf, Verschleiß und Messqualität. Als Gegenprobe fällt ein Sensor aus. Welche Aussage bleibt dann noch möglich?

**Vorgesehener Lieferumfang [KI-Ergänzung].** Ein späterer Auftrag soll ein deutschsprachiges Lernheft in Markdown und als PDF umfassen. Geplant sind zwölf einzeln nutzbare Module mit technischen SVG-Skizzen, NASA-Aufnahmen mit Bildnachweis, Aufgaben, getrennten Lösungen und je einem Messprotokoll. Der Abschluss gehört zu C12. Der Lernweg ist vollständig, wenn alle zwölf Lernnachweise und die Abschlussentscheidung belegt sind.

**Entscheidungen für V0.2 [KI-Ergänzung]**

| Offene Frage | Vorschlag zur Abstimmung |
|:------------------------------|:--------------------------------------------|
| Wie tief soll die Mathematik gehen? | Algebra und Trigonometrie im Kern. Fehlerfortpflanzung und Regelungsmodelle als Vertiefung. |
| Wie groß soll ein Modul sein? | Eine Frage je Lerneinheit. Den Zeitbedarf an C05 abschätzen, bevor ein fester Umfang für alle Module gilt. |
| Welche Daten dienen dem Einstieg? | Mit veröffentlichten NASA-Befunden beginnen. Fehlende Messfolgen durch klar bezeichnete Modelldaten ergänzen. |
| Welche Software ist sinnvoll? | Rechenweg von Hand ermöglichen. Python für wiederholte Auswertungen optional vorsehen. |
| Wie eng ist die Kopplung an den Rover? | Lernabnahme ohne Hardware ermöglichen. Reale Messungen erst nach den jeweiligen Prüfungen im Rover-Projekt. |
| Welcher Fall eignet sich für den Abschluss? | Eine Aufnahme mit der Mastkamera gegen eine neue Bohrprobe abwägen. Beide auf dieselbe geologische Frage beziehen. |

**Stand der Iteration.** Diese Entscheidungen bleiben offen. Die vorhandene Firmware kann nach einem Neustart selbst anfahren (Unger 2026c, Neustart). Der Lernweg erteilt keine Fahrzeugfreigabe.

\newpage

# Quellen

\renewcommand{\UrlFont}{\normalfont\fontsize{8.5}{10.5}\selectfont}

Codex (2026). *Curiosity – Vom Mars zur mobilen Robotik.* Vorschlag im Projektgespräch vom 30.12.2026, GPT-6, OpenAI. Zwölf Modulthemen und acht Schritte der Lernmethodik.

JPL (2013a). *NASA’s Mars Curiosity Debuts Autonomous Navigation.* Jet Propulsion Laboratory, 27.08.2013. [Stereobilder und Wegwahl](https://www.jpl.nasa.gov/news/nasas-mars-curiosity-debuts-autonomous-navigation/), abgerufen am 30.12.2026.

JPL (2013b). *NASA Rover Finds Conditions Once Suited for Ancient Life on Mars.* Jet Propulsion Laboratory, 12.03.2013. [Yellowknife Bay](https://www.jpl.nasa.gov/news/nasa-rover-finds-conditions-once-suited-for-ancient-life-on-mars/), abgerufen am 30.12.2026.

JPL (2017). *An Algorithm Helps Protect Mars Curiosity’s Wheels.* Jet Propulsion Laboratory, 29.06.2017. [Radlast und Bodenkontakt](https://www.jpl.nasa.gov/news/an-algorithm-helps-protect-mars-curiositys-wheels/), abgerufen am 30.12.2026.

JPL (2018). *Curiosity Successfully Drills “Duluth”.* Jet Propulsion Laboratory, 23.05.2018. [Bild und Erläuterung PIA22326](https://www.jpl.nasa.gov/images/pia22326-curiosity-successfully-drills-duluth/), abgerufen am 30.12.2026.

JPL (2019). *“Mars Buggy” Curiosity Measures a Mountain’s Gravity.* Jet Propulsion Laboratory, 31.01.2019. [Gravimetrie am Mount Sharp](https://www.jpl.nasa.gov/news/mars-buggy-curiosity-measures-a-mountains-gravity/), abgerufen am 30.12.2026.

JPL (2026a). *NASA’s Curiosity Mars Rover Becomes Longest-Operating Surface Mission.* Jet Propulsion Laboratory, 23.12.2026. [Betriebsrekord und Kameraführung](https://www.jpl.nasa.gov/news/nasas-curiosity-mars-rover-becomes-longest-operating-surface-mission/), abgerufen am 30.12.2026.

JPL (2026b). *NASA’s Mars Rovers Close Out Year of Records, New Science.* Jet Propulsion Laboratory, 08.12.2026. [Jahresbilanz und Bohrung „Nazca“](https://www.jpl.nasa.gov/news/nasas-mars-rovers-close-out-year-of-records-new-science/), abgerufen am 30.12.2026.

NASA/JPL (2012). *Mars Science Laboratory Landing.* Press Kit, Juli 2012. [Technische Missionsbeschreibung](https://www.jpl.nasa.gov/news/press_kits/MSLLanding.pdf), S. 12, 16–17, 20, 38 und 41–42. Abgerufen am 30.12.2026.

Unger, J. (2026a). *Auftrag für den Lernweg Curiosity.* Projektgespräch vom 30.12.2026. Gleichrangige Themen Mobile Robotik und Naturwissenschaften, V0.1 zur Diskussion.

Unger, J. (2026b). *Mars-Rover · Anforderungsauftrag V0.2.* 30.12.2026, Git-Stand `b14cfba`. AP0 bis AP10, Versuchsplan MR-01 bis MR-10.

Unger, J. (2026c). *Mars-Rover · Entwicklerinfo.* 30.12.2026, Git-Stand `b14cfba`. [Softwarestand und Datenfluss](Entwicklerinfo.md), Kapitel 1 und 2.

Unger, J. (2026d). *Vier Konventionen für Fahrzeugtechnik und Robotik.* Ausgabe 3, 28.12.2026. [Schreibregeln und gemeinsame Vorlage](https://github.com/unger-robotics/schreiben_md_pdf/tree/46c5580ef1f998968b8119c840de1b566661b634), abgerufen am 30.12.2026.
