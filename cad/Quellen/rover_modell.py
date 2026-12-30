"""Baut die unabhängige Mars-Rover-Lernstudie mit Anschlussmaßen des SunFounder GalaxyRVR.

Dieses Modul legt Tabellen, Bauteile und Hilfskörper an. FEM, Zeichnung und Netzausgabe stehen in
rover_fem.py, rover_zeichnung.py und rover_netze.py und lesen nur dieses Modell.

Bezüge
  A  Fahrbahn, z = 0                   alle Höhen
  B  Längsmittelebene, y = 0           alle seitlichen Lagen, y nach links
  C  Rocker-Achse, x = 0               alle Längslagen, x in Fahrtrichtung
Lochlagen im Chassis zählen ab Chassismitte, die Rocker-Kontur ab ihrer Drehachse.

Die Tabelle „Masse“ enthält jedes Hauptmaß genau einmal, „Lage“ nur Formeln daraus, „Loecher“ und „Oeffnungen“ das
Bohrbild der Deckfläche. Hüllmaße kleiner Zukaufteile (Stecker, Kamera, Schrauben) stehen direkt am Körper.
Maße in mm, Kräfte in N.
"""
import hashlib
import json
import os
import re

import FreeCAD as App
import Part

V = App.Vector
NAME = "Mars-Rover"
BLATT = "Näherungsmaß aus Z0112V11"
ENTWURF = "Eigene Lernvariante, frei gewählt"
FOTO = "Montageblatt, Gesamtansicht A, ± 3 mm"
FOTOS = "Eigene Aufnahmen"                         # vom 30.12.2026, Messverfahren siehe README
MOTOR = "Maße der TT-Motorskizze"
MASSE = [
    # Kürzel, Wert oder Formel, Einheit, Herkunft, Bedeutung
    ("rad_d", "75", "mm", "Testbericht CNX Software 2024", "Raddurchmesser"),
    ("rad_b", "37", "mm", "Testbericht CNX Software 2024", "Radbreite"),
    ("felge_d", "43", "mm", BLATT + ", Ansicht des Rades", "Felge, Durchmesser"),
    ("rad_luft", "6", "mm", FOTO, "Getriebe bis Radinnenseite"),
    ("blech", "1.5", "mm", BLATT, "Blechdicke aller Aluminiumteile"),
    ("bohrung", "3.2", "mm", BLATT, "Durchgangsloch M3"),
    ("arm_b", "16", "mm", BLATT, "Breite der Arme von Rocker und Bogie"),
    ("lochabstand", "17.5", "mm", BLATT + "; Motorskizze 17,30", "Abstand der zwei Motorschrauben"),
    ("welle_a", "20.6", "mm", MOTOR, "Radachse bis Mitte der Motorschrauben"),
    # Rocker (Platte D), Ursprung in der Drehachse, u zum Bogie-Gelenk
    ("arm_v", "80.5", "mm", BLATT, "Rocker: Drehachse bis Bogie-Gelenk"),
    ("motor_u", "69.65", "mm", BLATT, "Rocker: Drehachse bis Motorschrauben, längs"),
    ("motor_w", "59.85", "mm", BLATT, "Rocker: Drehachse bis Motorschrauben, quer"),
    ("motor_w0", "12.8", "deg", BLATT, "Rocker: Neigung der Motorschrauben"),
    ("koppel_u", "4", "mm", BLATT, "Rocker: oberes Loch, längs"),
    ("koppel_w", "13.2", "mm", BLATT, "Rocker: oberes Loch, quer"),
    ("bogen_u1", "17", "mm", ENTWURF, "Rocker: Beginn des Übergangsbogens"),
    ("bogen_r1", "45", "mm", ENTWURF, "Rocker: Übergangsbogen"),
    ("bogen_u2", "36", "mm", ENTWURF, "Rocker: Mitte des großen Bogens, längs"),
    ("bogen_r2", "77", "mm", ENTWURF, "Rocker: großer Bogen, innen"),
    ("kehle_r", "8", "mm", ENTWURF, "Rocker: Kehlen am oberen Auge"),
    ("innen_r", "4", "mm", ENTWURF, "Innenradien an den Motorarmen"),
    ("nase", "14", "mm", ENTWURF, "Rocker: Nase vor dem Bogie-Gelenk"),
    # Bogie (Platte F), zwei gleiche Arme im rechten Winkel
    ("bogie_arm", "41.5", "mm", BLATT, "Bogie: Gelenk bis Knick"),
    ("bogie_loch", "10.1", "mm", BLATT, "Bogie: Knick bis erste Motorschraube"),
    # Chassis (Platte A)
    ("chassis_l", "181", "mm", BLATT, "Chassis, Länge"),
    ("chassis_b", "94", "mm", BLATT, "Chassis, Breite"),
    ("oben_l", "144", "mm", ENTWURF, "Chassis, Deckfläche zwischen den Knicken"),
    ("schraeg_h", "9.7", "mm", BLATT, "Chassis, Höhe der Schrägen vorn und hinten"),
    ("front_h", "41.4", "mm", BLATT, "Chassis, Höhe von Front und Heck"),
    ("seite_h", "29.3", "mm", BLATT, "Chassis, Höhe der Seitenbleche"),
    ("seite_l", "170", "mm", BLATT, "Chassis, Länge der Seitenbleche"),
    ("fase", "6", "mm", ENTWURF, "Chassis, Fase unten an Front und Heck"),
    ("achse_x", "13.6", "mm", BLATT, "Chassismitte liegt so weit vor der Rocker-Achse"),
    ("achse_t", "18.4", "mm", BLATT, "Deckfläche bis Rocker-Achse"),
    ("us_abstand", "25.8", "mm", BLATT + "; HC-SR04", "Abstand der Ultraschallöffnungen"),
    ("us_d", "18.1", "mm", BLATT, "Durchmesser der Ultraschallöffnungen"),
    ("us_t", "29.5", "mm", BLATT, "Deckfläche bis Mitte Ultraschall"),
    # seitlicher Aufbau
    ("halter_a", "12", "mm", BLATT, "Halter B: Chassis bis Anlagefläche"),
    ("halter_h", "15.5", "mm", BLATT, "Halter B, Höhe"),
    ("halter_steg", "21", "mm", BLATT, "Halter B, Stegbreite"),
    ("halter_loch", "32", "mm", BLATT, "Halter B, Schraubenabstand"),
    ("scheibe", "1", "mm", "angenommen, messen", "Scheiben zwischen Halter B und Rocker"),
    ("bogie_luft", "4", "mm", "Montageblatt Schritt 10, geschätzt", "Kunststoffscheiben zwischen Rocker und Bogie"),
    ("balken_l", "138.7", "mm", BLATT, "Ausgleichsbalken E, Lochabstand außen"),
    ("balken_x", "25", "mm", BLATT, "Ausgleichsbalken E, Drehpunkt vor Chassismitte"),
    ("balken_luft", "1.5", "mm", FOTOS + ", ± 0,7 mm", "Deckfläche bis Ausgleichsbalken"),
    ("nick", "4", "deg", FOTOS + ", ± 0,3°", "Chassis im Stand: Nase höher als Heck"),
    # Motor
    ("getriebe_v", "11.18", "mm", MOTOR, "Radachse bis Getriebeende"),
    ("getriebe_l", "36.9", "mm", MOTOR, "Getriebe, Länge (11,18 + 25,72)"),
    ("getriebe_b", "22.3", "mm", MOTOR, "Getriebe, Breite"),
    ("getriebe_h", "18.8", "mm", MOTOR, "Getriebe, Dicke"),
    ("motor_l", "70", "mm", MOTOR, "Motor, Gesamtlänge mit Lasche"),
    ("lasche", "16.4", "mm", MOTOR + ", 34,20 − 20,6 + Rand", "Radachse bis Ende der Lasche"),
    ("motor_d", "20", "mm", MOTOR + ", abgegriffen", "Motorgehäuse, Durchmesser"),
    ("welle_d", "5.4", "mm", "übliche Bauform TT-Motor", "Abtriebswelle"),
    # Aufbauten
    ("panel_l", "170", "mm", "docs/hardware/18650-Batteriepack-Solarpanel.md", "Solarpanel, Kantenlänge"),
    ("panel_h", "3", "mm", "angenommen, messen", "Solarpanel, Dicke"),
    ("panel_x", "20", "mm", FOTOS + ", ± 5 mm", "Mitte Solarpanel hinter Chassismitte"),
    ("saeule_h", "60", "mm", "Montageblatt: 2 × M3×30 je Säule", "Säulen unter dem Solarpanel"),
    ("saeule_x", "64", "mm", BLATT, "Säulenabstand längs"),
    ("saeule_y", "74", "mm", BLATT, "Säulenabstand quer"),
    ("bolzen_h", "8", "mm", "Montageblatt: M3×8+6", "Abstandsbolzen unter Platinen"),
    ("ir_w", "28", "deg", FOTOS + ", ± 2°", "Infrarotmodule, nach außen gedreht"),
    ("acryl_l", "175.6", "mm", BLATT, "Bodenplatte aus Acryl, Länge ohne Rastzunge"),
    ("acryl_b", "93.2", "mm", BLATT, "Bodenplatte aus Acryl, Breite"),
    ("acryl_h", "2.5", "mm", "angenommen, messen", "Bodenplatte aus Acryl, Dicke"),
    ("acryl_t", "28", "mm", "Montageblatt Schritt 18: M3×28", "Bolzen zwischen Deckfläche und Bodenplatte"),
    ("r3_l", "68.6", "mm", "docs/hardware/SunFounder R3 Board.md", "R3-Platine, Länge"),
    ("r3_b", "53.4", "mm", "docs/hardware/SunFounder R3 Board.md", "R3-Platine, Breite"),
    ("akku_l", "70", "mm", "2 × 18650 mit Hülle, geschätzt", "Akkupack, Länge quer im Rover"),
    ("akku_b", "38", "mm", "2 × 18650 mit Hülle, geschätzt", "Akkupack, Breite"),
    ("akku_h", "20", "mm", "2 × 18650 mit Hülle, geschätzt", "Akkupack, Dicke"),
    # Last und Werkstoff
    ("masse_ges", "1.41", "kg", "Händler: Versandgewicht, obere Grenze", "Gesamtmasse für FEM und Simulation"),
    ("lastfaktor", "3", "", "gewählt für Stöße", "Vielfaches der Gewichtskraft in der FEM"),
    ("e_modul", "70000", "MPa", "Tipler & Mosca 2024, S. 323", "E-Modul Aluminium"),
    ("nu", "0.34", "", "Tipler & Mosca 2024, S. 323", "Querdehnzahl Aluminium"),
    ("streck", "80", "MPa", "angenommen: EN AW-5754 weich", "Dehngrenze; Legierung unbekannt"),
    ("klemm_d", "7", "mm", "ISO 7089 M3", "Klemmfläche unter Kopf und Scheibe"),
    ("netz", "1.5", "mm", "gewählt, siehe Netzstudie", "größte Kantenlänge der FEM-Elemente"),
    # Hilfskörper
    ("stein_h", "25", "mm", "gewählt", "Hindernis, Höhe über der Fahrbahn"),
    ("stein_r", "40", "mm", "gewählt", "Hindernis, Radius"),
    ("stein_x1", "360", "mm", "gewählt", "Hindernis 1, nur linke Räder"),
    ("stein_x2", "700", "mm", "gewählt", "Hindernis 2, nur rechte Räder"),
    ("stein_x3", "1050", "mm", "gewählt", "Hindernis 3, beide Seiten"),
    ("pfeil_je_n", "12", "mm", "gewählt, nur Anzeige", "Länge des Kraftpfeils je 1 N"),
]
EINHEIT = {z[0]: z[2] for z in MASSE}

