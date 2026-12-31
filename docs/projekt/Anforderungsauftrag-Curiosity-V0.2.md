---
titel: "Curiosity – Vom Mars zur mobilen Robotik"
untertitel: "Anforderungsauftrag V0.2 · Lernweg mit zwölf Modulen"
tags: [Mobile Robotik, Naturwissenschaften, Mars, GalaxyRVR]
---

# Auftrag und Lernziel

**KI:** GPT-6 (Codex) · **Version:** 2026-12-30

\setstretch{1.13}\renewcommand{\arraystretch}{1.16}\setlength{\parskip}{4pt}

**Wie kann Curiosity nach mehr als vierzehn Jahren auf dem Mars noch forschen?** Der Lernende soll an einer Gesteinsprobe erklären, wie der Rover sie gewinnt, welche Messungen eine Deutung stützen und wie das Team eine wissenschaftliche Aufgabe trotz eines Ausfalls weiterverfolgt (JPL 2026a, Unger 2026a).

> [!warning] Planungsfassung
>
> Die zwölf Empfehlungen sind übernommen. Alle Abnahmen stehen aus. Lernhefte, Versuche, Programmierung, Beschaffung und Fahrten sind nicht freigegeben. Der eigene Firmware-Auftrag V0.2 bleibt unverändert.

\newpage

# Zwölf Entscheidungen für V0.2

Die Fragen 01 bis 06 stammen aus [V0.1](Anforderungsauftrag-Curiosity-V0.1.md). Die Prüfung ergänzte die Fragen 07 bis 12. Alle zwölf Empfehlungen gelten für den Entwurf (Codex 2026a, 2026b, Unger 2026a).

| Nr. | Übernommene Entscheidung | Zuordnung |
|:-----|:----------------------------------------------|:------------------|
| 01 | Drei mathematische Stufen verbinden Grundlagen, technische Rechnung und optionale Vertiefung. | Lernmethode, C01–C12 |
| 02 | Je Modul 6–10 Seiten und 3–5 Lernstunden ansetzen. Mit C05 und C11 die Planung überprüfen. | Umfang und Pilotprüfung |
| 03 | NASA-Originaldaten bevorzugen. Publizierte Befunde, eigene Messungen und Modelldaten getrennt führen. | Datenherkunft, C10–C11 |
| 04 | Der Kern bleibt von Hand lösbar. Optional sind Auswertungen in Python mit Jupyter und Robotikbeispiele in C und C++ vorgesehen. | Vertiefungen, Konventionen |
| 05 | Jedes Modul ist ohne Fahrzeug bearbeitbar. Der GalaxyRVR ergänzt den Lernweg durch optionale Versuche. | MR-01 bis MR-10 |
| 06 | Eine Tagesmission mit knappem Energievorrat, Verschleiß und einem Sensorausfall planen. | Abschluss in C12 |
| 07 | Von technischen Grundlagen bis zum Niveau einer einführenden Hochschulveranstaltung führen. | Lernabschnitte I–IV |
| 08 | Mobile Robotik und Naturwissenschaften erhalten je Modul ein eigenes, gleichwertiges Lernziel. | C01-E bis C12-E |
| 09 | Jedes Modul erklärt eine Entscheidung zu Alterung, Wartung, Energie, Diagnose oder Ausfall. | Langzeitfragen, C12 |
| 10 | NASA-Aufnahmen mit eigenen technischen SVG-Skizzen, Blockbildern, Kraftdiagrammen und Messkurven verbinden. | Abbildungen, Lieferumfang |
| 11 | Verständnis, Rechnung, Fehleranalyse und Transfer getrennt prüfen. Musterlösungen und Bewertung ausweisen. | Lernkontrolle und Abnahme |
| 12 | Zwölf Einzelhefte, ein Gesamtlehrheft, eine einseitige A4-Übersicht und ein eigenes Versuchs- und Messheft vorsehen. | Lieferumfang und Satz |

**Änderung gegenüber V0.1.** C05 verlangt jetzt eine dynamische Gegenprobe. C08 verlangt ein Urteil über die Verwendbarkeit eines Bildes. C10 und C11 folgen derselben Probe. C12 prüft die vollständige Missionsentscheidung.

\newpage

# Lernabschnitte und Umfang

**Einstieg.** Das deutschsprachige Selbststudium beginnt mit Einheiten, einfachen Gleichungen und dem Lesen von Diagrammen. Die späteren Module verlangen zunehmend eigenständige Modellwahl, Fehleranalyse und Quellenkritik. Papier und Taschenrechner genügen für den Kern (Codex 2026b, Fragen 01, 04, 05 und 07).

