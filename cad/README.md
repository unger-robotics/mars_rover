# Mars-Rover · Wie das Fahrwerk Hindernisse ausgleicht

[Simulation starten](https://www.messlabor.cloud/mars-rover-simulation.html) · [Blender-Film ansehen](https://www.messlabor.cloud/assets/mars-rover-film.mp4) · [Drei A3-Blätter](Mars-Rover-Zeichnung-A3.pdf) · [Zum Projekt](../README.md)

[![Am linken Hindernis neigt sich die Schwinge stärker als das Chassis. Die Pfeile stellen Radlasten dar.](../docs/images/mars-rover-blender.jpg)](https://www.messlabor.cloud/mars-rover-simulation.html)

Bei einem einseitigen Hindernis dreht sich die linke Schwinge um etwa **8,4°**. Das Chassis neigt sich nur um **4,1°**. Was ändert sich, wenn beide Vorderräder gleichzeitig ansteigen?

Das Modell ist eine **unabhängige Lernstudie zum SunFounder GalaxyRVR** mit sechs Rädern. Fahrzeugmaße, Masse und Werkstoff sind am realen Bausatz noch zu prüfen. Alle angegebenen Kräfte, Spannungen und Bewegungen sind Rechenergebnisse. Die Studie hat keine Fertigungsfreigabe.

## In drei Minuten ausprobieren

1. Starte die [Fahrt](https://www.messlabor.cloud/mars-rover-simulation.html) mit 1,41 kg. Ziehe am Modell, bis beide Seiten sichtbar sind. Die ersten beiden Hindernisse liegen links und rechts, das dritte reicht über die gesamte Breite. Alle drei sind 25 mm hoch.
2. Klicke ins Neigungsdiagramm oder stelle den Fahrweg auf **684 mm**. Vergleiche die sechs Balken. Das rechte Mittelrad trägt hier mit rund **1,86 N** die kleinste Last auf der Strecke.
3. Verändere die Masse und beobachte Radlasten und Winkel. Das starre Fahrwerk folgt der Geometrie der Bahn. Die Gewichtskraft ändert sich mit der Masse. Das Tempo verändert in dieser Rechnung nur die Wiedergabegeschwindigkeit.
4. Vergleiche die beiden einseitigen Hindernisse mit dem letzten. Der Ausgleichsbalken vermittelt zwischen linker und rechter Schwinge. Steigen beide Seiten gemeinsam, erreicht die Chassisneigung rund **8,3°**.

Die Webfassung braucht JavaScript und WebGL 2. Die [Offline-Datei](Simulation/Mars-Rover-Simulation.html?raw=true) nach dem Herunterladen im Browser öffnen. Der [Film](Blender/Mars-Rover-Film.mp4?raw=true) zeigt die Bewegung in 14 Sekunden auch ohne WebGL.

## Aufbau und Dateien

| Frage | Datei |
|---|---|
| Wie sind die Maße und Gelenke verknüpft? | [Parametrisches FreeCAD-Modell](Mars-Rover.FCStd?raw=true) mit Tabellen, Zeichnung und zwei FEM-Ergebnissen |
| Wie übernehme ich die Geometrie in ein anderes CAD-System? | [STEP](Mars-Rover.step?raw=true) mit 482 Volumenkörpern einschließlich Einzelheiten der Reifen |
| Wo finde ich Zusammenbau und Lochlagen? | [A3-Zeichnung](Mars-Rover-Zeichnung-A3.pdf) mit Zusammenbau 1:2, Schwingen und Chassis 1:1 |
| Was wurde berechnet? | [FEM und Zeichnungsmaße](FEM/Ergebnis.json) · [Vergleich der Netzweiten](FEM/Netzstudie.json) |
| Wie entsteht der Film? | [Blender-Szene](Blender/Mars-Rover.blend?raw=true) · [Animation](Quellen/rover_animation.py) · [Kinematik](Quellen/rover_kinematik.py) |
| Wie lassen sich Ergebnisse prüfen? | [Quellen](Quellen/) · [Dateistand](stand.json) · [Prüfbericht](Test/Pruefbericht.json) · [Testskript](Quellen/rover_test.py) |

Der **Rocker** verbindet die zentrale Drehachse mit dem Hinterrad und dem Gelenk zum **Bogie**. Dieser kürzere Hebel trägt Vorder- und Mittelrad. Der Querbalken verbindet die beiden Seiten. Die Winkel im Diagramm beziehen sich auf die Fahrt auf ebener Strecke. Das Deck ist dabei schon um 4° nach vorn angehoben.

## Maße und Grenzen

Die Fahrbahn liegt bei z = 0, die Längsmitte bei y = 0. Die x-Achse zeigt in Fahrtrichtung, y nach links. Bei x = 0 liegt die Rocker-Achse. In FreeCAD enthalten die Tabellen `Masse`, `Lage`, `Loecher` und `Oeffnungen` Eingaben, Berechnungen und Lochlagen.

| Größe | Wert im Lernmodell |
|---|---:|
| Achsabstände vorn–Mitte und Mitte–hinten | 114,5 und 114,2 mm |
| Spur vorn und in der Mitte, hinten | 220,6 und 209,6 mm |
| Nennmaße Länge × Breite × Höhe | 303,7 × 257,6 × 181,6 mm |
| Ausdehnung der detaillierten Geometrie in FreeCAD und STEP | 303,7 × 257,1 × 181,6 mm |
| Höhe der Rocker-Achse und der Deckmitte | 91,9 und 111,2 mm |
| Bodenfreiheit am Heck | 63,6 mm |

Blatt 1 verwendet die Nennbreite der Reifen von 37 mm. Die äußeren Profilkanten liegen im detaillierten Modell pro Seite rund 0,25 mm weiter innen. Das erklärt den Breitenunterschied. Die Maße in Klammern sind Hilfsmaße.

**Abweichungen vom Bausatz.** Die Lernvariante hat eigene Übergangsbögen und Rundungen an den Schwingen, eine kürzere Nase am Rocker sowie eine anders abgekantete Deckfläche mit sechs runden Öffnungen je Seite. Der Zeichnungsrahmen wurde für diese Studie erstellt. Das Modell enthält keine Herstellerbeschriftung. Originalunterlagen und Werkstattfotos bleiben lokal.

**Am Fahrzeug zu prüfen.** Vorrang haben Blechdicke (1,5 mm), Radspalt (6 mm), fahrbereite Masse und die Legierung. Die 1,41 kg stammen aus einer Versandgewichtsangabe. Beim Abstand der Motorschrauben stehen 17,30 mm aus der Motorskizze den etwa 17,49 mm aus dem Lochbild gegenüber. Eingestellt sind 17,5 mm. Kabel, Biegeradien, Schraubenschäfte und die innere Elektronik sind vereinfacht oder fehlen.

## Was gerechnet ist

Die Finite-Elemente-Rechnung (FEM) betrachtet den linken Rocker. Mit dem dreifachen Modellgewicht als angenommenem Lastfall wirken 11,44 N am Bogie-Gelenk und 9,31 N am Hinterrad. Eine kreisförmige Klemmstelle mit 7 mm Durchmesser fixiert die Rocker-Achse. Das Modell verwendet Aluminium mit E = 70 GPa und ν = 0,34. Die angenommene Dehngrenze von 80 MPa ist am Fahrzeug ungeprüft.

| Rechengröße bei 1,5 mm Blech | Last in Radmitte | Last in Blechebene |
|---|---:|---:|
| Größte Vergleichsspannung außerhalb der Klemmzonen | 102,82 MPa | 15,59 MPa |
| Höchster Knotenwert einschließlich Klemmzonen | 108,04 MPa | 15,59 MPa |
| Hub am Bogie-Gelenk | 4,691 mm | 0,044 mm |
| Verdrehung am Bogie-Gelenk | 5,414° | 0,051° |
| 80 MPa geteilt durch den Wert außerhalb der Klemmzonen | 0,78 | 5,13 |

Der seitliche Hebelarm der Radkraft verdreht das Blech. Für den Vergleich hält die Auswertung mindestens eine Blechdicke Abstand zum Rand der Klemmstellen. Im ersten Lastfall liegt die errechnete Spannung über der angenommenen Dehngrenze. Das linear-elastische Modell kann eine bleibende Verformung nicht beziffern. Aus der Rechnung folgt keine zulässige Last für den echten Rover.

Die [Netzstudie](FEM/Netzstudie.json) verwendet quadratische Tetraeder und Netzweiten von 1 bis 3 mm. Bei Last in Radmitte liegen die Werte außerhalb der Klemmstellen zwischen 102,42 und 109,44 MPa. In Armmitte ergeben sich bei 1,5 mm Netzweite 87,26 MPa aus der FEM und 87,70 MPa aus der vereinfachten Stabrechnung.

Die Fahrsimulation berechnet Radstellungen und statische Radlasten an jeder Position. Sie vernachlässigt Schlupf, Beschleunigung, Seitenkräfte und die elastische Verformung. Ob das Fahrzeug das Hindernis mit eigener Motorkraft überwindet, bleibt offen.

## Modell ändern und prüfen

Die Ausgangsdatei ist `Mars-Rover.FCStd`. Die Skripte wurden auf macOS mit FreeCAD 26.3 einschließlich Gmsh und CalculiX, Blender, Python 3.13, Node.js, qpdf, Zstandard und FFmpeg geprüft. Die Programme `qpdf`, `zstd` und `node` müssen erreichbar sein. Bei abweichenden Installationsorten setzt du `FREECAD_BIN` auf das Verzeichnis mit `freecad` und `freecadcmd` sowie `BLENDER_BIN` und `FFMPEG_BIN` auf die jeweiligen Programme.

Öffne eine Kopie in FreeCAD. Ändere in der Tabelle `Masse` den Wert von `blech` in Spalte B auf `=2 mm`, speichere und schließe die Datei. Wechsle im Repository in den Ordner der Skripte.

```bash
cd cad/Quellen
python3 bauen.py stand
python3 bauen.py
python3 bauen.py stand
python3 rover_test.py kinematik
```

`bauen.py` aktualisiert zuerst Modell, Zeichnung, STEP und Dreiecksnetze. Danach folgen Netzstudie, Film und Simulation. Einzelne Schritte heißen `modell`, `fem`, `film` und `simulation`. Der Befehl `neu` erzeugt ein Ausgangsmodell nur bei fehlender FCStd-Datei. Wer Skizzen oder Skripte ändert, sollte die Ausgaben vollständig erneuern. Die Standprüfung vergleicht Parameter und Prüfsummen, erkennt aber nicht jede manuelle Geometrieänderung.

`python3 rover_test.py` legt eine Testkopie an, prüft 22 Parameter einzeln und leitet die Variante mit 2,0 mm Blech neu ab. Die [Protokolldatei](Test/Pruefbericht.json) dokumentiert die Ergebnisse. Bei seitlich versetzter Last sinkt die Vergleichsspannung außerhalb der Klemmzonen auf 58,96 MPa und der Hub auf 2,104 mm. Beim erneuten Vernetzen variierte die Spannung im Vergleichslauf um 0,01 MPa. In sieben geprüften Stellungen gab es keine erfasste Durchdringung über 0,5 mm³. Die Profilstollen sind in diesem Test ausgenommen. Die Bewegungsprüfung umfasst 1.301 Positionen und vergleicht Python und JavaScript an 131 Stellen. Die Oberfläche zeigt die Fahrt bis 1.255 mm.

## Herkunft und Lizenz

- [SunFounder, GalaxyRVR, Montageübersicht Z0112V11](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/assemble_video.html). Lochlagen und Anschlussmaße wurden aus den technischen Angaben angenähert. Eigene Fotos vom 30.12.2026 dienten zum Abgleich der Einbaulage anhand bekannter Bohrungen und Kanten.
- [CNX Software, Test des GalaxyRVR](https://www.cnx-software.com/2024/01/29/sunfounder-galaxyrvr-review-arduino-programmable-mars-rover-robot/) für die Nennmaße der Räder. Weitere Quellen und Annahmen stehen in Spalte C der FreeCAD-Tabelle.
- Tipler und Mosca, [Physik](https://doi.org/10.1007/978-3-662-67936-4), 9. Auflage, 2024, S. 323. Friedrich und Müller, [Werkstoffe und Bauweisen in der Fahrzeugtechnik](https://doi.org/10.1007/978-3-662-65269-5), 2024, S. 82.
- KI-gestützte Modellierung und Dokumentation mit Claude und Codex. Version vom 30.12.2026. [MIT-Lizenz und Abgrenzung der Beiträge](LICENSE.md) · [Three.js-Lizenz](Quellen/Vorlagen/three-LICENSE.txt).