# Zwischenwerte als Formeln. Reihenfolge zählt: Jede Zeile darf Kürzel aus den Zeilen davor nutzen.
LAGE = [
    ("halbbasis", "((bogie_arm + welle_a) + (bogie_loch + lochabstand / 2)) / sqrt(2)", "Bogie-Gelenk bis Radachse, längs"),
    ("gelenk_h", "((bogie_arm + welle_a) - (bogie_loch + lochabstand / 2)) / sqrt(2)", "Bogie-Gelenk über den Radachsen"),
    ("rad_u", "-motor_u - welle_a * sin(motor_w0)", "Rocker: Hinterradachse, längs"),
    ("rad_w", "-motor_w - welle_a * cos(motor_w0)", "Rocker: Hinterradachse, quer"),
    ("neig_a", "atan2(arm_v - rad_u; rad_w)", "Hilfswinkel"),
    ("neig_c", "acos(-gelenk_h / sqrt(pow(rad_w; 2) + pow(arm_v - rad_u; 2)))", "Hilfswinkel"),
    ("neigung", "neig_a - neig_c", "Neigung des Rockers auf ebener Fahrbahn"),
    ("x_gelenk", "arm_v * cos(neigung)", "Bogie-Gelenk vor der Rocker-Achse"),
    ("dz_gelenk", "-arm_v * sin(neigung)", "Bogie-Gelenk über der Rocker-Achse"),
    ("x_vorn", "x_gelenk + halbbasis", "Radachse vorn"),
    ("x_mitte", "x_gelenk - halbbasis", "Radachse Mitte"),
    ("x_hinten", "rad_u * cos(neigung) + rad_w * sin(neigung)", "Radachse hinten"),
    ("z_achse", "rad_d / 2", "Radachsen über der Fahrbahn"),
    ("z_dreh", "z_achse + gelenk_h - dz_gelenk", "Rocker-Achse über der Fahrbahn"),
    ("z_gelenk", "z_dreh + dz_gelenk", "Bogie-Gelenk über der Fahrbahn"),
    ("x_deck", "achse_x * cos(nick) - achse_t * sin(nick)", "Mitte der Deckfläche vor der Rocker-Achse"),
    ("z_deck", "z_dreh + achse_x * sin(nick) + achse_t * cos(nick)", "Mitte der Deckfläche über der Fahrbahn"),
    ("y_halter", "chassis_b / 2 + halter_a", "Anlagefläche Halter B"),
    ("y_rocker", "y_halter + scheibe", "Rocker, Innenseite"),
    ("y_bogie", "y_rocker + blech + bogie_luft", "Bogie, Innenseite"),
    ("y_rad_h", "y_rocker + blech + getriebe_h + rad_luft + rad_b / 2", "Radmitte hinten"),
    ("y_rad_v", "y_bogie + blech + getriebe_h + rad_luft + rad_b / 2", "Radmitte vorn und Mitte"),
    ("x_koppel", "koppel_w * sin(neigung) - koppel_u * cos(neigung)", "Koppelpunkt am Rocker, längs"),
    ("z_koppel", "z_dreh + koppel_w * cos(neigung) + koppel_u * sin(neigung)", "Koppelpunkt am Rocker, Höhe"),
    ("x_balken", "x_deck + balken_x * cos(nick) - balken_luft * sin(nick)", "Drehpunkt des Ausgleichsbalkens, längs"),
    ("z_balken", "z_deck + balken_x * sin(nick) + balken_luft * cos(nick)", "Drehpunkt des Ausgleichsbalkens, Höhe der Unterseite"),
    ("panel_t", "saeule_h + 2 * blech + panel_h", "Solarpanel, Oberseite über der Deckfläche"),
    ("x_oben", "x_deck + (panel_l / 2 - panel_x) * cos(nick) - panel_t * sin(nick)", "Vorderkante Solarpanel, höchster Punkt, längs"),
    ("z_oben", "z_deck + (panel_l / 2 - panel_x) * sin(nick) + panel_t * cos(nick)", "Vorderkante Solarpanel, höchster Punkt, Höhe"),
    ("x_heck", "x_deck - chassis_l / 2 * cos(nick) + front_h * sin(nick)", "Unterkante Heck, tiefster Punkt, längs"),
    ("z_heck", "z_deck - chassis_l / 2 * sin(nick) - front_h * cos(nick)", "Unterkante Heck, tiefster Punkt, Höhe"),
    ("schraege", "(chassis_l - oben_l) / 2", "Chassis, Länge der Schrägen"),
    ("knick", "atan(schraeg_h / schraege)", "Chassis, Knickwinkel der Schrägen"),
    ("k_laenge", "(x_balken - x_koppel) * cos(nick) + (z_balken - z_koppel) * sin(nick)", "Koppel C: Lochabstand längs"),
    ("k_hoehe", "(z_balken - z_koppel) * cos(nick) - (x_balken - x_koppel) * sin(nick) - 0.5 mm - blech", "Koppel C: Platte über dem Koppelpunkt"),
    ("k_breite", "balken_l / 2 - y_rocker - blech", "Koppel C: Loch bis Rocker-Außenseite"),
    ("gewicht", "masse_ges * 9.81 m / s^2", "Gewichtskraft des Rovers"),
    ("last_bogie", "lastfaktor * gewicht / 2 * -x_hinten / (x_gelenk - x_hinten)", "FEM-Last am Bogie-Gelenk"),
    ("last_rad", "lastfaktor * gewicht / 2 * x_gelenk / (x_gelenk - x_hinten)", "FEM-Last am Hinterrad"),
]

LOECHER = [
    # Name, x ab Chassismitte nach vorn, y nach links, Durchmesser: Deckfläche, aus dem Montageblatt gelesen
    ("R3_1", "-4.9", "8.9", "bohrung"), ("R3_2", "-5.1", "-19", "bohrung"), ("R3_3", "-55.6", "24.1", "bohrung"), ("R3_4", "-57.3", "-24.1", "bohrung"),
    ("IR_L", "63.2", "39.6", "3 mm"), ("IR_R", "63.2", "-39.6", "3 mm"), ("Bolzen_L", "54.9", "37.9", "3 mm"), ("Bolzen_R", "54.9", "-37.9", "3 mm"),
    ("Kamera_1", "65.2", "10.9", "2.9 mm"), ("Kamera_2", "65.2", "-17.9", "2.9 mm"), ("Balken", "<<Masse>>.balken_x / 1 mm", "0", "3 mm"),
    ("Saeule_VL", "-3", "<<Masse>>.saeule_y / 2 mm", "3 mm"), ("Saeule_VR", "-3", "-<<Masse>>.saeule_y / 2 mm", "3 mm"),
    ("Saeule_HL", "-3 - <<Masse>>.saeule_x / 1 mm", "<<Masse>>.saeule_y / 2 mm", "3 mm"), ("Saeule_HR", "-3 - <<Masse>>.saeule_x / 1 mm", "-<<Masse>>.saeule_y / 2 mm", "3 mm"),
]
OEFFNUNGEN = [
    # Name, x ab Chassismitte, y nach links, Länge in x, Breite in y: rechteckig, Eckradien weggelassen
    ("Kabel_1", 8, 0, 10, 20), ("Kabel_2", -60, 0, 10, 20), ("Klett_L", -35, 37, 33, 3), ("Klett_R", -35, -37, 33, 3),
    ("IR_L1", 63.2, 29.5, 3, 15), ("IR_L2", 50.6, 29.5, 3, 15), ("IR_R1", 63.2, -29.5, 3, 15), ("IR_R2", 50.6, -29.5, 3, 15),
]

FARBEN = {
    "alu": "#C9CDD1", "stahl": "#8F959B", "gummi": "#1B1C1E", "felge": "#24262A", "getriebe": "#EFEDE6", "motor_klar": "#D9D3BE", "platine": "#1F5C99",
    "platine_sw": "#1A1F24", "stecker": "#ECECE6", "akku": "#1F6FB5", "panel": "#15181D", "zelle": "#1B2A4A", "schwarz": "#17181B", "kunststoff": "#DDE3E6", "acryl": "#C5D8DF",
    "boden": "#B4623A", "stein": "#8A4B31", "pfeil": "#0E9AA7",
}
# Massen: Blechteile aus Volumen mal Dichte, Kaufteile als feste Werte in g
ALU_DICHTE = 2.7e-3                                   # g/mm³, Friedrich & Müller 2024, S. 82
KAUFTEILE = {"Motor": 28.5, "Rad": 45.0, "R3": 25.0, "Shield": 35.0, "Akku": 105.0, "Panel": 130.0, "Kamera": 35.0, "Ultraschall": 9.0, "IR": 6.0, "Saeulen": 20.0,
             "GY521": 3.0, "Acryl": 48.0, "RGB": 4.0}

_alias = re.compile(r"(?<![.\w>])(" + "|".join(sorted([z[0] for z in MASSE] + [z[0] for z in LAGE], key=len, reverse=True)) + r")\b(?!\()")
_lage = {z[0] for z in LAGE}


def a(ausdruck, in_lage=False):
    """Ersetzt Kürzel durch den vollen Bezug, z. B. blech -> <<Masse>>.blech."""
    return _alias.sub(lambda m: m[1] if in_lage and m[1] in _lage else f"<<{'Lage' if m[1] in _lage else 'Masse'}>>.{m[1]}", ausdruck)


def mass(doc, name):
    """Liefert den Wert eines Kürzels als Zahl in mm, Grad, N, MPa, kg oder ohne Einheit."""
    w = getattr(doc.Lage if name in _lage else doc.Masse, name)
    if not hasattr(w, "getValueAs"):
        return float(w)
    e = EINHEIT.get(name) or ("N" if name in ("gewicht", "last_bogie", "last_rad") else "deg" if name in ("neig_a", "neig_c", "neigung", "knick") else "mm")
    return float(w.getValueAs(e))