| Abschnitt | Module | Gemeinsames Ergebnis [KI-Ergänzung] |
|:-----------------------------|:------------------|:------------------------------|
| I · Fortbewegung auf dem Mars | [C01](#c01-mission-und-systemarchitektur), [C02](#c02-rocker-bogie-fahrwerk), [C03](#c03-motoren-und-antrieb) | Von der Landung bis zum Radkontakt erklären, wie Untergrund und Schwerkraft die Fahrt begrenzen. |
| II · Energie und Wahrnehmung | [C04](#c04-energieversorgung), [C05](#c05-sensorik-und-trägheitsmessung), [C06](#c06-kameras-und-bildverarbeitung) | Eine Beobachtung energetisch einordnen und Einflüsse von Lage und Beleuchtung prüfen. |
| III · Intelligentes Handeln | [C07](#c07-navigation-und-hindernisse), [C08](#c08-kommunikation-und-telemetrie), [C09](#c09-autonomie-und-regelung) | Begründen, wann der Rover eine Route ändern oder eine Fahrt unterbrechen muss. |
| IV · Forschen und Überleben | [C10](#c10-roboterarm-und-bohrtechnik), [C11](#c11-wissenschaftliche-instrumente), [C12](#c12-langzeitbetrieb-und-verschleiß) | Den Weg einer Gesteinsprobe verfolgen und die nächste Beobachtung bei begrenzten Mitteln wählen. |

**Einzelnutzung [KI-Ergänzung].** Die genannten Vorstufen sind Empfehlungen. Jedes Einzelheft enthält benötigte Begriffe, Formeln, Vergleichsdaten und Bildausschnitte. Bei Quereinstieg liegen die nötigen Ergebnisse anderer Module als gekennzeichnete Vorgaben vor.

**Planungswerte für das spätere Gesamtlehrheft** (Codex 2026b, Umfang)

| Bestandteil | Seiten | Lernzeit |
|:----------------------------------|:------------|:------------------------|
| Einführung und Grundlagen | 8–12 | Im Selbststudium enthalten |
| Zwölf Module mit je 6–10 Seiten | 72–120 | Je 3–5 Stunden |
| Lösungen und Auswertungen | 20–30 | Im Selbststudium enthalten |
| **Gesamtlehrheft** | **100–162** | **36–60 Stunden** |
| Optionale Praxis mit Messheft | Separat | Zusätzlich 12–24 Stunden |

**Pilotprüfung [KI-Ergänzung].** Nach gesonderter Freigabe den Aufwand an C05 (Messtechnik) und C11 (wissenschaftliche Auswertung) prüfen. Seitenzahl, Bearbeitungszeit, benötigte Hilfen und Fehlinterpretationen getrennt erfassen. Bei Abweichungen die Planung vor den übrigen Heften anpassen.

\newpage

# Lernmethode und Datenherkunft

**Drei Stufen** (Codex 2026b, Fragen 01 und 07)

1. **Grundlagen.** Größen, Einheiten und Bezugsrichtung klären. Eine Erwartung formulieren und eine Skizze oder ein Diagramm lesen.
2. **Technische Rechnung.** Eine Beziehung auswählen, Zwischenschritte von Hand zeigen und die Größenordnung prüfen. Bei qualitativen Fragen ergänzen Messwerte oder ein Diagramm die fachliche Begründung.
3. **Vertiefung.** Optional Unsicherheit, Grenzfälle oder ein erweitertes Modell untersuchen. Programme können eine von Hand geprüfte Rechnung wiederholen.

**Acht Schritte in jedem Modul** (Codex 2026a, Lernmethodik)

| Schritt | Anforderung an das spätere Lernheft [KI-Ergänzung] |
|:------------------------|:------------------------------------------------|
| 1 · Forschungsfrage | Eine prüfbare Vermutung und eine mögliche Gegenbeobachtung nennen lassen. |
| 2 · Mission | Ereignis, Instrument, Ort, Datum oder Sol und Fundstelle dokumentieren. |
| 3 · Naturwissenschaft | Eine Ursache mit einer plausiblen Alternative vergleichen. |
| 4 · Mathematik | Einheit, Vorzeichen, Annahmen und Grenzen der Rechnung prüfen. |
| 5 · Mobile Robotik | Vom Messwert über die Entscheidung zur Wirkung am Rover gehen. Einen Ausfall betrachten. |
| 6 · Experiment | Eine Einflussgröße im Modell ändern. Reale Messungen getrennt ausweisen. |
| 7 · Messlabor | Eingabe, Referenz, Ergebnis, Abweichung und Messgrenze protokollieren. |
| 8 · Lernkontrolle | Einen veränderten Fall begründen und mit getrennt zugänglichen Lösungen prüfen. |

**Herkunft [KI-Ergänzung].** NASA-Daten mit Produktkennung, Instrument und Bearbeitungsstand bevorzugen. Ein publiziertes Diagramm ist eine Auswertung. Abgelesene Werte tragen eine Ableseunsicherheit. Eigene Messungen benötigen Aufbau, Datum und Laufkennung. Modelldaten und Simulationen erhalten Annahmen und Erzeugungsweg. Fehlende Werte bleiben als Lücke mit Begründung sichtbar.

**Leseschlüssel [KI-Ergänzung].** E bezeichnet die Lernziele, F das geforderte Ergebnis, T die Prüfung und A das Kriterium. Die Fallnummer verbindet beide Spalten einer Prüfzeile. So verweist C05-T.02 auf C05-A.02 und zurück. Die Kennungen gelten nur für diesen Lernweg.

\newpage

# C01 Mission und Systemarchitektur

**Abschnitt I** · Einstieg über die Landung im Gale-Krater

**Was zählt beim Langzeitrekord?** 2012 meldete das Team nacheinander den geöffneten Fallschirm, das Abtrennen des Hitzeschilds und das Absenken des Rovers am Sky Crane (JPL 2012a, Landesequenz). Am 23. Dezember 2026 erreichte Curiosity seinen 5.112. Marstag, einen Sol mehr als Opportunity. Ein Sol dauert rund \qty{24}{\hour} und \qty{39}{\minute}. Der Höhengewinn am Mount Sharp hatte bereits \qty{1}{\kilo\metre} erreicht (JPL 2026a, Abs. 1–3, JPL 2026b, Missionsvergleich).

| C01-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Den Übergang vom angehängten Rover zum selbstständigen Fahrzeug erklären. Energieversorgung, Rechner, Sensorik, Antrieb und Funk im Betrieb zuordnen. |
| Naturwissenschaften | Erdtag und Sol vergleichen. Begründen, wie Atmosphäre und Schwerkraft die Wahl der Bremsverfahren bei der Landung beeinflussen. |
| Langzeitbetrieb | Wie lässt sich auch an einem Tag ohne Fahrt ein wissenschaftliches Ergebnis erzielen? |

**C01-F · Ergebnis [KI-Ergänzung].** Zeitstrahl mit Datum, Sol und Beleg für Landung, Radregelung, Bohrverfahren, Rechnerwechsel und Rekord. Dazu ein Blockbild mit dem Weg eines Messauftrags von der Erde zum Rover und dem Rückweg der Daten.

| C01-T · Prüfung [KI-Ergänzung] | C01-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Die Landesequenz aus dem Protokoll rekonstruieren. Die Wirkung der Bremsverfahren in der Marsatmosphäre vergleichen. | Die Reihenfolge stimmt. Luftwiderstand am Fallschirm, Schub der Triebwerke und Absetzen an Seilen sind unterschieden. |
| 02 · Einen Sol in dezimale Erdstunden umrechnen. Beide Rekordstände vergleichen und den Höhengewinn einordnen. | Die Rechnung nutzt die gerundete Tageslänge. Der Vorsprung beträgt einen Sol. Betriebszeit, Fahrtstrecke und Höhe bleiben getrennt. |
| 03 · Im Blockbild den Antrieb als vorübergehend gesperrt markieren. | Ein konkreter Messwert lässt sich bis zum Empfang auf der Erde verfolgen. Benötigte Systeme und verbleibende Einschränkung sind benannt. |

**Vertiefung [KI-Ergänzung].** Den Einfluss der gerundeten Tageslänge auf eine lange Zeitrechnung abschätzen. Für die Datierung eines Missionsereignisses den veröffentlichten Zeitpunkt verwenden.

\newpage

# C02 Rocker-Bogie-Fahrwerk

**Abschnitt I** · Empfohlene Vorstufe C01

**Bleiben alle sechs Räder am Boden?** Wippen und Drehgestelle des Rocker-Bogie-Fahrwerks gleichen Unebenheiten aus. Trotzdem kann ein Rad abheben und die übrigen Räder stärker belasten. Die Fallbeschleunigung auf dem Mars beträgt rund 38 % des irdischen Werts (NASA/JPL 2012, S. 7 und 38, JPL 2017, Radkontakt).

| C02-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Wippe, Drehgestell und Kopplung der Seiten erklären. Bei fehlendem Kontakt die tatsächlich tragenden Räder bestimmen. |
| Naturwissenschaften | Masse und Gewichtskraft unterscheiden. Mit Hebelgesetz, Schwerpunkt und Stützfläche die statische Kippgrenze untersuchen. |
| Langzeitbetrieb | Wie wirkt sich ein entlastetes Rad auf die übrigen Kontaktstellen aus? |

**C02-F · Ergebnis [KI-Ergänzung].** Kraftdiagramm eines vereinfachten Wippenmodells und Draufsicht mit Schwerpunktprojektion und Stützfläche. Annahmen zu starrem Boden, ruhendem Fahrzeug und vernachlässigtem Rutschen angeben.

| C02-T · Prüfung [KI-Ergänzung] | C02-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Dieselbe Masse auf Erde und Mars vergleichen. In der Seitenansicht einen Hebelarm verändern. | Masse und Geometrie bleiben beim Ortswechsel gleich. Im ruhenden Modell stimmen Kräfte- und Momentenbilanz. |
| 02 · Ein Rad ohne Kontakt annehmen und die Stützfläche neu bestimmen. Die Projektion im Inneren, auf der Kante und außerhalb prüfen. | Am freien Rad wirkt keine Stützkraft. Statisch stabiler Fall, Kippgrenze und fehlendes Gleichgewicht sind unterscheidbar. |
| 03 · Eine allgemeine Kletterhöhe aus dem Raddurchmesser beurteilen. | Die Begründung benennt mindestens einen weiteren Einfluss wie Haftung oder Schwerpunktlage. |

**Vertiefung [KI-Ergänzung].** Vergleichen, wann bei gleicher Geometrie die Kippgrenze unverändert bleibt und wann vor dem Kippen bereits Rutschen einsetzt.

> [!question] Transferfrage für C01 und C02 [KI-Ergänzung]
>
> Welche Daten müsste das Team erhalten, um ein abgehobenes Rad von einem durchdrehenden Rad mit Bodenkontakt zu unterscheiden?

\newpage

# C03 Motoren und Antrieb

**Abschnitt I** · Empfohlene Vorstufe C02

**Wie kann Software ein Rad vor einem spitzen Stein schützen?** Beim Überfahren eines Felsens können die übrigen Räder das kletternde Rad gegen die Spitze drücken. Seit 2017 berücksichtigt die Traktionsregelung dazu die Bewegung des Fahrwerks und passt die Raddrehzahlen einzeln an (JPL 2017, Traktionsregelung und Prüfstand).

| C03-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Vom Motormoment über Übersetzung und Wirkungsgrad zum Radmoment gelangen. Die Einzelradregelung mit der seitenweisen Ansteuerung des GalaxyRVR vergleichen. |
| Naturwissenschaften | Umfangskraft, Geschwindigkeit und mechanische Leistung verknüpfen. Haftung, Schlupf und Einsinken als unterschiedliche Einflüsse des Bodens behandeln. |
| Langzeitbetrieb | Warum kann eine geringere Lastspitze am Rad die Gefahr örtlicher Schäden verringern? |

**C03-F · Ergebnis [KI-Ergänzung].** Antriebsschema und Leistungsbilanz mit Eingangsleistung, Verlusten und Radleistung. Radumfangsweg und unabhängig erfasste Bodenstrecke für festen und nachgiebigen Untergrund gegenüberstellen.

| C03-T · Prüfung [KI-Ergänzung] | C03-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Bei gleichem Radmoment und gleicher Raddrehzahl den Radius im idealisierten Modell verdoppeln. | Die Umfangsgeschwindigkeit verdoppelt sich, die Umfangskraft halbiert sich. Die mechanische Radleistung bleibt gleich. |
| 02 · Den Wirkungsgrad bei sonst gleichen Eingaben verändern. Die verfügbare Umfangskraft mit der Haftgrenze vergleichen. | Leistungsein- und -ausgang sowie Verluste sind konsistent. Die übertragbare Kraft ist durch den Bodenkontakt begrenzt. |
| 03 · Eine Wegabweichung und die im JPL-Versuch gemessene Entlastung auswerten. | Eine alternative Ursache der Wegabweichung ist benannt. Aus einer Lastminderung folgt keine bestimmte Verlängerung der Lebensdauer. |

**Vertiefung [KI-Ergänzung].** In Python die Empfindlichkeit der Wegschätzung gegenüber wirksamem Radradius und Schlupf getrennt untersuchen. Einen Vergleichspunkt vorab von Hand bestimmen.

\newpage

# C04 Energieversorgung

**Abschnitt II** · Empfohlene Vorstufen C01 und C03

**Warum benötigt Curiosity trotz eines Generators Akkus?** Der Radioisotopengenerator wandelt einen Teil der Zerfallswärme von Plutonium-238 in Strom um. Wärme wird auch zum Heizen genutzt. Akkus decken Lastspitzen. Die dünne Marsatmosphäre prägt den Temperaturverlauf (NASA/JPL 2012, S. 41, NASA 2026, Atmosphäre).

| C04-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Erzeugung, Speicher und Verbraucher für Fahrt, Messung, Funk und Ruhe in einem Tagesplan aufeinander abstimmen. |
| Naturwissenschaften | Radioaktiven Zerfall, Wärmefluss, elektrische Leistung und Energie unterscheiden. Wärmeleitung, Konvektion und Strahlung einordnen. |
| Langzeitbetrieb | Welche Beobachtung bleibt bei sinkender Generatorleistung noch möglich? |

**C04-F · Ergebnis [KI-Ergänzung].** Energieflussbild sowie Leistungs- und Ladekurve für einen Modellsol. Zeitintervalle, Anfangsladung, Kapazität, Verluste, Leistungsgrenze und geforderte Reserve vorgeben. Auslegungsdaten der Mission mit ihrem Bezugsjahr kennzeichnen.

| C04-T · Prüfung [KI-Ergänzung] | C04-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Einen Messvorgang in die Fahrt verlegen. Dauer und Leistung der Verbraucher beibehalten. | Spitzenleistung und Gesamtenergie sind getrennt bilanziert. Eine zeitliche Überlagerung ändert bei gleichen Einzelverbräuchen den Lastverlauf. |
| 02 · Die Generatorleistung verringern und eine Aktivität verschieben oder kürzen. | Der kleinste Ladestand und die verbleibende Reserve sind ausgewiesen. Eine Verletzung der Leistungsgrenze bleibt auch bei positiver Tagesbilanz erkennbar. |
| 03 · Die Wärmebilanz für unterschiedliche Umgebungsbedingungen vergleichen. | Die Erklärung berücksichtigt die dünne Atmosphäre. Genutzte Abwärme zählt nicht doppelt als elektrische Energie. |

**Vertiefung [KI-Ergänzung].** In Jupyter den Tagesplan für mehrere Leistungsannahmen vergleichen. Die Bandbreite der Ergebnisse als Modellrechnung ausweisen.

> [!question] Transferfrage für C03 und C04 [KI-Ergänzung]
>
> Kurzer Weg über spitze Steine oder längerer Weg auf ebenem Boden? Welche Daten braucht das Team, um Energiebedarf und Radverschleiß abzuwägen?

\newpage

# C05 Sensorik und Trägheitsmessung

**Abschnitt II** · Empfohlene Vorstufe C01 · Vorgesehenes Pilotmodul für Messtechnik

**Was verrät ein stehender Rover über einen Berg?** Forschende werteten über 700 Messungen der Navigationssensoren aus. Sie korrigierten Lage- und Temperatureinflüsse. Der Vergleich mit Schwerefeldmodellen und Mineraldaten spricht für poröse Schichten am Mount Sharp (JPL 2019a, Messverfahren).

| C05-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Beschleunigungssensor und Drehratensensor der Trägheitsmesseinheit (IMU) unterscheiden. Erklären, wann ein Neigungswert für die Fahrregelung zweifelhaft wird. |
| Naturwissenschaften | Die Achskomponenten des Sensorsignals im Stand mit der Neigung verknüpfen. Den Einfluss von Längsbeschleunigung und konstantem Nullpunktfehler trennen. |
| Langzeitbetrieb | Wie lässt sich eine veränderte Nulllage vor der nächsten Fahrt erkennen? |

**C05-F · Ergebnis [KI-Ergänzung].** Achsenskizze mit Vorzeichen und zwei Diagramme für Winkel und Sensorsignal über der Zeit. Die vorgegebenen Daten enthalten ruhende und beschleunigte Abschnitte mit unabhängiger Winkelreferenz, Zeitbasis und Messunsicherheit.

| C05-T · Prüfung [KI-Ergänzung] | C05-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Waagerechte Lage sowie gleich große positive und negative Neigungen prüfen. Einen konstanten Versatz hinzufügen. | Die idealen Längskomponenten wechseln das Vorzeichen. Der Versatz ist am Mittelwert des symmetrischen Wertepaares erkennbar. |
| 02 · Bei festem Winkel eine kurze Längsbeschleunigung einfügen. Vor, während und nach dem Impuls mit der Referenz vergleichen. | Der gestörte Zeitraum ist markiert. Die scheinbare Winkeländerung ist erklärt. Eine einzelne Beschleunigungsachse trennt Bewegung und Neigung nicht eindeutig. |
| 03 · Die Ruhemessung vor und nach dem Impuls vergleichen. Die Grenze des Modells begründen. | Die Abweichung von der Referenz ist mit der Toleranz verglichen. Aus der Neigungsmessung folgt keine Gesteinsdichte. |

**Vertiefung [KI-Ergänzung].** In Jupyter den Einfluss von Filterung und Zeitverzug auf den Impuls untersuchen. Für einen Ruhepunkt das Ergebnis mit der Handrechnung vergleichen.

\newpage

# C06 Kameras und Bildverarbeitung

**Abschnitt II** · Empfohlene Vorstufe C05

**Wie verlässlich ist die Farbe eines Steins im Kamerabild?** Die Mastkamera hat Spektralfilter und ein Kalibrierziel. Für das Rekordfoto kombinierte das Team Bilder zweier Kameras und passte die Farben an irdische Lichtverhältnisse an (NASA/JPL 2012, S. 12, JPL 2026a, Bildverarbeitung).

| C06-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Den Weg von der Aufnahme bis zum angezeigten Bild erklären. Belichtung, Weißabgleich und geometrische Lage der Kamera berücksichtigen. |
| Naturwissenschaften | Beleuchtung, Reflexion und spektrale Empfindlichkeit auseinanderhalten. Die Grenzen eines Farbvergleichs mit neutraler Referenz erklären. |
| Langzeitbetrieb | Wie bleiben Aufnahmen über längere Zeit vergleichbar, wenn Staub das Kalibrierziel verändert? |

**C06-F · Ergebnis [KI-Ergänzung].** NASA-Aufnahme mit Bildnachweis und eigene Skizze des Lichtwegs. Für die Rechnung zwei vergleichbare Aufnahmen mit angegebenen Kanalwerten, Referenzfläche und Bearbeitungsstand vorsehen. Fehlende Rohdaten durch gekennzeichnete Modelldaten ergänzen.

| C06-T · Prüfung [KI-Ergänzung] | C06-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Bei gleichem Motiv und gleicher Belichtung die Beleuchtung ändern. Die Kanalwerte mit und ohne Referenz vergleichen. | Die Auswertung lässt sich aus den abgedruckten Werten nachvollziehen. Der Einfluss des Lichts und eine alternative Erklärung sind benannt. |
| 02 · Die Referenz verdecken oder einen Farbkanal übersteuern. | Die betroffenen Werte sind als unzuverlässig markiert. Die Farbe allein trägt keine eindeutige Mineralbestimmung. |
| 03 · Lage des Gehäuses und Kamerawinkel bei zwei Aufnahmen vergleichen. | Die Deutung nennt die nötige Zuordnung von Kamera und Fahrzeug sowie eine verbleibende geometrische Unsicherheit. |

**Vertiefung [KI-Ergänzung].** Eine Bildserie in Python auswerten. Nur Messfelder mit gleicher räumlicher Zuordnung und dokumentierter Verarbeitung vergleichen.

> [!question] Transferfrage für C05 und C06 [KI-Ergänzung]
>
> Im Bild verläuft eine Gesteinsschicht schräg. Welche Kamera- und Lagedaten helfen zu prüfen, ob der Rover selbst geneigt stand?

\newpage

# C07 Navigation und Hindernisse

**Abschnitt III** · Empfohlene Vorstufen C02, C03 und C06

**Wie findet Curiosity einen Weg durch unbekanntes Gelände?** Stereobilder liefern räumliche Informationen über Hindernisse. Zur visuellen Odometrie vergleicht der Rover Geländemerkmale zwischen zwei Positionen. Auf gleichförmigem Boden können sogar die eigenen Spuren als Merkmale dienen (JPL 2013a, Wegwahl, JPL 2012b, PIA16112).

| C07-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Geländeerfassung, Wegschätzung und Routenwahl unterscheiden. Die Fläche berücksichtigen, die das Fahrzeug beim Drehen überstreicht. |
| Naturwissenschaften | Aus Basisabstand und Blickrichtungen eine Entfernung geometrisch bestimmen. Den Einfluss kleiner Winkelfehler bei fast parallelen Sichtstrahlen erklären. |
| Langzeitbetrieb | Wann ist ein zusätzlicher Beobachtungsstopp günstiger als eine Weiterfahrt mit unsicherer Position? |

**C07-F · Ergebnis [KI-Ergänzung].** Maßstäbliche Draufsicht mit Sichtstrahlen, Fahrzeugkontur, Kurvenbereich und verdeckten Flächen. Den Weg aus Bildmerkmalen mit einer zweiten, unabhängigen Wegangabe vergleichen. Für die Rechnung kalibrierte Beispielwerte mit Bezugssystem mitliefern.

| C07-T · Prüfung [KI-Ergänzung] | C07-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Zwei Entfernungen konstruieren und jeweils einen Blickwinkel um die angegebene Unsicherheit ändern. | Schnittpunkte und Größenordnung der Abweichung sind nachvollziehbar. Ungünstige Geometrie ist gekennzeichnet. |
| 02 · Eine breite, eine zu enge und eine teilweise verdeckte Durchfahrt anhand der gesamten Fahrspur beurteilen. | Die Entscheidung gilt für die vollständige Fahrzeugkontur einschließlich der vorgegebenen Reserve. Unbekannter Raum gilt im Lernmodell als gesperrt. |
| 03 · Ein zuvor verwendetes Bildmerkmal fällt weg. Die Wegangaben erneut bewerten. | Die Zuordnung der Merkmale ist geprüft. Bei unzureichenden Daten bleibt die Verschiebung offen. Ein neues Bild oder ein Halt ist begründet. |

**Vertiefung [KI-Ergänzung].** In Python den Zusammenhang zwischen Blickwinkel und Entfernungsfehler darstellen. Eine von Hand konstruierte Position als Referenz nutzen.

\newpage

# C08 Kommunikation und Telemetrie

**Abschnitt III** · Empfohlene Vorstufen C06 und C07

**Wann ist ein Bild für die nächste Entscheidung zu alt?** Curiosity nutzt Direktfunk und Relais über Marsorbiter (NASA/JPL 2012, S. 41–42). Für das lokale Dashboard gelten andere Planungsziele. In einem Lauf sollen mindestens 95 % der Bilder höchstens \qty{250}{\milli\second} alt sein. Ist das zuletzt bestätigte Bild mindestens \qty{400}{\milli\second} alt, soll die Kamera keine Erneuerung der Fahrfreigabe durchlassen (Unger 2026b, A-02 und Zeitgrenzen).

| C08-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Bildnummer, Aufnahme, Anzeige, Bestätigung und Entscheidung zuordnen. Zeitkritische Aufgaben zwischen Rover und Bodenstation aufteilen. |
| Naturwissenschaften | Laufzeit elektromagnetischer Wellen, Sendedauer, Warten und Verarbeitung unterscheiden. Ein Datenbudget für ein begrenztes Funkfenster prüfen. |
| Langzeitbetrieb | Welche Zustandsdaten haben Vorrang, wenn ein Funkfenster kürzer ausfällt? |

**C08-F · Ergebnis [KI-Ergänzung].** Getrennte Zeitdiagramme für eine Marsverbindung und das lokale Dashboard. Pro Bild die Zeitbasis, Unsicherheit und Verwendbarkeit samt Grund festhalten. Die lokalen Fristen gehören ausschließlich zum GalaxyRVR-Entwurf.

| C08-T · Prüfung [KI-Ergänzung] | C08-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Entfernung und Datenrate einzeln verdoppeln. Ein verkürztes Funkfenster mit gleicher Datenmenge bewerten. | Bei doppelter Entfernung verdoppelt sich die Laufzeit. Doppelte Datenrate halbiert die reine Sendedauer. Die Auswahl der übertragbaren Daten ist begründet. |
| 02 · Die Bildserie bewerten. Das Alter eines bestätigten Bildes knapp unter, genau an und über der Grenze sowie bei fehlendem Zeitbezug prüfen. | Serienziel und Einzelbildprüfung bleiben getrennt. Nur eine gesicherte obere Altersgrenze unter der Frist erfüllt die Altersbedingung. Gleichheit und unbekanntes Alter sperren die Erneuerung. |
| 03 · Bei laufender Telemetrie das Bild einfrieren. Eine Bestätigung ausfallen lassen. | Ein neuer Status macht das Bild nicht jünger. Ohne Bestätigung bleibt der Empfang ungewiss. |

**Vertiefung [KI-Ergänzung].** In Jupyter den Anteil rechtzeitiger Bilder und die längste Bildpause auswerten.

> [!question] Transferfrage für C07 und C08 [KI-Ergänzung]
>
> Eine Kante wird erst nach der letzten Übertragung sichtbar. Was muss der Rover vor Ort entscheiden und welche Daten braucht das Team auf der Erde?

\newpage

# C09 Autonomie und Regelung

**Abschnitt III** · Empfohlene Vorstufen C03, C05, C07 und C08

**Wie lässt sich nach einer Störung wieder sinnvoll arbeiten?** Nach speicherbedingten Neustarts wechselte das Team im März 2019 auf Curiositys zweiten Bordcomputer zurück. Zuvor waren dort fehlerhafte Speicherbereiche eingegrenzt worden (JPL 2019b, Aktualisierung vom 12. März). Die Gierratenregelung ist ein eigenes Vergleichsmodell des Lernprojekts (Unger 2026c, Fahrlogik).

| C09-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Routenplanung, Rückkopplung, Fehlerdiagnose und Schutzfunktion trennen. Redundanz und die Voraussetzungen für einen kontrollierten Wiederanlauf erklären. |
| Naturwissenschaften | Gierrate und Winkel unterscheiden. An einer Zeitreihe erklären, wie das Vorzeichen der Rückkopplung und die Verzögerung den Verlauf beeinflussen. |
| Langzeitbetrieb | Welche Diagnose erlaubt es, eine eingeschränkte Funktion wieder zu nutzen, ohne denselben Fehler zu wiederholen? |

**C09-F · Ergebnis [KI-Ergänzung].** Regelkreis mit Sollwert, Messwert, Störung und Stellgröße. Zusätzlich ein Zustandsdiagramm für Betrieb, Sperre, Diagnose und bewusste Wiederfreigabe. Die Schritte des realen Rechnerwechsels und das vereinfachte Modell getrennt ausweisen.

| C09-T · Prüfung [KI-Ergänzung] | C09-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Dieselbe Störung mit und ohne Korrektur vergleichen. Verzögerung und falsches Vorzeichen anschließend einzeln einführen. | Bei korrektem Vorzeichen wirkt die Stellgröße dem Fehler entgegen. Der verzögerte Eingriff und die verstärkende Fehlreaktion sind im Zeitverlauf unterscheidbar. |
| 02 · Eine Messung ausfallen und wiederkehren lassen. Den Freigabezustand zu jedem Schritt angeben. | Das Lernmodell fordert einen Stopp. Gültige Daten allein bewirken keine neue Fahrt. Eine Sperranforderung ist vom mechanischen Stillstand unterschieden. |
| 03 · Beim realen Rechnerwechsel Befund, Maßnahme und verbleibende Unsicherheit zuordnen. | Die Erklärung nennt den Nutzen des zweiten Rechners und eine Grenze der Redundanz. Sie unterstellt keine unbelegte Fehlerursache. |

**Vertiefung [KI-Ergänzung].** Für spätere Beispiele in C und C++ dieselbe Ereignisfolge mit festen Sollzuständen verwenden. Abweichungen vor einer Übertragung auf Hardware am Rechner klären.

\newpage

# C10 Roboterarm und Bohrtechnik

**Abschnitt IV** · Empfohlene Vorstufen C02 und C09 · Probenweg „John Klein“

**Wie gelangt Gestein vom Bohrloch ins Labor?** Am 8. Februar 2013 gewann Curiosity am Ziel „John Klein“ erstmals eine Bohrprobe. Das Bild zeigt auch ein flacheres Testloch. Erst nach einem späteren Defekt übernahm der Roboterarm den Vorschub. Das gelang 2018 bei „Duluth“. Die 49. erfolgreiche Bohrung „Nazca“ dokumentierte das Team 2026 (JPL 2013c, 2018, 2026b).

| C10-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Den Weg der Bohrspitze aus den Gelenkstellungen beschreiben. Stabilisierung, Drehung und Vorschub für das ursprüngliche und das geänderte Verfahren unterscheiden. |
| Naturwissenschaften | Kraft, senkrechten Hebelarm und Moment verknüpfen. Materialwiderstand, Verschleiß und die mögliche Vermischung von Proben beurteilen. |
| Langzeitbetrieb | Wie lässt sich eine ausgefallene Vorschubfunktion mit dem vorhandenen Arm übernehmen? |

**C10-F · Ergebnis [KI-Ergänzung].** Die Aufnahme PIA16726 mit einer eigenen Prinzipskizze verknüpfen. Probenziel, Sol, Testloch, Entnahmeloch, Gesteinspulver und Teilproben für C11 festhalten. Das geänderte Verfahren separat darstellen.

| C10-T · Prüfung [KI-Ergänzung] | C10-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Die beiden Löcher im Originalbild zuordnen und den Probenweg bis zu den Instrumenten verfolgen. | Die Probe ist „John Klein“, Sol 182. Das Testloch ist ausgeschlossen. „Duluth“ und „Nazca“ erscheinen nur als spätere Vergleichsfälle. |
| 02 · Den wirksamen Hebelarm bei gleicher Kraft variieren. Dann den Materialwiderstand ändern. | Die Momentenänderung folgt aus der Geometrie. Ein mechanischer Grenzfall und eine mögliche Verfälschung der Probe sind benannt. |
| 03 · Die Aufgaben des Arms vor und nach dem Defekt vergleichen. | Der veränderte Kraftfluss ist erkennbar. Die spätere Methode wird der Probe von 2013 nicht zugeschrieben. |

**Vertiefung [KI-Ergänzung].** Für zwei Gelenkstellungen eines zweigliedrigen Modellarms die Lage der Bohrspitze geometrisch bestimmen.

> [!question] Transferfrage für C09 und C10 [KI-Ergänzung]
>
> Der Bohrer kommt kaum voran. Welche Beobachtung hilft, einen höheren Gesteinswiderstand von einer blockierten Armbewegung zu unterscheiden?

\newpage

# C11 Wissenschaftliche Instrumente

**Abschnitt IV** · Empfohlene Vorstufe C10 · Vorgesehenes Pilotmodul für Geologie

**Was sagt die Probe „John Klein“ über früheres Wasser aus?** CheMin erfasste ein Röntgenbeugungsmuster des Bohrpulvers. Das Instrumentenpaket SAM untersuchte die Gase, die beim Erhitzen einer weiteren Teilprobe austraten. Die Kurven in der SAM-Grafik sind je Gas unterschiedlich skaliert (JPL 2013d, PIA16830, JPL 2013e, PIA16817).

| C11-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Vom Entnahmeloch über die Teilproben zu den Instrumenten gehen. Erklären, welche Messung der Rover für eine mineralogische oder chemische Frage bereitstellt. |
| Naturwissenschaften | Sedimentbildung, Transport und chemische Veränderung von Mineralen unterscheiden. Hinweise auf Wasser und frühere Bewohnbarkeit kritisch einordnen. |
| Langzeitbetrieb | Wie lässt sich ein Befund mit vorhandenen Messungen überprüfen, wenn eine neue Bohrung entfällt? |

**C11-F · Ergebnis [KI-Ergänzung].** Für „John Klein“ je einen CheMin- und SAM-Befund mit Probe, Messprinzip, Beobachtung, Deutung und Unsicherheit verbinden. Die beiden JPL-Darstellungen und eine beschriftete Auswertung getrennt zeigen. „Rocknest“ bleibt eine Vergleichsprobe.

| C11-T · Prüfung [KI-Ergänzung] | C11-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Im Beugungsbild die ausgewiesenen Mineralbefunde vergleichen. In der SAM-Grafik einen Temperaturbereich der Gasfreisetzung ablesen. | Beide Aussagen sind mit Instrument, Diagrammstelle und Ablesegrenze belegt. Aus den verschieden skalierten Kurvenhöhen wird kein Mengenverhältnis abgeleitet. |
| 02 · Entstehung von Tonmineralen vor Ort und Eintrag durch Wasser gegenüberstellen (JPL 2013b, 2013d). | Die Deutung nennt Beleg und Gegenhypothese. Hinweise auf lebensfreundliche Bedingungen lassen offen, ob dort Leben existierte. |
| 03 · Die Instrumentendaten durch ein Kamerabild ersetzen. | Eine bildlich prüfbare Aussage und eine verbleibende chemische oder mineralogische Frage sind getrennt. |

**Vertiefung [KI-Ergänzung].** Eine weitere Messung vorschlagen, die zwischen zwei Deutungen unterscheiden könnte. Vorab angeben, welche Beobachtung welche Deutung schwächen würde.

\newpage

# C12 Langzeitbetrieb und Verschleiß

**Abschnitt IV** · Abschluss des Lernwegs mit C03, C04 und C08 bis C11

**Welche Forschung ist trotz Verschleiß und Ausfall noch möglich?** Für das Rekordfoto änderte das Team die Armbewegungen, um die Bremsen zu schonen. Das Instrument RAD misst energiereiche Teilchen. Eine Strahlungsmessung allein belegt keine Ursache eines Defekts (JPL 2026a, Armbremsen, NASA/JPL 2012, S. 20).

| C12-E · Lernziele | Fachliche Anforderungen [KI-Ergänzung] |
|:---------------------|:----------------------------------------------------|
| Mobile Robotik | Zwei belegte technische Änderungen erklären und für einen Sol zwischen einer Aufnahme im Stand und der Fahrt zu einer neuen Bohrstelle entscheiden. |
| Naturwissenschaften | Energiereserve, mechanische Belastung und Strahlenexposition unterscheiden. Die Aussagekraft einer Beobachtung für die geologische Frage bewerten. |
| Langzeitbetrieb | Wie viel Erkenntnis ist noch möglich, wenn das Team den Arm schont und ein Sensor ausfällt? |

**C12-F · Ergebnis [KI-Ergänzung].** Zwei Tagespläne für dieselbe Frage zur Entstehung einer Gesteinsschicht. Zeit, Energie, Funkfenster, Fahrweg, Armbewegungen, Messqualität und Reserve vergleichen. Einen Plan wählen und die Entscheidung nach einem Ausfall überprüfen.

| C12-T · Prüfung [KI-Ergänzung] | C12-A · Kriterium [KI-Ergänzung] |
|:-----------------------------------|:-------------------------------------|
| 01 · Zwei Anpassungen aus der Missionsgeschichte anhand von Quellen erklären. | Je Fall sind ursprüngliches Problem, technische Änderung, beobachtete Wirkung und verbleibende Grenze belegt. |
| 02 · Energieangebot verringern und einen Antrieb als eingeschränkt markieren. Beide Pläne neu bilanzieren. | Zeit, nutzbare Energie, Leistungsgrenze, Verschleiß und Übertragung sind geprüft. Die Wahl begründet auch den Verzicht. Sind beide Pläne unzulässig, ist eine Beobachtung im Stand auf Machbarkeit geprüft. |
| 03 · Danach einen für den gewählten Plan relevanten Sensor ausfallen lassen. Die Entscheidung erneut treffen. | Der neue Plan weist aus, welcher Schritt entfällt oder ersetzt wird. Verbleibender Befund, Unsicherheit und offene Frage sind benannt. Bei fehlender Messgrundlage bleibt der Befund offen. |

**Vertiefung [KI-Ergänzung].** Die Annahme mit dem größten Einfluss auf die Entscheidung variieren und den Wechsel zwischen den Plänen begründen.

> [!question] Transferfrage für C11 und C12 [KI-Ergänzung]
>
> Welche Aussage über die Schicht bleibt mit der Mastkamera prüfbar, wenn der Arm geschont werden muss? Welche Frage erfordert eine Probe?

\newpage

# Was lässt sich am GalaxyRVR prüfen?

**Optionale Vertiefung.** Die Versuche MR-01 bis MR-10 und die Arbeitspakete (AP) stammen aus dem [Rover-Auftrag V0.2](Anforderungsauftrag-V0.2.md) (Unger 2026b, Versuchsplan). Die Pakete zeigen den frühesten Einstieg. Alle Fahrzeugabnahmen sind offen.

| Modul | Versuch und Paket | Vergleich und Grenze [KI-Ergänzung] |
|:------------|:--------------------|:----------------------------------------|
| C05, C07 | MR-01 · AP0 | Karton und Stoff bei gleichem Abstand vergleichen. Infrarot liefert hier einen Schaltzustand. |
| C09, C12 | MR-02 · AP1 | Sensorausfall und Wiederkehr betrachten. Ein Stoppbefehl belegt noch keinen Stillstand. |
| C02, C03 | MR-03 · AP4 | Wegschätzung auf zwei Böden mit einer unabhängigen Messung vergleichen. Die Abweichung allein belegt keinen Schlupf. |
| C03 | MR-04 · AP4 | Strecke, Zeit, Last und Spannung vergleichen. Der Stellwert allein verrät die Drehzahl nicht. |
| C07, C09 | MR-05 · AP4 | Stoppanforderung, Abschalten und Ende der Bewegung auf derselben Zeitachse markieren. |
| C05, C09 | MR-06 · AP4 | Seitlichen Versatz mit und ohne Korrektur der Gierrate vergleichen. |
| C04, C12 | MR-07 · AP6 | Strom und Spannung zeitgleich messen. Die Energie auf die gemessene Strecke beziehen. |
| C06, C08 | MR-08 · AP3 | Alter des Livebilds am iPhone, iPad oder Mac prüfen. Das lokale Netz bildet die Signallaufzeit zum Mars nicht ab. |
| C07, C09 | MR-09 · AP7 | Freie, blockierte und verdeckte Durchfahrt unterscheiden. Ein Frontabstand deckt die Kurve nur teilweise ab. |
| C06, C09 | MR-10 · AP8 und AP9 | Markiertes und unmarkiertes Ziel getrennt betrachten. Die Objektfolge ist eine eigene Anwendung des Lernprojekts. |

**Grenzen des Vergleichs.** Der GalaxyRVR erhält Stellwerte pro Seite. Die Wegschätzung nutzt Spannung und Zeit. Für die Neigung ist eine zusätzliche MPU6050 vorgesehen. C01 bleibt ein Systemvergleich. C10 und C11 arbeiten mit Missionsdaten (Unger 2026b, AP0, Unger 2026c, Fahrlogik).

**Betriebsgrenze.** Die Bestandsfirmware kann nach einem Neustart selbst anfahren (Unger 2026c, Neustart). Fahrzeugversuche erfordern die jeweiligen Prüfungen und eine eigene Freigabe im Rover-Projekt.

\newpage

# Lernkontrolle und Abnahme

**Zwei getrennte Urteile [KI-Ergänzung].** Die fachliche Prüfung des Hefts bewertet, ob der Auftrag erfüllt ist. Die Lernkontrolle bewertet die Leistung eines Lernenden. Ein bestandener Lernnachweis ersetzt keine Prüfung des Fahrzeugs.

| Teil der Lernkontrolle | Wann der Nachweis gelingt [KI-Ergänzung] |
|:--------------------|:----------------------------------------------------|
| Verständnis | Der Lernende erklärt die technische Entscheidung und das naturwissenschaftliche Prinzip am selben Missionsbeleg. |
| Rechnung | Mit den gegebenen Daten sind Zwischenschritte, Einheit und Größenordnung nachvollziehbar. Bei Diagrammen sind Achsen und Ablesegrenzen berücksichtigt. |
| Fehleranalyse | Der Lernende erkennt die Wirkung eines geänderten oder ungültigen Werts und begründet die Grenze seiner Aussage. |
| Transfer | Der Lernende entscheidet in einem veränderten Fall, begründet eine Alternative und benennt die Grenze des Vergleichs mit dem GalaxyRVR. |

**Bewertungsmaßstab [KI-Ergänzung].** Bei Zahlenwerten müssen Referenz, Rundung und begründete Toleranz vor der Prüfung feststehen. Eine qualitative Deutung erfordert einen auffindbaren Befund, eine nachvollziehbare Schlussfolgerung, eine Gegenhypothese und eine verbleibende Unsicherheit. Mehrere fachlich tragfähige Antworten sind zulässig.

**Prüfprotokoll [KI-Ergänzung].** Pro Prüfzeile Modul, Kennung, Fall, Eingabe, Soll, Ist, Beleg, Datum und Urteil erfassen. Beide Fachziele sind erforderlich. Ein rechnerisch richtiges Ergebnis gleicht eine unbelegte wissenschaftliche Behauptung nicht aus.

| Status | Regel [KI-Ergänzung] |
|:----------------|:------------------------------------------------------|
| Offen | Ein erforderlicher Nachweis fehlt und es liegt kein belegter Verstoß vor. |
| Nicht bestanden | Mindestens ein gefordertes Kriterium ist nachweislich verletzt. |
| Bestanden | Beide Lernziele, die Langzeitfrage, das Ergebnis und alle Prüfzeilen sind belegt. Die vier Teile der Lernkontrolle sind erfüllt. |

**Abschluss [KI-Ergänzung].** Alle zwölf Module und die Entscheidung aus C12 bilden den Lernnachweis. Die sechs Transferfragen müssen auch im Einzeleinstieg mit den jeweils bereitgestellten Angaben bearbeitbar sein. Optionale Software- und Fahrzeugversuche bleiben außerhalb dieses Urteils.

\newpage

# Vier Konventionen und Lieferumfang

**Projektregeln.** Für alle Hefte gelten die vier Leitfäden in Ausgabe 3 (Unger 2026d). Die Regeln für Programmbeispiele greifen erst bei deren gesonderter Beauftragung.

| Konvention | Nachweis [KI-Ergänzung] |
|:-------------------------|:-----------------------------------------------|
| [Software und Standards](../konventionen/Fahrzeugtechnik-Robotik-Software-und-Standards.md) | Lernziel, Ergebnis, Prüfung und Kriterium über die Modulkennung in beide Richtungen zuordnen. Fremde Übungsgrenzen nicht übernehmen. |
| [Namenskonventionen](../konventionen/namenskonventionen_fahrzeugtechnik_robotik.md) | Formelzeichen, SI-Einheit, Messstelle, Zeitbezug und Achsen erklären. `measured_distance_m` und `estimated_distance_m` auseinanderhalten. |
| [Kommentarregeln](../konventionen/kommentar_konventionen_fahrzeugtechnik_robotik.md) | Annahmen und Modellgrenzen am Beispiel nennen. Gültigkeit und Fehlerreaktion an der Schnittstelle festhalten. In C++ Doxygen am Header, in Python Docstrings verwenden. |
| [Lokale Tests und Git](../konventionen/Python-C-Cpp-lokal-testen-mit-Git.md) | Erwartungswerte unabhängig ermitteln. Grundfall, Grenze und Ausfall vergleichen. Nach Änderungen erneut prüfen. Werkzeuge, Git-Stand und Abweichungen protokollieren. |

**Späterer Lieferumfang** (Codex 2026b, Fragen 10 bis 12)

1. **Zwölf Modulhefte.** Jedes Heft enthält die acht Lernschritte, alle Eingangsdaten, einen Missionsbeleg und mindestens eine eigene technische SVG-Grafik.
2. **Gesamtlehrheft.** Alle Module mit Einführung, Grundlagen, NASA-Aufnahmen und getrenntem Lösungsteil. Jede Musterlösung nennt Aufgabe, Bewertungskriterien und typische Fehler.
3. **Lernübersicht.** Alle vier Abschnitte mit zwölf Modulen, Einstieg und Abschluss auf genau einer DIN-A4-Seite im Hochformat.
4. **Versuchs- und Messheft.** Pro Modul ein Protokoll. Die zehn optionalen MR-Versuche sind durch ihre Kennungen mit dem Rover-Auftrag verknüpft.

**Prüfung der Unterlagen [KI-Ergänzung].** Inhalte der Einzel- und Gesamtausgabe abgleichen. Jeweils Markdown und PDF nach `schreiben_md_pdf` prüfen. Bildkennung, Urheber, Bearbeitungen, Quelle und Abrufdatum ausweisen. Autor-Jahr-Belege mit dem Verzeichnis abgleichen. KI-Ergänzungen direkt markieren. Interne Ziele, relative Pfade, Formeln, Tabellen und Seitenwechsel kontrollieren. Alle Ergebnisse bleiben bis zur gesonderten Abnahme offen.

\newpage

# Quellen

\renewcommand{\UrlFont}{\normalfont\fontsize{8.5}{10.5}\selectfont}

Codex (2026a). *Curiosity – Vom Mars zur mobilen Robotik.* Anforderungsauftrag V0.1 vom 30.12.2026, GPT-6, OpenAI. Lernmethodik, Modulplan und sechs offene Entscheidungen.

Codex (2026b). *Kritische Prüfung des Anforderungsauftrags V0.1 für den Lernweg Curiosity.* Projektgespräch vom 30.12.2026, GPT-6, OpenAI. Zwölf Empfehlungen, Modulergänzungen, vier Lernabschnitte und Aufwandsplanung.

JPL (2012a). *Curiosity Has Landed.* Jet Propulsion Laboratory, 06.08.2012. [Video und Protokoll der Landung](https://www.jpl.nasa.gov/videos/curiosity-has-landed/), abgerufen am 30.12.2026.

JPL (2012b). *Curiosity Tracks Its Tracks.* Jet Propulsion Laboratory, 29.08.2012. [Visuelle Odometrie, PIA16112](https://www.jpl.nasa.gov/images/pia16112-curiosity-tracks-its-tracks/), abgerufen am 30.12.2026.

JPL (2013a). *NASA’s Mars Curiosity Debuts Autonomous Navigation.* Jet Propulsion Laboratory, 27.08.2013. [Stereobilder und Wegwahl](https://www.jpl.nasa.gov/news/nasas-mars-curiosity-debuts-autonomous-navigation/), abgerufen am 30.12.2026.

JPL (2013b). *NASA Rover Finds Conditions Once Suited for Ancient Life on Mars.* Jet Propulsion Laboratory, 12.03.2013. [Yellowknife Bay](https://www.jpl.nasa.gov/news/nasa-rover-finds-conditions-once-suited-for-ancient-life-on-mars/), abgerufen am 30.12.2026.

JPL (2013c). *Curiosity’s First Sample Drilling.* Jet Propulsion Laboratory, 09.02.2013. [Entnahmeloch und Testloch, PIA16726](https://www.jpl.nasa.gov/images/pia16726-curiositys-first-sample-drilling/), abgerufen am 30.12.2026.

JPL (2013d). *Minerals at ‘Rocknest’ and ‘John Klein’.* Jet Propulsion Laboratory, 12.03.2013. [Beugungsbilder von CheMin, PIA16830](https://www.jpl.nasa.gov/images/pia16830-minerals-at-rocknest-and-john-klein/), abgerufen am 30.12.2026.

JPL (2013e). *Major Volatiles Released from the Fourth ‘John Klein’ Portion.* Jet Propulsion Laboratory, 08.04.2013. [Gasanalyse von SAM, PIA16817](https://www.jpl.nasa.gov/images/pia16817-major-volatiles-released-from-the-fourth-john-klein-portion/), abgerufen am 30.12.2026.

JPL (2017). *An Algorithm Helps Protect Mars Curiosity’s Wheels.* Jet Propulsion Laboratory, 29.06.2017. [Radlast und Bodenkontakt](https://www.jpl.nasa.gov/news/an-algorithm-helps-protect-mars-curiositys-wheels/), abgerufen am 30.12.2026.

JPL (2018). *Curiosity Successfully Drills “Duluth”.* Jet Propulsion Laboratory, 23.05.2018. [Bild und Erläuterung PIA22326](https://www.jpl.nasa.gov/images/pia22326-curiosity-successfully-drills-duluth/), abgerufen am 30.12.2026.

\newpage

JPL (2019a). *“Mars Buggy” Curiosity Measures a Mountain’s Gravity.* Jet Propulsion Laboratory, 31.01.2019. [Gravimetrie am Mount Sharp](https://www.jpl.nasa.gov/news/mars-buggy-curiosity-measures-a-mountains-gravity/), abgerufen am 30.12.2026.

JPL (2019b). *Curiosity Resumes Operations After Switching Computers.* Jet Propulsion Laboratory, 22.02.2019, Aktualisierung vom 12.03.2019. [Speicherfehler und Rechnerwechsel](https://www.jpl.nasa.gov/news/curiosity-resumes-operations-after-switching-computers/), abgerufen am 30.12.2026.

JPL (2026a). *NASA’s Curiosity Mars Rover Becomes Longest-Operating Surface Mission.* Jet Propulsion Laboratory, 23.12.2026. [Betriebsrekord und Kameraführung](https://www.jpl.nasa.gov/news/nasas-curiosity-mars-rover-becomes-longest-operating-surface-mission/), abgerufen am 30.12.2026.

JPL (2026b). *NASA’s Mars Rovers Close Out Year of Records, New Science.* Jet Propulsion Laboratory, 08.12.2026. [Jahresbilanz und Bohrung „Nazca“](https://www.jpl.nasa.gov/news/nasas-mars-rovers-close-out-year-of-records-new-science/), abgerufen am 30.12.2026.

NASA (2026). *Mars: Facts.* NASA Science, Stand 28.12.2026, Abschnitt „Atmosphere“. [Atmosphäre und Temperaturen](https://science.nasa.gov/mars/facts/), abgerufen am 30.12.2026.

NASA/JPL (2012). *Mars Science Laboratory Landing.* Press Kit, Juli 2012. [Technische Missionsbeschreibung](https://www.jpl.nasa.gov/news/press_kits/MSLLanding.pdf), S. 7, 12, 20, 38 und 41–42. Abgerufen am 30.12.2026.

Unger, J. (2026a). *Auftrag für den Lernweg Curiosity.* Projektgespräch vom 30.12.2026. Übernahme aller zwölf Empfehlungen in eine getrennte Planungsfassung V0.2. Die Umsetzung bleibt offen.

Unger, J. (2026b). *Mars-Rover · Anforderungsauftrag V0.2.* 30.12.2026, Git-Stand `04864b1`. AP0 bis AP10, Versuchsplan MR-01 bis MR-10.

Unger, J. (2026c). *Mars-Rover · Entwicklerinfo.* 30.12.2026, Git-Stand `04864b1`. [Softwarestand und Datenfluss](Entwicklerinfo.md), Kapitel 1 und 2.

Unger, J. (2026d). *Vier Konventionen für Fahrzeugtechnik und Robotik.* Ausgabe 3, 28.12.2026. Git-Stand `46c5580` von `schreiben_md_pdf`. [Schreibregeln und gemeinsame Vorlage](https://github.com/unger-robotics/schreiben_md_pdf/tree/46c5580ef1f998968b8119c840de1b566661b634), abgerufen am 30.12.2026.
