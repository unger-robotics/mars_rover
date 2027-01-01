# KI-Planung für Roboterarm, Mars-Rover und AMR

**Kurzfassung der Gesamtübersicht V0.2 vom 31.12.2026** · [Arbeitsplan dieses Projekts](Arbeitsplan-KI-GalaxyRVR.md) · [Prüfprotokoll](#pruefprotokoll)

Woran erkennt man, ob ein Vorschlag der KI zum gewünschten Ergebnis geführt hat? Beim Roboterarm zählt die Lage des Kegels nach dem Greifen. Beim Rover lässt sich eine Auswertung an den ursprünglichen Messzeilen prüfen. Beim AMR muss die tatsächliche Position unabhängig von der Zielmeldung des Navigationssystems bestimmt werden.

## Drei Aufgaben im Vergleich

| Frage | Roboterarm | Mars-Rover | AMR |
|---|---|---|---|
| `spec` · Was ist festgelegt? | Farbregeln, erreichbare Zonen und Plätze | Sensor, Material, Einheit und Referenzabstand | Karte, zulässige Wegpunkte und Zeitgrenzen |
| `status` · Was ist der aktuelle Stand? | Sperre, Schritt und letzte Sollstellung | Laufkennung und offene Zeilen des Messblatts | Aktiver Auftrag, Befehlsquelle und Alter der Rückmeldung |
| `observe` · Was wurde beobachtet? | Kamerabild, Kegelfarbe, Ort und Verdeckung | Echostatus, Pulsdauer, Abstand oder Infrarotpegel | Position, Ausrichtung, Laserscan und Hindernisse zum Entscheidungszeitpunkt |
| `act` · Was darf die KI vorschlagen? | Kegel und Zielzone zur lokalen Prüfung | Eine Auswertung, etwa Karton gegen Stoff bei 150 mm | Am Mac ein Ziel, Warten oder Abbruch für das Protokoll |
| `finish` · Was endet? | Die Sortierplanung | Die Auswertung im angegebenen Umfang | Die Beurteilung einer aufgezeichneten oder künstlichen Szene |
| **Unabhängige Kontrolle** | Vorherbild, frisches Nachbild und bei Bedarf zweite Ansicht | Originalzeilen nach festen Regeln nachrechnen | Nav2-Meldung, interne Positionsprüfung und externe Messung getrennt bewerten |

## Erste Prüffälle

Für jedes Projekt vorab einen Erfolg, einen Fehler und einen Fall mit fehlendem Nachweis festlegen. Dazu gehören die erlaubten Eingaben, die zulässige Entscheidung und eine unabhängige Referenz.

1. **Roboterarm.** Vorher- und Nachbild derselben Szene vergleichen. Zielwahl, Transport und aufrechten Stand des Kegels getrennt beurteilen.
2. **Mars-Rover.** Bei MR-01 eine gültige Abstandsmessung, ein fehlendes Echo und eine ausstehende Beobachtung auswerten. Nur gültige Abstände gehen in den Median ein.
3. **AMR.** Die vier Wegpunkte von IT-05 mit künstlichen Ergebnissen prüfen. Die Zielmeldung von Nav2, die interne Positionsprüfung und die Außenmessung erhalten getrennte Urteile.

Die Projekte können unabhängig voneinander bearbeitet werden. Die Pläne erteilen keine Freigabe für Messungen, Bewegungen oder Fahrten.

<a name="pruefprotokoll"></a>

## Gemeinsames Prüfprotokoll

Für jede Prüffrage ein eigenes Urteil festhalten. Ein Fallblatt verbindet die folgenden Angaben über die Fall- und Laufkennung mit den unveränderten Originaldaten. Die drei Projekte behalten ihre eigenen Messblätter.

| Angabe | Was ins Fallblatt gehört |
|---|---|
| Kennung und Prüfebene | Projekt, Prüffrage, Fall, Lauf und Schritt. Offline-Auswertung, Simulation, Prüfstand, reale Standprobe oder Fahrt angeben. |
| Softwareversion | Git-Stand und lokale Änderungen der verwendeten Software. Je nach Fall auch Modell, Konfiguration oder tatsächlich eingesetzte Firmware angeben. |
| Datenquelle und Datenstand | Originaldatei mit Zeile, Bildnummer oder Ziel-ID, Stand der Referenz und Herkunft der Daten (gemessen, aufgezeichnet oder künstlich erzeugt). |
| Zeitstempel | Beobachtung, Entscheidung und Wirkung mit Uhr oder Zeitbasis zuordnen. Fehlende Zeiten als „unbekannt“ markieren. Die Auswertungszeit ersetzt keine Aufnahmezeit. |
| Soll und Referenz | Vorab zulässige Entscheidung, unabhängige Referenz, Grenzwerte mit Einheit und erwartetes Urteil festlegen. |
| Vorschlag und Wirkung | Vorschlag, Freigabe oder Ablehnung, tatsächliche Ausführung und beobachtete Wirkung getrennt erfassen. Bei reiner Offline-Auswertung die reale Bewegung als „nicht untersucht“ kennzeichnen. |
| Messunsicherheit | Für Messgrößen Wert, Einheit und Ermittlung der Unsicherheit angeben. Fehlende Angaben als „unbekannt“ markieren. Bei einer reinen Logikprüfung ohne Messgröße gilt „entfällt“. |
| Beleg und Urteil | Belegstelle, Ergebnis je Prüffrage, erste belegte Abweichung und offene Nachweise angeben. Vermutete Ursachen gesondert kennzeichnen. |

Der Planer sieht nur die zum Entscheidungszeitpunkt verfügbaren Eingaben. Das erwartete Prüfurteil, die unabhängige Kontrollmessung und spätere Beobachtungen bleiben ihm verborgen. Wenn ein notwendiger Beleg fehlt, bleibt die betroffene Frage offen. Ein bereits belegter Fehler bleibt sichtbar.

### Drei Beispiele für getrennte Urteile

| Beispiel | Urteil für die geprüfte Frage | Was offen bleibt |
|---|---|---|
| Der Arm meldet Abschluss, derselbe Kegel steht noch am Start. | **Verfehlt.** Der Kegel hat das Ziel nicht erreicht. | Der Ablauf muss zeigen, an welchem Schritt die Umsetzung scheiterte. |
| Der Rover meldet kein Echo. Die Auswertung zählt einen Ausfall und lässt die Messfelder leer. | **Bestanden.** Diese Zeile ist korrekt ausgewertet. | Der Abstand bleibt unbekannt. Für den Materialvergleich fehlen weitere Versuche. |
| Nav2 meldet Erfolg. Bei vollständiger Viererfolge beträgt der interne Positionsfehler an WP1 4 cm. Die Außenmessung fehlt. | **IT-05 verfehlt.** Die Grenze von 3 cm ist überschritten. | **Außenposition offen.** Die unabhängige Messung fehlt. Läge nur die Meldung für WP1 vor, wäre auch die Viererfolge unvollständig. |

**Vergleichsregel.** Prüffragen und Protokollstruktur lassen sich übertragen. Die Erfolgsquoten bleiben je Projekt getrennt, weil eine Umsetzung, eine Messzeile und eine Zielanfahrt unterschiedliche Einheiten sind.