# ------------------------------------------------------------------ Tabellen
def tabellen(doc):
    t = doc.addObject("Spreadsheet::Sheet", "Masse")
    for s, wort in zip("ABCD", ["Kürzel", "Wert", "Herkunft", "Bedeutung"]):
        t.set(f"{s}1", wort)
        t.setStyle(f"{s}1", "bold")
    for n, (kurz, wert, einheit, herkunft, bedeutung) in enumerate(MASSE, 2):
        t.set(f"A{n}", kurz)
        t.set(f"B{n}", f"={wert} {einheit}".strip())
        t.setAlias(f"B{n}", kurz)
        t.set(f"C{n}", herkunft)
        t.set(f"D{n}", bedeutung)
    for s, w in (("A", 90), ("B", 90), ("C", 300), ("D", 330)):
        t.setColumnWidth(s, w)
    doc.recompute()
    la = doc.addObject("Spreadsheet::Sheet", "Lage")
    for s, wort in zip("ABC", ["Kürzel", "Wert (Formel)", "Bedeutung"]):
        la.set(f"{s}1", wort)
        la.setStyle(f"{s}1", "bold")
    for n, (kurz, formel, text) in enumerate(LAGE, 2):
        la.set(f"A{n}", kurz)
        la.setAlias(f"B{n}", kurz)
        la.set(f"B{n}", "=" + a(formel, True))
        la.set(f"C{n}", text)
    lo = doc.addObject("Spreadsheet::Sheet", "Loecher")
    lo.Label = "Loecher"
    for s, wort in zip("ABCD", ["Loch", "x ab Chassismitte in mm", "y in mm", "Durchmesser"]):
        lo.set(f"{s}1", wort)
        lo.setStyle(f"{s}1", "bold")
    for n, (kurz, x, y, d) in enumerate(LOECHER, 2):
        lo.set(f"A{n}", kurz)
        for s, rest, wert in (("B", "x", f"({x}) * 1 mm"), ("C", "y", f"({y}) * 1 mm"), ("D", "d", a(d))):
            lo.setAlias(f"{s}{n}", f"{kurz}_{rest}")
            lo.set(f"{s}{n}", "=" + wert)
    oe = doc.addObject("Spreadsheet::Sheet", "Oeffnungen")
    for s, wort in zip("ABCDE", ["Öffnung", "x ab Chassismitte in mm", "y in mm", "Länge", "Breite"]):
        oe.set(f"{s}1", wort)
        oe.setStyle(f"{s}1", "bold")
    for n, (kurz, *werte) in enumerate(OEFFNUNGEN, 2):
        oe.set(f"A{n}", kurz)
        for s, rest, wert in zip("BCDE", "xylb", werte):
            oe.setAlias(f"{s}{n}", f"{kurz}_{rest}")
            oe.set(f"{s}{n}", f"={wert} mm")
    doc.recompute()
    for tab in (t, la, lo, oe):
        if "Invalid" in tab.State:
            raise ValueError(f"Tabelle {tab.Name} ist fehlerhaft")


# ------------------------------------------------------------------ Bausteine
PFADE = {"x": "Placement.Base.x", "y": "Placement.Base.y", "z": "Placement.Base.z", "winkel": "Placement.Rotation.Angle"}


def setz(o, **werte):
    """Setzt Eigenschaften als Ausdruck. x, y, z meinen die Lage, winkel die Drehung um die gesetzte Achse."""
    for k, w in werte.items():
        if isinstance(w, str):
            o.setExpression(PFADE.get(k, k), a(w))
        else:
            setattr(o, k, w)
    return o


def drehachse(o, x, y, z, grad=30):
    """Legt die Drehachse fest, damit ein Ausdruck nur noch den Winkel ändern muss."""
    o.Placement = App.Placement(o.Placement.Base, App.Rotation(V(x, y, z), grad))
    return o


class Bau:
    """Sammelt die Objekte einer Gruppe und erzeugt Grundkörper mit Ausdrücken."""

    def __init__(self, doc, gruppe, label):
        self.doc = doc
        self.g = doc.getObject(gruppe) or doc.addObject("App::DocumentObjectGroup", gruppe)
        self.g.Label = label

    def neu(self, typ, name, **werte):
        o = self.doc.addObject(typ, name)
        self.g.addObject(o)
        return setz(o, **werte)

    def quader(self, name, lx, ly, lz, x="0 mm", y="0 mm", z="0 mm"):
        """Quader, in x und y mittig auf (x, y), Unterseite bei z."""
        return self.neu("Part::Box", name, Length=lx, Width=ly, Height=lz, x=f"{x} - ({lx}) / 2", y=f"{y} - ({ly}) / 2", z=z)

    def zylinder(self, name, d, h, x="0 mm", y="0 mm", z="0 mm", achse="z"):
        """Zylinder; achse „y“ beginnt bei y und läuft nach +y, „x“ entsprechend."""
        o = self.neu("Part::Cylinder", name)
        if achse != "z":
            o.Placement.Rotation = App.Rotation(V(1, 0, 0), -90) if achse == "y" else App.Rotation(V(0, 1, 0), 90)
        return setz(o, Radius=f"({d}) / 2", Height=h, x=x, y=y, z=z)

    def vereinigung(self, name, teile, glatt=True):
        o = self.neu("Part::MultiFuse", name)
        o.Shapes, o.Refine = teile, glatt
        return o

    def verbund(self, name, teile):
        o = self.neu("Part::Compound", name)
        o.Links = teile
        return o

    def schnitt(self, name, basis, werkzeug):
        o = self.neu("Part::Cut", name)
        o.Base, o.Tool = basis, werkzeug
        return o

    def spiegel(self, name, basis):
        """Spiegelbild an der Längsmittelebene."""
        o = self.neu("Part::Mirroring", name)
        o.Source, o.Normal, o.Base = basis, V(0, 1, 0), V(0, 0, 0)
        return o

    def austragung(self, name, skizze, dicke, richtung):
        o = self.neu("Part::Extrusion", name)
        o.Base, o.DirMode, o.Dir, o.Solid = skizze, "Custom", V(*richtung), True
        return setz(o, LengthFwd=dicke)


# ------------------------------------------------------------------ Skizzen
class Skizze:
    """Hilfe für voll bestimmte Skizzen aus Strecken und Bögen. Ebene „xz“ oder „yz“ oder „xy“."""

    def __init__(self, b, name, ebene):
        import Sketcher
        self.S = Sketcher
        self.s = b.neu("Sketcher::SketchObject", name)
        self.s.Placement.Rotation = {"xy": App.Rotation(), "xz": App.Rotation(V(1, 0, 0), 90), "yz": App.Rotation(V(1, 1, 1), 120)}[ebene]

    def strecke(self, p, q):
        return self.s.addGeometry(Part.LineSegment(V(*p, 0), V(*q, 0)), False)

    def bogen(self, m, r, von, bis):
        """Bogen gegen den Uhrzeigersinn, Winkel in Grad."""
        from math import radians
        return self.s.addGeometry(Part.ArcOfCircle(Part.Circle(V(*m, 0), V(0, 0, 1), r), radians(von), radians(bis)), False)

    def zwang(self, art, *werte):
        return self.s.addConstraint(self.S.Constraint(art, *werte))

    def mass(self, name, art, *werte, formel):
        n = self.zwang(art, *werte)
        self.s.renameConstraint(n, name)
        self.s.setExpression("Constraints." + name, a(formel))

    def fertig(self):
        self.s.solve()
        self.s.recompute()
        frei = getattr(self.s, "DoF", None)
        if self.s.solve() != 0 or not self.s.FullyConstrained:
            raise ValueError(f"{self.s.Name} ist nicht voll bestimmt (Freiheitsgrade {frei})")
        return self.s


def vieleck(b, name, ebene, punkte):
    """Skizze aus Strecken; jeder Punkt hat zwei Ausdrücke. Jeder Eckpunkt ist einzeln ab Ursprung bemaßt."""
    sk = Skizze(b, name, ebene)
    d = b.doc
    werte = []
    for x, y in punkte:                               # Zahlenwerte für die Anfangslage aus den Ausdrücken
        werte.append(tuple(float(getattr(d.Masse.evalExpression(a(w)), "Value", d.Masse.evalExpression(a(w)))) for w in (x, y)))
    n = len(punkte)
    nr = [sk.strecke(werte[i], werte[(i + 1) % n]) for i in range(n)]
    for i in range(n):
        sk.zwang("Coincident", nr[i], 2, nr[(i + 1) % n], 1)
    for i, ((x, y), (wx, wy)) in enumerate(zip(punkte, werte)):
        for k, art, formel, w in (("x", "DistanceX", x, wx), ("y", "DistanceY", y, wy)):
            if abs(w) < 1e-9:
                sk.zwang("PointOnObject", nr[i], 1, -2 if k == "x" else -1)
            else:
                sk.mass(f"P{i + 1}{k}", art, -1, 1, nr[i], 1, w, formel=formel)
    return sk.fertig()


def skizze_rocker(b):
    """Umriss des Rockers in seinem eigenen Rahmen: Ursprung Drehachse, x zum Bogie-Gelenk, y nach oben."""
    from math import cos, radians, sin
    m = {k: mass(b.doc, k) for k in ("arm_v", "arm_b", "motor_u", "motor_w", "motor_w0", "lochabstand", "koppel_u", "koppel_w", "bogen_u1", "bogen_r1", "bogen_u2", "bogen_r2", "kehle_r", "innen_r", "nase")}
    h = m["arm_b"] / 2
    sk = Skizze(b, "Skizze_Rocker", "xz")
    ux, uy = -cos(radians(m["motor_w0"])), sin(radians(m["motor_w0"]))            # Richtung der Motorschrauben nach außen
    fern = (-m["motor_u"] + ux * m["lochabstand"] / 2, -m["motor_w"] + uy * m["lochabstand"] / 2)
    nx, ny = -uy, ux                                                             # quer dazu, nach unten
    m1 = (m["bogen_u1"], -h - m["bogen_r1"])
    dx = m["bogen_u2"] - m1[0]
    m2 = (m["bogen_u2"], m1[1] - ((m["bogen_r2"] - m["bogen_r1"]) ** 2 - dx ** 2) ** 0.5)
    unten = sk.strecke((m["arm_v"], -h), (m["bogen_u1"], -h))
    b1 = sk.bogen(m1, m["bogen_r1"], 90, 131.5)
    b2 = sk.bogen(m2, m["bogen_r2"], 131.5, 170)
    ecke = sk.bogen((-51.1, -63.9), h, 257, 350)
    pu = sk.strecke((-52.9, -71.7), (fern[0] + nx * h, fern[1] + ny * h))
    ende = sk.bogen(fern, h, 77.2, 257.2)
    po = sk.strecke((fern[0] - nx * h, fern[1] - ny * h), (-60, -53.8))
    kehl = sk.bogen((-59, -50.7), m["innen_r"], 257, 342)
    b3 = sk.bogen(m2, m["bogen_r2"] + 2 * h, 122.6, 163)
    k1 = sk.bogen((-21.5, 8.9), m["kehle_r"], 302, 374)
    auge = sk.bogen((-m["koppel_u"], m["koppel_w"]), h, 15, 194)
    k2 = sk.bogen((13.2, 18), m["kehle_r"], 195, 270)
    oben = sk.strecke((13.2, h), (m["arm_v"] + m["nase"], h))
    n1 = sk.strecke((m["arm_v"] + m["nase"], h), (m["arm_v"] + m["nase"], 0))
    n2 = sk.strecke((m["arm_v"] + m["nase"], 0), (m["arm_v"] + h, 0))
    kopf = sk.bogen((m["arm_v"], 0), h, 270, 360)
    # tangentiale Übergänge, jeweils (Element, Punkt) an (Element, Punkt); 1 = Anfang, 2 = Ende
    for p in ((unten, 1, kopf, 1), (unten, 2, b1, 1), (b1, 2, b2, 1), (b2, 2, ecke, 2), (ecke, 1, pu, 1), (pu, 2, ende, 2), (ende, 1, po, 1), (po, 2, kehl, 1), (kehl, 2, b3, 2), (b3, 1, k1, 1),
              (k1, 2, auge, 2), (auge, 1, k2, 1), (k2, 2, oben, 1)):
        sk.zwang("Tangent", *p)
    for p in ((oben, 2, n1, 1), (n1, 2, n2, 1), (n2, 2, kopf, 2)):
        sk.zwang("Coincident", *p)
    for art, e in (("Horizontal", unten), ("Horizontal", oben), ("Vertical", n1), ("PointOnObject", n2), ("Horizontal", n2)):
        sk.zwang(art, e, 1, -1) if art == "PointOnObject" else sk.zwang(art, e)
    sk.zwang("PointOnObject", kopf, 3, -1)
    sk.zwang("Coincident", b3, 3, b2, 3)
    sk.zwang("Parallel", pu, po)
    sk.mass("arm_v", "DistanceX", -1, 1, kopf, 3, m["arm_v"], formel="arm_v")
    sk.mass("kopf_r", "Radius", kopf, h, formel="arm_b / 2")
    sk.mass("oben_y", "DistanceY", -1, 1, oben, 1, h, formel="arm_b / 2")
    sk.mass("nase", "DistanceX", kopf, 3, n1, 1, m["nase"], formel="nase")
    sk.mass("r1", "Radius", b1, m["bogen_r1"], formel="bogen_r1")
    sk.mass("u1", "DistanceX", -1, 1, b1, 3, m["bogen_u1"], formel="bogen_u1")
    sk.mass("r2", "Radius", b2, m["bogen_r2"], formel="bogen_r2")
    sk.mass("u2", "DistanceX", -1, 1, b2, 3, m["bogen_u2"], formel="bogen_u2")
    sk.mass("r3", "Radius", b3, m["bogen_r2"] + 2 * h, formel="bogen_r2 + arm_b")
    sk.mass("ecke_r", "Radius", ecke, h, formel="arm_b / 2")
    sk.mass("ende_r", "Radius", ende, h, formel="arm_b / 2")
    sk.mass("ende_x", "DistanceX", ende, 3, -1, 1, -fern[0], formel="motor_u + cos(motor_w0) * lochabstand / 2")
    sk.mass("ende_y", "DistanceY", ende, 3, -1, 1, -fern[1], formel="motor_w - sin(motor_w0) * lochabstand / 2")
    sk.mass("neigung", "Angle", po, radians(-m["motor_w0"]), formel="-motor_w0")
    sk.mass("innen_r", "Radius", kehl, m["innen_r"], formel="innen_r")
    sk.mass("kehle_1", "Radius", k1, m["kehle_r"], formel="kehle_r")
    sk.mass("kehle_2", "Radius", k2, m["kehle_r"], formel="kehle_r")
    sk.mass("auge_r", "Radius", auge, h, formel="arm_b / 2")
    sk.mass("auge_x", "DistanceX", auge, 3, -1, 1, m["koppel_u"], formel="koppel_u")
    sk.mass("auge_y", "DistanceY", -1, 1, auge, 3, m["koppel_w"], formel="koppel_w")
    return sk.fertig()


def skizze_bogie(b):
    """Umriss des Bogies: Ursprung Gelenk, x entlang des vorderen Arms, y quer dazu. Eingebaut ist er um 45° gedreht."""
    m = {k: mass(b.doc, k) for k in ("bogie_arm", "bogie_loch", "lochabstand", "arm_b", "innen_r")}
    h, r, A, E = m["arm_b"] / 2, m["innen_r"], m["bogie_arm"], m["bogie_loch"] + m["lochabstand"]
    sk = Skizze(b, "Skizze_Bogie", "xz")
    l1, k1 = sk.strecke((0, h), (A - h - r, h)), sk.bogen((A - h - r, h + r), r, 270, 360)
    l2, e1 = sk.strecke((A - h, h + r), (A - h, E)), sk.bogen((A, E), h, 0, 180)
    l3, c1 = sk.strecke((A + h, E), (A + h, 0)), sk.bogen((A, 0), h, 270, 360)
    l4, k2 = sk.strecke((A, -h), (h + r, -h)), sk.bogen((h + r, -h - r), r, 90, 180)
    l5, c2 = sk.strecke((h, -h - r), (h, -A)), sk.bogen((0, -A), h, 270, 360)
    l6, e2 = sk.strecke((0, -A - h), (-E, -A - h)), sk.bogen((-E, -A), h, 90, 270)
    l7, k3 = sk.strecke((-E, -A + h), (-h - r, -A + h)), sk.bogen((-h - r, -A + h + r), r, 270, 360)
    l8, g = sk.strecke((-h, -A + h + r), (-h, 0)), sk.bogen((0, 0), h, 90, 180)
    for p in ((l1, 2, k1, 1), (k1, 2, l2, 1), (l2, 2, e1, 2), (e1, 1, l3, 1), (l3, 2, c1, 2), (c1, 1, l4, 1), (l4, 2, k2, 1), (k2, 2, l5, 1), (l5, 2, c2, 2), (c2, 1, l6, 1), (l6, 2, e2, 2), (e2, 1, l7, 1),
              (l7, 2, k3, 1), (k3, 2, l8, 1), (l8, 2, g, 2), (g, 1, l1, 1)):
        sk.zwang("Tangent", *p)
    for n, l in enumerate((l1, l2, l3, l4, l5, l6, l7, l8)):
        sk.zwang("Horizontal" if n in (0, 3, 5, 6) else "Vertical", l)
    sk.zwang("Coincident", g, 3, -1, 1)
    sk.zwang("PointOnObject", c1, 3, -1)
    sk.zwang("PointOnObject", c2, 3, -2)
    sk.mass("gelenk_r", "Radius", g, h, formel="arm_b / 2")
    sk.mass("arm_1", "DistanceX", -1, 1, c1, 3, A, formel="bogie_arm")
    sk.mass("arm_2", "DistanceY", c2, 3, -1, 1, A, formel="bogie_arm")
    for n, e in (("ecke_1", c1), ("ecke_2", c2), ("ende_1", e1), ("ende_2", e2)):
        sk.mass(n, "Radius", e, h, formel="arm_b / 2")
    for n, e in (("kehle_1", k1), ("kehle_2", k2), ("kehle_3", k3)):
        sk.mass(n, "Radius", e, r, formel="innen_r")
    sk.mass("loch_1", "DistanceY", -1, 1, e1, 3, E, formel="bogie_loch + lochabstand")
    sk.mass("loch_2", "DistanceX", e2, 3, -1, 1, E, formel="bogie_loch + lochabstand")
    return sk.fertig()


# ------------------------------------------------------------------ Vorlagen: jedes Teil einmal, im eigenen Ursprung
def v_chassis(v):
    """Ursprung: Chassismitte auf der Deckfläche, x nach vorn. Kanten ohne Biegeradius."""
    L, O, t = "chassis_l / 2", "oben_l / 2", "blech"
    ix, iz, jx = f"{L} - {t}", f"-schraeg_h - {t} * tan((90 deg - knick) / 2)", f"{O} - {t} * tan(knick / 2)"
    aussen = [(f"-{L}", "-front_h"), (f"-{L}", "-schraeg_h"), (f"-{O}", "0 mm"), (O, "0 mm"), (L, "-schraeg_h"), (L, "-front_h")]
    innen = [(ix, "-front_h"), (ix, iz), (jx, f"-{t}"), (f"-({jx})", f"-{t}"), (f"-({ix})", iz), (f"-({ix})", "-front_h")]
    s = setz(vieleck(v, "Skizze_Chassisprofil", "xz", aussen + innen), y="-chassis_b / 2")
    band = v.austragung("Chassis_Band", s, "chassis_b", (0, 1, 0))
    sx, kx = "seite_l / 2", "oben_l / 2 - 3 mm"
    s2 = setz(vieleck(v, "Skizze_Seitenblech", "xz", [(f"-{sx}", "-seite_h"), (sx, "-seite_h"), (sx, "-schraeg_h - 3 mm"), (kx, "-blech / 2"), (f"-({kx})", "-blech / 2"), (f"-{sx}", "-schraeg_h - 3 mm")]), y="chassis_b / 2 - blech")
    links = v.austragung("Seitenblech_L", s2, "blech", (0, 1, 0))
    roh = v.vereinigung("Chassis_roh", [band, links, v.spiegel("Seitenblech_R", links)])
    w = [v.zylinder(f"Loch_{n}", f"<<Loecher>>.{n}_d", "6 mm", f"<<Loecher>>.{n}_x", f"<<Loecher>>.{n}_y", "-4 mm") for n, *_ in LOECHER]
    w += [v.quader(f"Fenster_{n}", f"<<Oeffnungen>>.{n}_l", f"<<Oeffnungen>>.{n}_b", "6 mm", f"<<Oeffnungen>>.{n}_x", f"<<Oeffnungen>>.{n}_y", "-4 mm") for n, *_ in OEFFNUNGEN]
    w += [v.zylinder(f"US_{n}", "us_d", "10 mm", f"{L} - 6 mm", f"{s} * us_abstand / 2", "-us_t", "x") for n, s in (("L", 1), ("R", -1))]
    for n, s in (("oben", "9 mm"), ("unten", "-7.5 mm")):                         # Langlöcher zwischen den Kapseln, 10,5 × 4
        w.append(v.vereinigung(f"US_Schlitz_{n}", [v.quader(f"US_Schlitz_{n}_Mitte", "10 mm", "6.5 mm", "4 mm", L, "0 mm", f"-us_t + {s} - 2 mm")]
                               + [v.zylinder(f"US_Schlitz_{n}_{m}", "4 mm", "10 mm", f"{L} - 5 mm", f"{f} * 3.25 mm", f"-us_t + {s}", "x") for m, f in (("L", 1), ("R", -1))]))
    w.append(v.quader("Heckschlitz", "10 mm", "75 mm", "4 mm", f"-{L}", z="-blech - acryl_t - acryl_h / 2 - 2 mm"))       # Rastzunge der Bodenplatte
    # Sechs runde Lüftungsöffnungen je Seite der Lernvariante.
    w += [v.zylinder(f"Luft_{i}", "5 mm", "chassis_b + 10 mm", f"{25 + 9 * i} mm",
                     "-chassis_b / 2 - 5 mm", "-15 mm", "y") for i in range(6)]
    w += [v.zylinder(f"Seite_{n}", "bohrung", "chassis_b + 10 mm", f"-achse_x + {s} * halter_loch / 2", "-chassis_b / 2 - 5 mm", "-achse_t", "y") for n, s in (("H", -1), ("M", 0), ("V", 1))]
    for n, s in (("L", 1), ("R", -1)):                # Fasen unten: Stab mit Quadratquerschnitt, um 45° gedreht, sitzt mittig auf der Ecke
        f = v.neu("Part::Box", f"Fase_{n}")
        f.Placement.Rotation = App.Rotation(V(1, 0, 0), 45)
        w.append(setz(f, Length="chassis_l + 4 mm", Width="fase * sqrt(2)", Height="fase * sqrt(2)", x=f"-{L} - 2 mm", y=f"{s} * chassis_b / 2", z="-front_h - fase"))
    return v.schnitt("V_Chassis", roh, v.verbund("Chassis_Werkzeuge", w))


def v_rocker(v):
    roh = v.austragung("Rocker_roh", skizze_rocker(v), "blech", (0, 1, 0))
    d, q = ("blech + 4 mm", "-2 mm"), "lochabstand / 2"
    w = [v.zylinder(f"Rocker_Loch_{n}", "bohrung", d[0], x, d[1], z, "y") for n, x, z in (
        ("Achse", "0 mm", "0 mm"), ("Bogie", "arm_v", "0 mm"), ("Koppel", "-koppel_u", "koppel_w"), ("M1", f"-motor_u - cos(motor_w0) * {q}", f"-motor_w + sin(motor_w0) * {q}"),
        ("M2", f"-motor_u + cos(motor_w0) * {q}", f"-motor_w - sin(motor_w0) * {q}"))]
    w.append(v.zylinder("Rocker_Kerbe", "4.4 mm", d[0], "-motor_u - sin(motor_w0) * 9.42 mm", d[1], "-motor_w - cos(motor_w0) * 9.42 mm", "y"))
    return v.schnitt("V_Rocker", roh, v.verbund("Rocker_Werkzeuge", w))


def v_bogie(v):
    roh = v.austragung("Bogie_blech", skizze_bogie(v), "blech", (0, 1, 0))
    anschlag = v.quader("Bogie_Anschlag", "6 mm", "8 mm + blech", "blech", "arm_b / 2 + 8 mm", "blech - (8 mm + blech) / 2", "-arm_b / 2 - blech / 2")
    k = "bogie_loch + lochabstand / 2"
    w = [v.zylinder(f"Bogie_Loch_{n}", "bohrung", "blech + 4 mm", x, "-2 mm", z, "y") for n, x, z in (
        ("Gelenk", "0 mm", "0 mm"), ("V1", "bogie_arm", "bogie_loch"), ("V2", "bogie_arm", "bogie_loch + lochabstand"), ("M1", "-bogie_loch", "-bogie_arm"), ("M2", "-bogie_loch - lochabstand", "-bogie_arm"))]
    w += [v.zylinder("Bogie_Kerbe_V", "4.4 mm", "blech + 4 mm", "bogie_arm + 9.42 mm", "-2 mm", k, "y"), v.zylinder("Bogie_Kerbe_M", "4.4 mm", "blech + 4 mm", f"-({k})", "-2 mm", "-bogie_arm - 9.42 mm", "y")]
    return v.schnitt("V_Bogie", v.vereinigung("Bogie_roh", [roh, anschlag]), v.verbund("Bogie_Werkzeuge", w))


def v_halter(v):
    """Halter B: Ursprung am Seitenblech auf Höhe der Rocker-Achse, y nach außen."""
    F, s, t, h = "halter_loch / 2 + 6 mm", "halter_steg / 2", "blech", "halter_a"
    rechts = [(f"{s} - {t}", "0 mm"), (F, "0 mm"), (F, t), (s, t), (s, h)]
    p = rechts + [(f"-({x})", y) for x, y in reversed(rechts)]
    p = p[:5] + p[5:] + [(f"-({s} - {t})", f"{h} - {t}"), (f"{s} - {t}", f"{h} - {t}")]
    k = v.austragung("Halter_roh", setz(vieleck(v, "Skizze_Halter", "xy", p), z="-halter_h / 2"), "halter_h", (0, 0, 1))
    w = [v.zylinder(f"Halter_Loch_{n}", "bohrung", "halter_a + 4 mm", x, "-2 mm", "0 mm", "y") for n, x in (("H", "-halter_loch / 2"), ("M", "0 mm"), ("V", "halter_loch / 2"))]
    return v.schnitt("V_Halter", k, v.verbund("Halter_Werkzeuge", w))


def v_balken(v):
    L, e, m = "balken_l / 2", "4.3 mm", "6.2 mm"
    s = vieleck(v, "Skizze_Balken", "xy", [(f"-{e}", f"-{L}"), (e, f"-{L}"), (m, "0 mm"), (e, L), (f"-{e}", L), (f"-{m}", "0 mm")])
    k = v.vereinigung("Balken_roh", [v.austragung("Balken_blech", s, "blech", (0, 0, 1))] + [v.zylinder(f"Balken_Ende_{n}", "8.6 mm", "blech", y=f"{f} * {L}") for n, f in (("L", 1), ("R", -1))])
    return v.schnitt("V_Balken", k, v.verbund("Balken_Loecher", [v.zylinder(f"Balken_Loch_{n}", "3 mm", "blech + 4 mm", y=f"{f} * {L}", z="-2 mm") for n, f in (("L", 1), ("M", 0), ("R", -1))]))


def v_koppel(v):
    """Koppel C: Ursprung am oberen Loch des Rockers auf dessen Außenseite."""
    lasche = v.quader("Koppel_Lasche", "11 mm", "blech", "k_hoehe + blech + 5 mm", y="blech / 2", z="-5 mm")
    platte = v.quader("Koppel_Platte", "k_laenge + 10.5 mm", "k_breite + 5 mm", "blech", x="(k_laenge - 0.5 mm) / 2", y="(k_breite + 5 mm) / 2", z="k_hoehe")
    w = [v.zylinder("Koppel_Loch_R", "bohrung", "20 mm", y="-2 mm", achse="y"), v.zylinder("Koppel_Loch_B", "3 mm", "blech + 2 mm", "k_laenge", "k_breite", "k_hoehe - 1 mm"),
         v.quader("Koppel_Schlitz", "10 mm", "2.6 mm", "blech + 2 mm", "k_laenge / 2", "k_breite + 1 mm", "k_hoehe - 1 mm")]        # für den Kabelbinder
    return v.schnitt("V_Koppel", v.vereinigung("Koppel_roh", [lasche, platte]), v.verbund("Koppel_Loecher", w))


def v_motor(v):
    """TT-Getriebemotor: Ursprung Radachse auf der Anlagefläche, x zum Motor, y nach außen."""
    gh, q = "getriebe_h", "lochabstand / 2"
    kasten = v.quader("Getriebe_Kasten", "getriebe_l", gh, "getriebe_b", "getriebe_l / 2 - getriebe_v", f"{gh} / 2", "-getriebe_b / 2")
    lasche = v.quader("Getriebe_Lasche", "lasche - getriebe_v + 1 mm", "3 mm", "5 mm", "-(lasche + getriebe_v - 1 mm) / 2", f"{gh} / 2", "-2.5 mm")
    loch = v.verbund("Getriebe_Loecher", [v.zylinder(f"Getriebe_Loch_{n}", "3 mm", f"{gh} + 4 mm", "welle_a", "-2 mm", f"{s} * {q}", "y") for n, s in (("1", 1), ("2", -1))])
    getriebe = v.schnitt("V_Getriebe", v.vereinigung("Getriebe_roh", [kasten, lasche]), loch)
    x0 = "(getriebe_l - getriebe_v)"
    haube = v.verbund("V_Motorhaube", [v.quader("Motorhaube", "11.4 mm", "17 mm", "getriebe_b", f"{x0} + 5.7 mm", f"{gh} / 2", "-getriebe_b / 2")])
    dose = v.verbund("V_Motordose", [v.zylinder("Motordose", "motor_d", f"motor_l - lasche - {x0} - 14 mm", f"{x0} + 11.4 mm", f"{gh} / 2", achse="x"),
                                     v.zylinder("Motorlager", "9 mm", "2.6 mm", f"motor_l - lasche - 2.6 mm", f"{gh} / 2", achse="x")])
    welle = v.verbund("V_Welle", [v.zylinder("Welle", "welle_d", "rad_luft + 9 mm", y=gh, achse="y")])
    schrauben = v.verbund("V_Motorschrauben", [v.zylinder(f"Motorschraube_{t}_{n}", d, l, "welle_a", y, f"{s} * {q}", "y") for n, s in (("1", 1), ("2", -1))
                                               for t, d, l, y in (("Kopf", "5.5 mm", "2 mm", gh), ("Schaft", "2.9 mm", f"{gh} + blech + 5 mm", "-blech - 5 mm"), ("Mutter", "6 mm", "2.4 mm", "-blech - 2.4 mm"))])
    return {"Getriebe": (getriebe, "getriebe"), "Haube": (haube, "motor_klar"), "Dose": (dose, "stahl"), "Welle": (welle, "getriebe"), "Schrauben": (schrauben, "stahl")}


def polar(v, name, teil, zahl):
    import Draft
    o = Draft.make_polar_array(teil, zahl, 360, V(0, 0, 0), use_link=False)
    o.Label, o.Axis = name, V(0, 1, 0)
    v.g.addObject(o)
    return o


def kegel_y(v, name, d1, d2, h, y):
    k = v.neu("Part::Cone", name)
    k.Placement.Rotation = App.Rotation(V(1, 0, 0), -90)
    return setz(k, Radius1=f"({d1}) / 2", Radius2=f"({d2}) / 2", Height=h, y=y)


def v_rad(v):
    """Rad: Ursprung in der Radmitte, Achse y, Außenseite bei +y. Reifen mit runder Schulter, Felge schwarz mit sechs Doppelspeichen."""
    b, tief = "rad_b", "rad_d - 4 mm"

    def rundling(name, d, voll):
        """Zylinder in der Mitte, kegelige Schultern bis 72 % des Durchmessers an der Seitenwand."""
        return v.vereinigung(name, [v.zylinder(name + "_Mitte", d, f"{voll} * 0.6", y=f"-{voll} * 0.3", achse="y"),
                                    kegel_y(v, name + "_Schulter_A", d, "rad_d * 0.72", f"{voll} * 0.2", f"{voll} * 0.3"), kegel_y(v, name + "_Schulter_I", "rad_d * 0.72", d, f"{voll} * 0.2", f"-{voll} * 0.5")])
    voll = rundling("Reifen_voll", tief, f"({b} - 1 mm)")
    bohrung = v.zylinder("Reifen_Bohrung", "felge_d", f"{b} + 2 mm", y=f"-{b} / 2 - 1 mm", achse="y")
    mulden = [kegel_y(v, "Reifen_Mulde_A", "felge_d", "rad_d * 0.7", f"{b} * 0.12", f"{b} * 0.38"), kegel_y(v, "Reifen_Mulde_I", "rad_d * 0.7", "felge_d", f"{b} * 0.12", f"-{b} * 0.5")]
    reifen = v.schnitt("V_Reifen", voll, v.verbund("Reifen_Werkzeuge", [v.vereinigung("Reifen_innen", [bohrung, *mulden])]))
    stollen = []
    for n, s, grad in (("A", 1, 0), ("I", -1, 360 / 42)):                         # zwei versetzte Reihen, je 21 Stollen, pfeilförmig
        q = v.neu("Part::Box", f"Stollen_{n}", Length="4.6 mm", Width=f"{b} * 0.56", Height="11 mm")
        q.Placement = App.Placement(V(-2.3, 0, 0), App.Rotation(V(0, 0, 1), -s * 28 + (0 if s > 0 else 180)))
        setz(q, y=f"{s} * 1.2 mm", z="rad_d / 2 - 11 mm")
        reihe = polar(v, f"Stollenreihe_{n}", q, 21)
        reihe.Placement = App.Placement(V(), App.Rotation(V(0, 1, 0), grad))
        stollen.append(reihe)
    profil = v.neu("Part::MultiCommon", "V_Profil")
    profil.Shapes = [v.verbund("Stollen", stollen), rundling("Profil_Huelle", "rad_d", b)]
    ring = v.schnitt("Felge_Ring", v.zylinder("Felge_aussen", "felge_d", f"{b} * 0.76", y=f"-{b} * 0.38", achse="y"), v.zylinder("Felge_innen", "felge_d - 4 mm", f"{b} + 2 mm", y=f"-{b} / 2 - 1 mm", achse="y"))
    flansch = v.schnitt("Felge_Flansch", v.zylinder("Flansch_aussen", "felge_d - 1 mm", "1.6 mm", y=f"{b} * 0.38 - 2.6 mm", achse="y"), v.zylinder("Flansch_innen", "felge_d - 11 mm", "4 mm", y=f"{b} * 0.38 - 4 mm", achse="y"))
    speiche = v.verbund("Doppelspeiche", [v.quader(f"Speiche_{n}", "2 mm", "3 mm", "felge_d / 2 - 8.1 mm", f"{s} * 2.4 mm", f"{b} * 0.3", "6.1 mm") for n, s in (("a", 1), ("b", -1))])
    schrauben = polar(v, "Felgenschrauben", v.zylinder("Felgenschraube", "1.8 mm", "0.7 mm", y=f"{b} * 0.38 - 1 mm", z="felge_d / 2 - 3 mm", achse="y"), 12)
    nabe = v.zylinder("Nabe", "13 mm", f"{b} * 0.86", y=f"-{b} * 0.5", achse="y")
    felge = v.schnitt("V_Felge", v.vereinigung("Felge_voll", [ring, flansch, polar(v, "Speichen", speiche, 6), schrauben, nabe], False), v.zylinder("Nabe_Bohrung", "welle_d", "16 mm", y=f"-{b} * 0.5 - 1 mm", achse="y"))
    return {"Reifen": (reifen, "gummi"), "Profil": (profil, "gummi"), "Felge": (felge, "felge"),
            "Radschraube": (v.verbund("V_Radschraube", [v.zylinder("Radschraube", "4 mm", "1.6 mm", y=f"{b} * 0.36", achse="y")]), "stahl")}


def v_aufbau(v):
    """Aufbauten im Chassisrahmen (Ursprung wie v_chassis). Liefert {Name: (Vorlage, Farbe, Stücklistenschlüssel)}."""
    import Draft
    aus = {}

    def feld(name, teil, nx, ny, ix, iy):
        o = Draft.make_ortho_array(teil, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), nx, ny, 1, use_link=False)
        o.Label = name
        v.g.addObject(o)
        return setz(o, **{"IntervalX.x": ix, "IntervalY.y": iy})

    def sechskant(name, h, x, y, z="0 mm"):
        p = v.neu("Part::Prism", name, Circumradius="5.5 mm / sqrt(3)", Height=h, x=x, y=y, z=z)
        p.Polygon = 6
        return p

    def je_seite(bau):
        """Ruft bau(Kürzel, Vorzeichen) für links und rechts auf."""
        return [bau(n, f) for n, f in (("L", 1), ("R", -1))]
    lo = "<<Loecher>>."
    # Säulen mit Querleisten J (vorn) und K (hinten, mit Lasche). Platte L klebt unter dem Panel und liegt auf den Leisten.
    aus["Saeulen"] = (v.verbund("V_Saeulen", [sechskant(f"Saeule_{n}", "saeule_h", f"{lo}Saeule_{n}_x", f"{lo}Saeule_{n}_y") for n in ("VL", "VR", "HL", "HR")]), "schwarz", "Saeulen")
    leisten = [v.quader(f"Leiste_{n}", "7 mm", "saeule_y + 7 mm", "blech", f"{lo}Saeule_{'V' if n == 'J' else 'H'}L_x", z="saeule_h") for n in "JK"]
    lasche = v.schnitt("Leiste_K_Lasche", v.quader("Lasche_roh", "blech", "17.8 mm", "7.5 mm", f"{lo}Saeule_HL_x - 3.5 mm - blech / 2", z="saeule_h + blech - 7.5 mm"),
                       v.zylinder("Lasche_Loch", "bohrung", "8 mm", f"{lo}Saeule_HL_x - 8 mm", z="saeule_h - 1.5 mm", achse="x"))
    aus["Querleisten"] = (v.verbund("V_Querleisten", [*leisten, lasche]), "alu", "")
    aus["Platte_L"] = (v.schnitt("V_Platte_L", v.quader("Platte_L_roh", "saeule_x - 3 mm", "58 mm", "blech", f"{lo}Saeule_VL_x - saeule_x / 2", z="saeule_h + blech"),
                                 v.quader("Platte_L_Fenster", "22 mm", "22 mm", "4 mm", f"{lo}Saeule_VL_x - saeule_x + 20 mm", z="saeule_h + blech - 1 mm")), "alu", "")
    zp, luecke = "saeule_h + 2 * blech", "3.8 mm"
    aus["Panel"] = (v.verbund("V_Panel", [v.quader("Panel", "panel_l", "panel_l", "panel_h", "-panel_x", z=zp)]), "panel", "Panel")
    cx, cy = f"((panel_l - 5 mm - {luecke}) / 4)", "((panel_l - 3 mm) / 6)"         # 4 Spalten längs, 6 Reihen quer, breiter Steg in der Mitte
    zellen = [v.quader(f"Zelle_{n}", f"{cx} - 4 mm", f"{cy} - 3 mm", "0.3 mm", x, f"-panel_l / 2 + 1.5 mm + {cy} / 2", f"{zp} + panel_h") for n, x in (("H", f"-panel_x - {luecke} / 2 - 1.5 * {cx}"), ("V", f"-panel_x + {luecke} / 2 + {cx} / 2"))]
    aus["Zellen"] = (v.verbund("V_Zellen", [feld(f"Zellen_{z.Name[-1]}", z, 2, 6, cx, cy) for z in zellen]), "zelle", "")
    # Platinen: R3 sitzt auf vier Bolzen über dem Uno-Lochbild, Shield darüber
    bx, z1 = f"({lo}R3_4_x + r3_l / 2 - 13.97 mm)", "bolzen_h"
    aus["Bolzen"] = (v.verbund("V_Bolzen", [sechskant(f"Bolzen_R3_{n}", "bolzen_h", f"{lo}R3_{n}_x", f"{lo}R3_{n}_y") for n in range(1, 5)] + [sechskant(f"Bolzen_IR_{n}", "bolzen_h", f"{lo}IR_{n}_x", f"{lo}IR_{n}_y") for n in "LR"]
                               + [sechskant("Bolzen_GY521", "bolzen_h", "39.1 mm", "-0.8 mm")]), "schwarz", "")
    aus["R3"] = (v.verbund("V_R3", [v.quader("R3_Platine", "r3_l", "r3_b", "1.6 mm", bx, z=z1)]), "platine", "R3")
    aus["R3_USB"] = (v.verbund("V_R3_USB", [v.quader("R3_USB", "16 mm", "12 mm", "10.8 mm", f"{bx} - r3_l / 2 + 0.7 mm", "11.4 mm", f"{z1} + 1.6 mm")]), "stahl", "")
    aus["Leisten"] = (v.verbund("V_Leisten", [v.quader(f"Buchsenleiste_{n}", "48 mm", "2.5 mm", "11 mm", f"{bx} + 8 mm", f"{f} * 24.1 mm", f"{z1} + 1.6 mm") for n, f in (("L", 1), ("R", -1))]
                                + [v.quader("R3_Netzbuchse", "14 mm", "9 mm", "10.8 mm", f"{bx} - r3_l / 2 + 5 mm", "-18.5 mm", f"{z1} + 1.6 mm")]), "schwarz", "")
    z2 = "bolzen_h + 14.2 mm"
    aus["Shield"] = (v.verbund("V_Shield", [v.quader("Shield_Platine", "r3_l", "r3_b", "1.6 mm", bx, z=f"{z2} - 1.6 mm")]), "platine_sw", "Shield")
    stecker = [v.quader(f"Motorstecker_{n}", "6 mm", "7.4 mm", "7 mm", f"{bx} + r3_l / 2 - 4 mm", f"{(n - 2.5) * 8.4} mm", z2) for n in range(6)]
    aus["Stecker"] = (v.verbund("V_Stecker", stecker + [v.quader("Akkustecker", "8 mm", "11 mm", "6 mm", f"{bx} - r3_l / 2 + 3 mm", "-9 mm", z2), v.quader("Solarstecker", "6 mm", "7.4 mm", "7 mm", f"{bx} - r3_l / 2 + 3 mm", "22.5 mm", z2)]
                                  + [v.quader(f"Sensorstecker_{n}", "3 mm", "9 mm", "4.5 mm", f"{bx} + {x} mm", "16 mm", z2) for n, x in enumerate((-1, 5, 11, 17))]), "stecker", "")
    aus["Spulen"] = (v.verbund("V_Spulen", [v.quader("Spule_1", "5.5 mm", "5.5 mm", "3 mm", f"{bx} - 18 mm", "15 mm", z2), v.quader("Spule_2", "10 mm", "10 mm", "4 mm", f"{bx} - 3 mm", "-10 mm", z2),
                                            v.quader("USB_C", "7.4 mm", "9 mm", "3.2 mm", f"{bx} - r3_l / 2 + 1.2 mm", "11.5 mm", z2)]), "stahl", "")
    # Akku unter dem Deck, zwei Rundzellen nebeneinander
    ax, az, r = "-35 mm", "-blech - 1 mm - akku_h", "(akku_b - akku_h) / 2"
    aus["Akku"] = (v.vereinigung("V_Akku", [v.zylinder(f"Akkuzelle_{n}", "akku_h", "akku_l", f"{ax} + {f} * {r}", "-akku_l / 2", f"{az} + akku_h / 2", "y") for n, f in (("V", 1), ("H", -1))]
                                 + [v.quader("Akkumitte", "akku_b - akku_h", "akku_l", "akku_h", ax, z=az)]), "akku", "Akku")
    # Bodenplatte aus Acryl: hinten mit der Zunge im Heckschlitz, vorn an zwei Bolzen, Ausschnitt für den Ultraschallsensor
    zu, xs = "(-blech - acryl_t - acryl_h)", f"({lo}Bolzen_L_x + 31.9 mm)"
    platte = v.vereinigung("Acryl_roh", [v.quader("Acryl_Platte", "acryl_l", "acryl_b", "acryl_h", f"{xs} - acryl_l / 2", z=zu), v.quader("Acryl_Zunge", "6 mm", "74 mm", "acryl_h", f"{xs} - acryl_l + 0.4 mm", z=zu)])
    aus["Bodenplatte"] = (v.schnitt("V_Bodenplatte", platte, v.verbund("Acryl_Werkzeuge", [v.quader("Acryl_Ausschnitt", "12.6 mm", "60 mm", "acryl_h + 2 mm", xs, z=f"{zu} - 1 mm")]
                                                                       + je_seite(lambda n, f: v.zylinder(f"Acryl_Loch_{n}", "3 mm", "acryl_h + 2 mm", f"{lo}Bolzen_{n}_x", f"{lo}Bolzen_{n}_y", f"{zu} - 1 mm")))), "acryl", "Acryl")
    aus["Bodenbolzen"] = (v.verbund("V_Bodenbolzen", je_seite(lambda n, f: sechskant(f"Bodenbolzen_{n}", "acryl_t", f"{lo}Bolzen_{n}_x", f"{lo}Bolzen_{n}_y", "-blech - acryl_t"))), "schwarz", "")
    aus["RGB_Leisten"] = (v.verbund("V_RGB_Leisten", je_seite(lambda n, f: v.quader(f"RGB_{n}", "68 mm", "2.5 mm", "8 mm", "-25 mm", f"{f} * (chassis_b / 2 - blech - 1.5 mm)", "-13 mm"))), "stecker", "RGB")
    # Ultraschallsensor in der Front, dahinter Platte G mit zwei Nieten
    fx = "(chassis_l / 2 - blech)"
    aus["US_Platine"] = (v.verbund("V_US_Platine", [v.quader("US_Platine", "1.6 mm", "45 mm", "20.5 mm", f"{fx} - 4 mm", z="-us_t - 10.25 mm")]), "platine", "Ultraschall")
    aus["US_Kapseln"] = (v.verbund("V_US_Kapseln", je_seite(lambda n, f: v.zylinder(f"US_Kapsel_{n}", "16 mm", "13 mm", f"{fx} - 3.2 mm", f"{f} * us_abstand / 2", "-us_t", "x"))), "alu", "")
    aus["US_Gitter"] = (v.verbund("V_US_Gitter", je_seite(lambda n, f: v.zylinder(f"US_Gitter_{n}", "12.5 mm", "0.3 mm", f"{fx} + 9.8 mm", f"{f} * us_abstand / 2", "-us_t", "x"))), "schwarz", "")
    aus["Platte_G"] = (v.verbund("V_Platte_G", [v.quader("Platte_G", "blech", "59 mm", "7 mm", f"{fx} - 4.8 mm - blech / 2", z="-us_t - 3.5 mm")]), "alu", "")
    # Kamera: Bügel H auf dem Deck, darin schwenkbar Käfig I mit Servo, davor Adapterplatine und ESP32-CAM
    kx, ky, ki = "69 mm", "-3.5 mm", "77.25 mm"
    aus["Kamerahalter"] = (v.vereinigung("V_Kamerahalter", [v.quader("Buegel_Fuss", "14 mm", "49.5 mm", "blech", kx, ky)] + je_seite(lambda n, f: v.quader(f"Buegel_Wange_{n}", "14 mm", "blech", "36 mm", kx, f"{ky} + {f} * 24 mm"))), "alu", "")
    kaefig = [v.quader("Kaefig_Front", "blech", "31.5 mm", "44 mm", ki, "3.25 mm", "15 mm")]
    for n, y in (("L", "18.25 mm"), ("R", "-11.75 mm")):
        kaefig += [v.quader(f"Kaefig_unten_{n}", "14 mm", "blech", "30 mm", "71 mm", y, "15 mm"), v.quader(f"Kaefig_oben_{n}", "17 mm", "blech", "14 mm", "69.5 mm", y, "45 mm"), v.zylinder(f"Kaefig_Nase_{n}", "13 mm", "blech", "61.5 mm", f"{y} - blech / 2", "52.5 mm", "y")]
    aus["Kamerakaefig"] = (v.schnitt("V_Kamerakaefig", v.vereinigung("Kaefig_roh", kaefig), v.verbund("Kaefig_Werkzeuge", [v.quader("Kaefig_Ausschnitt", "13 mm", "6 mm", "24 mm", "67 mm", "-11.75 mm", "21.5 mm")])), "alu", "")
    aus["Servo"] = (v.vereinigung("V_Servo", [v.quader("Servo_Gehaeuse", "12.2 mm", "22.7 mm", "22.8 mm", "67 mm", "-7.95 mm", "22.1 mm"), v.quader("Servo_Flansch", "12.2 mm", "2.4 mm", "32.4 mm", "67 mm", "-13.75 mm", "17.3 mm"),
                                              v.zylinder("Servo_Getriebe", "11.8 mm", "4 mm", "67 mm", "-23.3 mm", "28 mm", "y"), v.zylinder("Servo_Welle", "4.6 mm", "2 mm", "67 mm", "-24.8 mm", "28 mm", "y"),
                                              v.quader("Servo_Horn", "5.5 mm", "1.8 mm", "20 mm", "67 mm", "-25.7 mm", "14 mm")]), "stecker", "")
    aus["Kamera"] = (v.verbund("V_Kamera", [v.quader("Kameraadapter", "1.6 mm", "27 mm", "40 mm", "81.1 mm", "3.5 mm", "16.5 mm"), v.quader("Kameraplatine", "1.6 mm", "27 mm", "40.5 mm", "94.8 mm", "3.5 mm", "17.5 mm")]), "platine_sw", "Kamera")
    aus["Objektiv"] = (v.verbund("V_Objektiv", [v.quader("Kameramodul", "3.4 mm", "8.5 mm", "8.5 mm", "97.9 mm", "3.5 mm", "23.75 mm"), v.zylinder("Linse", "7.5 mm", "6 mm", "99.6 mm", "3.5 mm", "28 mm", "x")]
                                   + je_seite(lambda n, f: v.quader(f"Kamerabuchse_{n}", "12.1 mm", "2.5 mm", "20.3 mm", "87.95 mm", f"3.5 mm + {f} * 11.43 mm", "18.5 mm"))), "schwarz", "")
    aus["Kamerastecker"] = (v.verbund("V_Kamerastecker", [v.quader("Kamera_FPC", "2 mm", "18 mm", "5 mm", "96.6 mm", "3.5 mm", "42 mm"), v.quader("Kamerablech", "0.6 mm", "18 mm", "14 mm", "95.9 mm", "3.5 mm", "18.5 mm")]), "stahl", "")
    # Infrarotmodule: zwei gleiche Teile, im eigenen Rahmen gebaut (Ursprung Schraube, x nach vorn), dann um ir_w nach außen gedreht
    def ir(name, *teile):
        return v.verbund("V_" + name, je_seite(lambda n, f: setz(drehachse(v.verbund(f"{name}_{n}", list(teile)), 0, 0, f), x=f"{lo}IR_{n}_x", y=f"{lo}IR_{n}_y", z="bolzen_h", winkel="ir_w")))
    aus["IR"] = (ir("IR", v.quader("IR_Platine", "40 mm", "16 mm", "1.6 mm", "-5.8 mm")), "platine_sw", "IR")
    aus["IR_Schwarz"] = (ir("IR_Schwarz", v.zylinder("IR_Empfaenger", "5 mm", "8.5 mm", "8.5 mm", "4 mm", "6 mm", "x"), v.zylinder("IR_Huelse", "6.2 mm", "5 mm", "7.5 mm", "-4 mm", "6 mm", "x"), v.quader("IR_Anschluss", "14 mm", "7.8 mm", "2.6 mm", "-34 mm", "0 mm", "2 mm"),
                            v.quader("IR_Chip", "5 mm", "4 mm", "1.5 mm", "-8.5 mm", "0 mm", "1.6 mm")), "schwarz", "")
    aus["IR_Diode"] = (ir("IR_Diode", v.zylinder("IR_Sender", "5 mm", "5 mm", "12.5 mm", "-4 mm", "6 mm", "x")), "kunststoff", "")
    aus["IR_Potis"] = (ir("IR_Potis", *[v.quader(f"IR_Poti_{n}", "6.7 mm", "7 mm", "5 mm", "-16.4 mm", f"{y} mm", "1.6 mm") for n, y in (("a", 4), ("b", -4))]), "platine", "")
    # Beschleunigungssensor GY-521 über dem Ausgleichsbalken
    aus["GY521"] = (v.verbund("V_GY521", [v.quader("GY521_Platine", "15.6 mm", "21 mm", "1.6 mm", "33.3 mm", "7.2 mm", "bolzen_h")]), "platine", "GY521")
    aus["GY521_Schwarz"] = (v.verbund("V_GY521_Schwarz", [v.quader("GY521_Chip", "4 mm", "4 mm", "0.9 mm", "34 mm", "7.2 mm", "bolzen_h + 1.6 mm"), v.quader("GY521_Stiftleiste", "2.5 mm", "18 mm", "8.5 mm", "27.3 mm", "5.7 mm", "bolzen_h + 1.6 mm")]), "schwarz", "")
    # sichtbare Köpfe von Nieten und Schrauben, ohne Schaft
    aus["Nieten"] = (v.verbund("V_Nieten", je_seite(lambda n, f: v.zylinder(f"Niet_G_{n}", "6.2 mm", "1.6 mm", "chassis_l / 2", f"{f} * 26.4 mm", "-us_t", "x")) + [v.zylinder("Niet_Kaefig", "6.2 mm", "2 mm", kx, f"{ky} + 24.75 mm", "28 mm", "y")]), "schwarz", "")
    koepfe = [(f"IR_{n}", f"{lo}IR_{n}_x", f"{lo}IR_{n}_y", "bolzen_h + 1.6 mm") for n in "LR"] + [(f"Buegel_{n}", f"{lo}Kamera_{n}_x", f"{lo}Kamera_{n}_y", "blech") for n in "12"] + [("GY521", "39.1 mm", "-0.8 mm", "bolzen_h + 1.6 mm")]
    aus["Schraubenkoepfe"] = (v.verbund("V_Schraubenkoepfe", [v.zylinder(f"Kopf_{n}", "5.5 mm", "1.9 mm", x, y, z) for n, x, y, z in koepfe]), "stahl", "")
    return aus


# ------------------------------------------------------------------ Zusammenbau
def verweis(b, name, vorlage, farbe, glied, x="0 mm", y="0 mm", z="0 mm", winkel=None, masse_g=0.0):
    """Verknüpfung auf eine Vorlage. Glied nennt die Bewegungsgruppe, Farbe und Masse gelten für alle Ableitungen."""
    o = b.neu("App::Link", name)
    o.LinkedObject = vorlage
    for art, feld, text, wert in (("App::PropertyString", "Farbe", "Farbname aus FARBEN", farbe), ("App::PropertyString", "Glied", "bewegt sich mit diesem Glied", glied),
                                  ("App::PropertyFloat", "Masse_g", "Masse eines Kaufteils in g; 0 = aus Volumen und Dichte (nur Aluminium)", masse_g)):
        o.addProperty(art, feld, "Rover", text)
        setattr(o, feld, wert)
    if winkel is not None:                            # Minus steckt in der Achse, FreeCAD führt Winkel immer positiv
        drehachse(o, 0, -1 if winkel.startswith("-") else 1, 0)
        setz(o, winkel=winkel.lstrip("-"))
    return setz(o, x=x, y=y, z=z)


def zusammenbau(doc):
    v = Bau(doc, "G09_Vorlagen", "09 Vorlagen (ausgeblendet)")
    g = {n: Bau(doc, f"G0{i}_{n}", f"0{i} {t}") for i, (n, t) in enumerate((("Chassis", "Chassis und Halter"), ("Fahrwerk", "Rocker, Bogie, Ausgleich"), ("Antrieb", "Motoren"), ("Raeder", "Räder"), ("Aufbau", "Elektronik und Panel")), 2)}
    dz = ("x_deck", "0 mm", "z_deck", "-nick")        # Chassis und alles darauf steht um nick geneigt
    verweis(g["Chassis"], "Chassis", v_chassis(v), "alu", "Chassis", *dz)

    def beide(b, name, vorlage, farbe, glied, x, y, z, winkel=None, masse_g=0.0, gespiegelt={}):
        """Teil links und sein Spiegelbild rechts."""
        if vorlage.Name not in gespiegelt or doc.getObject(gespiegelt[vorlage.Name].Name) is None or gespiegelt[vorlage.Name].Document != doc:
            gespiegelt[vorlage.Name] = v.verbund(vorlage.Name + "_rechts", [v.spiegel(vorlage.Name + "_Spiegel", vorlage)])
        for seite, teil, yy in (("L", vorlage, y), ("R", gespiegelt[vorlage.Name], f"-({y})")):
            verweis(b, f"{name}_{seite}", teil, farbe, glied.replace("*", seite), x, yy, z, winkel, masse_g)
    beide(g["Chassis"], "Halter", v_halter(v), "alu", "Chassis", "0 mm", "chassis_b / 2", "z_dreh", "-nick")
    beide(g["Fahrwerk"], "Rocker", v_rocker(v), "alu", "Rocker_*", "0 mm", "y_rocker", "z_dreh", "neigung")
    beide(g["Fahrwerk"], "Bogie", v_bogie(v), "alu", "Bogie_*", "x_gelenk", "y_bogie", "z_gelenk", "45 deg")
    beide(g["Fahrwerk"], "Koppel", v_koppel(v), "alu", "Koppel_*", "x_koppel", "y_rocker + blech", "z_koppel", "-nick")
    verweis(g["Fahrwerk"], "Balken", v_balken(v), "alu", "Balken", "x_balken", "0 mm", "z_balken", "-nick")

    def bolzen(name, von, bis, kopf="5.5 mm"):
        """Schraube längs y mit Kopf außen und Mutter innen."""
        return v.verbund("V_" + name, [v.zylinder(f"{name}_Schaft", "2.9 mm", f"{bis} - ({von})", y=von, achse="y"), v.zylinder(f"{name}_Kopf", kopf, "2 mm", y=bis, achse="y"), v.zylinder(f"{name}_Mutter", "6 mm", "3.5 mm", y=von, achse="y")])

    def ring(name, d, h):
        return v.schnitt("V_" + name, v.zylinder(name, d, h, y=f"-({h})", achse="y"), v.zylinder(name + "_Bohrung", "bohrung", f"{h} + 2 mm", y=f"-({h}) - 1 mm", achse="y"))
    beide(g["Fahrwerk"], "Achsschraube", bolzen("Achsschraube", "-scheibe - blech - 5 mm", "blech"), "stahl", "Rocker_*", "0 mm", "y_rocker", "z_dreh")
    beide(g["Fahrwerk"], "Achsscheibe", ring("Achsscheibe", "klemm_d", "scheibe"), "stahl", "Chassis", "0 mm", "y_rocker", "z_dreh")
    beide(g["Fahrwerk"], "Gelenkschraube", bolzen("Gelenkschraube", "-bogie_luft - blech - 4 mm", "blech"), "stahl", "Bogie_*", "x_gelenk", "y_bogie", "z_gelenk")
    beide(g["Fahrwerk"], "Gelenkscheibe", ring("Gelenkscheibe", "10 mm", "bogie_luft"), "kunststoff", "Rocker_*", "x_gelenk", "y_bogie", "z_gelenk")
    schrauben = {n: v.verbund(f"V_Balkenschraube_{n}", [v.zylinder(f"Balkenschraube_{n}_Kopf", "5.5 mm", "2 mm", z="blech"), v.zylinder(f"Balkenschraube_{n}_Schaft", "2.9 mm", f"{tief} + blech + 4 mm", z=f"-({tief}) - 4 mm"),
                                                        v.zylinder(f"Balkenschraube_{n}_Mutter", "6 mm", "3 mm", z=f"-({tief}) - 3 mm")]) for n, tief in (("aussen", "0.5 mm + blech"), ("mitte", "balken_luft + blech"))}
    for n, y in (("L", "balken_l / 2"), ("M", "0 mm"), ("R", "-balken_l / 2")):
        verweis(g["Fahrwerk"], f"Balkenschraube_{n}", schrauben["mitte" if n == "M" else "aussen"], "stahl", "Balken", "x_balken", y, "z_balken", "-nick")
    achsen = (("V", "Bogie_*", "x_vorn", "y_bogie", "y_rad_v", "225 deg"), ("M", "Bogie_*", "x_mitte", "y_bogie", "y_rad_v", "315 deg"), ("H", "Rocker_*", "x_hinten", "y_rocker", "y_rad_h", "motor_w0 + neigung + 270 deg"))
    motor, rad = v_motor(v), v_rad(v)
    for n, glied, x, yb, yr, w in achsen:
        for t, (vorlage, farbe) in motor.items():
            beide(g["Antrieb"], f"Motor_{n}_{t}", vorlage, farbe, glied, x, f"{yb} + blech", "z_achse", w, KAUFTEILE["Motor"] if t == "Getriebe" else 0.0)
        for t, (vorlage, farbe) in rad.items():
            beide(g["Raeder"], f"Rad_{n}_{t}", vorlage, farbe, f"Rad_{n}*", x, yr, "z_achse", None, KAUFTEILE["Rad"] if t == "Reifen" else 0.0)
    for n, (vorlage, farbe, schluessel) in v_aufbau(v).items():
        verweis(g["Aufbau"], n, vorlage, farbe, "Chassis", *dz, masse_g=KAUFTEILE.get(schluessel, 0.0))
    return v


def hilfskoerper(doc, v):
    """Fahrbahn, Hindernisse und Kraftpfeil gehören nicht zum Rover, stehen aber im Modell, damit Film und Simulation nichts dazuerfinden."""
    b = Bau(doc, "G07_Hilfskoerper", "07 Hilfskörper (nicht Teil des Rovers)")
    verweis(b, "Boden", v.verbund("V_Boden", [v.quader("Fahrbahn", "2200 mm", "760 mm", "14 mm", "560 mm", z="-14 mm")]), "boden", "Hilfe")
    ueber = v.quader("Stein_ueber_Boden", "4 * stein_r", "1000 mm", "stein_h + 5 mm")
    for n, breite in (("schmal", "2.4 * rad_b"), ("breit", "2 * y_rad_v + 2.4 * rad_b")):
        s = v.neu("Part::Common", f"Stein_{n}")
        s.Base, s.Tool = v.zylinder(f"Stein_{n}_voll", "2 * stein_r", breite, y=f"-({breite}) / 2", z="stein_h - stein_r", achse="y"), ueber
    for n, art, x, y in (("1", "schmal", "stein_x1", "y_rad_v"), ("2", "schmal", "stein_x2", "-y_rad_v"), ("3", "breit", "stein_x3", "0 mm")):
        verweis(b, f"Stein_{n}", doc.getObject(f"Stein_{art}"), "stein", "Hilfe", x, y)
    spitze = v.neu("Part::Cone", "Pfeilkegel", Radius1="4 mm", Radius2="0 mm", Height="8 mm")
    x, y = "x_vorn", "y_rad_v + rad_b / 2 + 10 mm"
    verweis(b, "Pfeil_Schaft", v.verbund("V_Pfeilschaft", [v.zylinder("Pfeilschaft", "3 mm", "pfeil_je_n")]), "pfeil", "Hilfe", x, y, "0 mm")
    verweis(b, "Pfeil_Spitze", v.verbund("V_Pfeilspitze", [spitze]), "pfeil", "Hilfe", x, y, "pfeil_je_n")


# ------------------------------------------------------------------ Prüfen und Ausgeben
GRUPPEN = ("G02_Chassis", "G03_Fahrwerk", "G04_Antrieb", "G05_Raeder", "G06_Aufbau", "G07_Hilfskoerper")


def teile(doc, mit_hilfe=True):
    """Alle Teile des Rovers als Verknüpfungen, wahlweise mit Hilfskörpern."""
    return [o for g in (GRUPPEN if mit_hilfe else GRUPPEN[:-1]) for o in doc.getObject(g).Group if o.TypeId == "App::Link"]


NUR_FEM = ("lastfaktor", "e_modul", "nu", "streck", "klemm_d", "netz")
NUR_ANZEIGE = ("pfeil_je_n", "stein_h", "stein_r", "stein_x1", "stein_x2", "stein_x3")
ROCKER = ["blech", "bohrung", "arm_b", "lochabstand", "arm_v", "motor_u", "motor_w", "motor_w0", "koppel_u", "koppel_w", "bogen_u1", "bogen_r1", "bogen_u2", "bogen_r2", "kehle_r", "innen_r", "nase"]
KENNUNG = {                                           # welche Maße in welche Ableitung eingehen
    "geometrie": [z[0] for z in MASSE if z[0] not in NUR_FEM + NUR_ANZEIGE + ("masse_ges",)],
    "anzeige": [z[0] for z in MASSE if z[0] not in NUR_FEM],
    "netzstudie": ROCKER + ["klemm_d", "e_modul", "nu", "masse_ges", "lastfaktor", "welle_a", "bogie_arm", "bogie_loch", "y_rocker", "y_rad_h", "y_rad_v"],
}
KENNUNG["fem"] = KENNUNG["netzstudie"] + ["streck", "netz"]
KENNUNG["ergebnis"] = sorted(set(KENNUNG["fem"]) | set(KENNUNG["geometrie"]))      # Ergebnis.json führt auch die Maßzahlen der Blätter


def kennung(doc, art="geometrie"):
    """Prüfsumme über die Maße, die in eine Ableitung eingehen. Gleiche Summe heißt: Die Datei passt zum Modell."""
    werte = {k: round(mass(doc, k), 6) for k in KENNUNG[art]}
    if art in ("geometrie", "anzeige", "ergebnis"):
        werte.update({f"{n}_{k}": round(float(getattr(doc.Loecher, f"{n}_{k}")), 6) for n, *_ in LOECHER for k in "xyd"})
        werte.update({f"{n}_{k}": round(float(getattr(doc.Oeffnungen, f"{n}_{k}")), 6) for n, *_ in OEFFNUNGEN for k in "xylb"})
    if art == "anzeige":                              # Massen der Kaufteile gehen in die Radlasten ein
        werte.update({"g_" + o.Name: round(o.Masse_g, 3) for o in teile(doc, False) if o.Masse_g})
    return hashlib.sha256(json.dumps(werte, sort_keys=True).encode()).hexdigest()[:12]


def fehlerhaft(doc):
    return [o.Label for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]


def setze(doc, aendern, tabelle="Masse"):
    """Ändert Werte in einer Tabelle, z. B. {"blech": "2 mm"}, und meldet Objekte, die danach fehlerhaft sind."""
    t = doc.getObject(tabelle)
    for kurz, wert in aendern.items():
        t.set(t.getCellFromAlias(kurz), f"={wert}")
    doc.recompute()
    if kaputt := fehlerhaft(doc):
        raise ValueError(f"{aendern}: fehlerhaft sind {kaputt}")


def aussehen(doc):
    """Farben und Sichtbarkeit in der Oberfläche; ohne Fenster geschieht nichts."""
    if not App.GuiUp:
        return
    liste = teile(doc)
    zeigen = {o.Name for o in liste if o.Glied != "Hilfe"}
    for o in doc.Objects:
        if o.ViewObject is None or o.isDerivedFrom("App::DocumentObjectGroup") or o.isDerivedFrom("Spreadsheet::Sheet"):
            continue
        o.ViewObject.Visibility = o.Name in zeigen
    for o in liste:
        m = App.Material()
        m.DiffuseColor = tuple(int(FARBEN[o.Farbe][i:i + 2], 16) / 255 for i in (1, 3, 5))
        o.ViewObject.OverrideMaterial = True
        o.ViewObject.ShapeAppearance = (m,)


def oeffne(ordner):
    """Öffnet das Modell. Ab hier ist die FCStd die Quelle, das Bauskript wird nicht mehr gebraucht."""
    doc = App.openDocument(os.path.join(ordner, NAME + ".FCStd"))
    for o in doc.Objects:                                                # alle Ausdrücke neu auswerten, nicht nur geänderte
        if o.isDerivedFrom("Part::Feature") or o.TypeId == "App::Link" or o.isDerivedFrom("Spreadsheet::Sheet"):
            o.touch()
    doc.recompute()
    if kaputt := fehlerhaft(doc):
        raise ValueError(f"Fehlerhafte Objekte im Modell: {kaputt}")
    return doc


def baue():
    """Legt das Modell neu an. Nur für den ersten Aufbau, siehe bauen.py neu."""
    doc = App.newDocument(NAME)
    doc.Label = NAME + " · Lernstudie"
    doc.License = "MIT"
    doc.LicenseURL = "https://github.com/unger-robotics/mars_rover/blob/main/cad/LICENSE.md"
    doc.Comment = "Unabhängige Lernstudie. Maße und Material am Fahrzeug ungeprüft."
    tabellen(doc)
    v = zusammenbau(doc)
    hilfskoerper(doc, v)
    doc.recompute()
    if kaputt := fehlerhaft(doc):
        raise ValueError(f"Fehlerhafte Objekte: {kaputt}")
    aussehen(doc)
    return doc
