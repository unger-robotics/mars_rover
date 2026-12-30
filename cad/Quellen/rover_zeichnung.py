"""Legt drei Zeichnungsblätter A3 im Modell an und leitet FEM-Ergebnis, PDF, STEP und netze.json ab.

Aufruf über bauen.py: „neu“ legt die FCStd an, „modell“ öffnet sie und erzeugt die Ableitungen.
Alle Maße der Zeichnung hängen an Maßstrecken, Skizzenkanten oder Bohrkörpern im Modell. Ändert sich ein
Wert in der Tabelle „Masse“, ändern sich Ansichten und Maßzahlen mit; nur die PDF-Datei ist neu auszugeben.
Projektionsmethode 1 (ISO 5456-2). Vorderansicht ist die linke Fahrzeugseite, Fahrtrichtung nach links.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import traceback

import FreeCAD as App
import FreeCADGui as Gui
import TechDraw  # noqa: F401  (meldet die Zeichnungsobjekte an)
import TechDrawGui
from PySide import QtCore

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.dont_write_bytecode = True
import rover_fem as rf  # noqa: E402
import rover_modell as rm  # noqa: E402
import rover_netze as rn  # noqa: E402

V = App.Vector
NUMMER, STAND = "MR-LAB", "2026-12-30"
VORLAGE = os.path.join(HIER, "Vorlagen", "Rover-A3.svg")
SCHRIFT = "osifont"
BLAETTER = ("Blatt1", "Blatt2", "Blatt3")


def warte(sekunden=0.3, bis=None, laengstens=90):
    anfang = time.time()
    while time.time() - anfang < (laengstens if bis else sekunden):
        Gui.updateGui()
        if bis and bis():
            return
        time.sleep(0.02)
    if bis:
        raise RuntimeError("TechDraw wurde nicht fertig")


# ------------------------------------------------------------------ Maßstrecken und Hilfskörper der Zeichnung
def massstrecken(doc):
    """Legt je Maß eine Strecke mit Ausdrücken an. Das Maß greift an ihr an, deshalb verschieben es neue Kantennummern nicht."""
    b = rm.Bau(doc, "G10_Massstrecken", "10 Maßstrecken und Räder der Zeichnung")
    o = "0 mm"

    def strecke(name, a, e):
        b.neu("Part::Line", "S_" + name, X1=a[0], Y1=a[1], Z1=a[2], X2=e[0], Y2=e[1], Z2=e[2])

    # Blatt 1, Zusammenbau in Einbaulage
    ya, r = "y_rad_v + rad_b / 2", "rad_d / 2"
    strecke("radstand_v", ("x_mitte", ya, o), ("x_vorn", ya, o))
    strecke("radstand_h", ("x_hinten", ya, o), ("x_mitte", ya, o))
    strecke("laenge", (f"x_hinten - {r}", ya, "z_achse"), (f"x_vorn + {r}", ya, "z_achse"))
    strecke("x_gelenk", (o, ya, "z_dreh"), ("x_gelenk", ya, "z_gelenk"))
    strecke("z_gelenk", ("x_gelenk", ya, o), ("x_gelenk", ya, "z_gelenk"))
    strecke("z_dreh", (o, ya, o), (o, ya, "z_dreh"))
    strecke("z_deck", ("x_deck", ya, o), ("x_deck", ya, "z_deck"))                         # das Chassis steht um nick geneigt, Bezug ist seine Mitte
    strecke("boden_frei", ("x_heck", ya, o), ("x_heck", ya, "z_heck"))
    strecke("hoehe", ("x_oben", o, o), ("x_oben", o, "z_oben"))
    strecke("nick_a", ("x_deck", ya, "z_deck"), ("x_deck + 60 mm * cos(nick)", ya, "z_deck + 60 mm * sin(nick)"))
    strecke("nick_b", ("x_deck", ya, "z_deck"), ("x_deck + 60 mm", ya, "z_deck"))
    strecke("rad_d", ("x_hinten", ya, o), ("x_hinten", ya, "rad_d"))
    strecke("spur_v", ("x_vorn", "-y_rad_v", o), ("x_vorn", "y_rad_v", o))
    strecke("spur_h", ("x_hinten", "-y_rad_h", o), ("x_hinten", "y_rad_h", o))
    strecke("breite", ("x_vorn", f"-({ya})", "z_achse"), ("x_vorn", ya, "z_achse"))
    strecke("balken_l", ("x_balken", "-balken_l / 2", "z_balken"), ("x_balken", "balken_l / 2", "z_balken"))
    strecke("balken_x", (o, o, "z_balken"), ("x_balken", o, "z_balken"))
    strecke("panel_l", ("x_oben - panel_l * cos(nick)", "-panel_l / 2", "z_oben"), ("x_oben - panel_l * cos(nick)", "panel_l / 2", "z_oben"))
    # Blatt 2, Rocker und Bogie im eigenen Rahmen
    q = "lochabstand / 2"
    m1, m2 = (f"-motor_u - cos(motor_w0) * {q}", o, f"-motor_w + sin(motor_w0) * {q}"), (f"-motor_u + cos(motor_w0) * {q}", o, f"-motor_w - sin(motor_w0) * {q}")
    null, mitte = (o, o, o), ("-motor_u", o, "-motor_w")
    strecke("arm_v", null, ("arm_v", o, o))
    strecke("motor_u", mitte, null)
    strecke("motor_w", mitte, null)
    strecke("koppel_u", ("-koppel_u", o, "koppel_w"), null)
    strecke("koppel_w", ("-koppel_u", o, "koppel_w"), null)
    strecke("lochabstand", m1, m2)
    strecke("waagrecht", m1, (f"{m1[0]} + 20 mm", o, m1[2]))
    strecke("arm_b", ("arm_v / 2", o, "-arm_b / 2"), ("arm_v / 2", o, "arm_b / 2"))
    strecke("nase", ("arm_v", o, o), ("arm_v + nase", o, "arm_b / 2"))
    strecke("bogen_u1", null, ("bogen_u1", o, "-arm_b / 2"))
    strecke("bogen_u2", null, ("bogen_u2", o, "-arm_b / 2"))
    strecke("rocker_blech", ("arm_v + nase", o, o), ("arm_v + nase", "blech", o))
    strecke("bogie_arm_v", null, ("bogie_arm", o, "bogie_loch"))
    strecke("bogie_arm_m", ("-bogie_loch", o, "-bogie_arm"), null)
    strecke("bogie_loch", ("bogie_arm", o, o), ("bogie_arm", o, "bogie_loch"))
    strecke("bogie_lochabstand", ("bogie_arm", o, "bogie_loch"), ("bogie_arm", o, "bogie_loch + lochabstand"))
    strecke("bogie_loch_m", ("-bogie_loch - lochabstand", o, "-bogie_arm"), ("-bogie_loch", o, "-bogie_arm"))
    strecke("bogie_loch_m0", ("-bogie_loch", o, "-bogie_arm"), (o, o, "-bogie_arm"))
    strecke("bogie_arm_b", ("bogie_arm - arm_b / 2", o, "bogie_loch"), ("bogie_arm + arm_b / 2", o, "bogie_loch"))
    strecke("bogie_blech", ("bogie_arm + arm_b / 2", o, o), ("bogie_arm + arm_b / 2", "blech", o))
    # Blatt 3, Chassis im eigenen Rahmen
    L, B = "chassis_l / 2", "chassis_b / 2"
    strecke("chassis_l", (f"-{L}", o, "-front_h"), (L, o, "-front_h"))
    strecke("oben_l", ("-oben_l / 2", o, o), ("oben_l / 2", o, o))
    strecke("seite_l", ("-seite_l / 2", B, "-seite_h"), ("seite_l / 2", B, "-seite_h"))
    strecke("front_h", (L, o, "-front_h"), (L, o, o))
    strecke("seite_h", ("-seite_l / 2", B, "-seite_h"), ("-seite_l / 2", B, o))
    strecke("schraeg_h", (f"-{L}", o, "-schraeg_h"), (f"-{L}", o, o))
    strecke("achse_x", ("-achse_x", B, "-achse_t"), (o, B, "-achse_t"))
    strecke("achse_t", ("-achse_x", B, "-achse_t"), ("-achse_x", B, o))
    strecke("halter_loch", ("-achse_x - halter_loch / 2", B, "-achse_t"), ("-achse_x + halter_loch / 2", B, "-achse_t"))
    strecke("chassis_b", (L, f"-{B}", "-front_h"), (L, B, "-front_h"))
    strecke("us_abstand", (L, "-us_abstand / 2", "-us_t"), (L, "us_abstand / 2", "-us_t"))
    strecke("us_t", (L, "us_abstand / 2", "-us_t"), (L, "us_abstand / 2", o))
    strecke("fase", (L, f"-{B}", "-front_h"), (L, f"-{B} + fase", "-front_h + fase"))
    for n, a, e in (("saeule_x", "HL", "VL"), ("saeule_y", "HR", "HL")):
        strecke(n, (f"<<Loecher>>.Saeule_{a}_x", f"<<Loecher>>.Saeule_{a}_y", o), (f"<<Loecher>>.Saeule_{e}_x", f"<<Loecher>>.Saeule_{e}_y", o))
    strecke("saeule_mitte", ("<<Loecher>>.Saeule_VL_x", B, o), (o, B, o))
    strecke("balken_mitte", (o, o, o), ("balken_x", o, o))
    # Vollkreise zu den Bögen des Rockers: An Teilbögen setzt TechDraw den Pfeil auf die falsche Seite
    w1 = "-arm_b / 2 - bogen_r1"
    w2 = f"({w1} - sqrt(pow(bogen_r2 - bogen_r1; 2) - pow(bogen_u2 - bogen_u1; 2)))"
    for name, radius, u, w in (("bogen_r1", "bogen_r1", "bogen_u1", w1), ("bogen_r2", "bogen_r2", "bogen_u2", w2), ("bogen_r3", "bogen_r2 + arm_b", "bogen_u2", w2)):
        k = b.neu("Part::Circle", "S_" + name)
        k.Placement.Rotation = App.Rotation(V(1, 0, 0), 90)
        rm.setz(k, Radius=radius, x=u, z=w)
    # Räder ohne Profilstollen: Hüllzylinder mit Bohrung, sonst wird die Ansicht unlesbar
    huelle = b.schnitt("Rad_vereinfacht", doc.Profil_Huelle, doc.Reifen_Bohrung)
    for n, x, y in (("V", "x_vorn", "y_rad_v"), ("M", "x_mitte", "y_rad_v"), ("H", "x_hinten", "y_rad_h")):
        for seite, vz in (("L", ""), ("R", "-")):
            z = b.neu("App::Link", f"Zeichnungsrad_{n}{seite}")
            z.LinkedObject = huelle
            rm.setz(z, x=x, y=f"{vz}{y}", z="z_achse")
    doc.recompute()


STUECKLISTE = [
    ("1", "1", "<<Chassis, Platte A>>"), ("2", "2", "<<Halter, Platte B>>"), ("3", "2", "<<Rocker, Platte D (Blatt 2)>>"), ("4", "2", "<<Bogie, Platte F (Blatt 2)>>"),
    ("5", "1", "<<Ausgleichsbalken, Platte E>>"), ("6", "2", "<<Koppel, Platte C>>"), ("7", "6", "<<Getriebemotor 1:120>>"),
    ("8", "6", "<<Rad Ø%d × >> % (<<Masse>>.rad_d / 1 mm) + <<%d>> % (<<Masse>>.rad_b / 1 mm)"), ("9", "1", "<<Solarpanel %d × >> % (<<Masse>>.panel_l / 1 mm) + <<%d>> % (<<Masse>>.panel_l / 1 mm)"),
    ("10", "4", "<<Säule, 2 Abstandsbolzen, %d mm>> % (<<Masse>>.saeule_h / 1 mm)"), ("11", "1", "<<R3-Board mit Shield>>"), ("12", "1", "<<Kameramodul ESP32-CAM mit Adapter>>"),
    ("13", "1", "<<Ultraschallsensor HC-SR04, Platte G>>"), ("14", "2", "<<Infrarotmodul>>"), ("15", "1", "<<Akkupack, unter der Deckfläche>>"),
    ("16", "1", "<<Kamerahalter, Platten H und I, Servo>>"), ("17", "1", "<<Beschleunigungssensor GY-521>>"), ("18", "1", "<<Bodenplatte, Acryl>>"), ("19", "2", "<<RGB-Leiste, innen am Seitenblech>>"),
    ("20", "1", "<<Panelhalter, Platten J, K und L>>"),
]


def blatt_tabellen(doc):
    def tabelle(name, zeilen, breiten):
        t = doc.addObject("Spreadsheet::Sheet", name)
        for n, zeile in enumerate(zeilen, 1):
            for s, w in zip("ABCDE", zeile):
                t.set(f"{s}{n}", w)
        ende = "ABCDE"[len(breiten) - 1]
        for s, w in zip("ABCDE", breiten):
            t.setColumnWidth(s, w)
        t.setStyle(f"A1:{ende}1", "bold")
        t.setAlignment(f"A1:{ende}{len(zeilen)}", "left|vcenter")
        for z in range(1, len(zeilen) + 1):
            t.setRowHeight(str(z), 20)
        return t
    tabelle("Stueckliste", [("Pos.", "Menge", "Benennung")] + [(p, m, "=" + t) for p, m, t in STUECKLISTE], (40, 52, 250))
    tabelle("Kennwerte", [("Merkmal", "Wert aus dem Modell"), ("Werkstoff", "Aluminiumblech, Legierung unbekannt"), ("Blechdicke", "=<<Masse>>.blech"), ("Löcher für M3 Ø", "=<<Masse>>.bohrung"),
                          ("Armbreite", "=<<Masse>>.arm_b"), ("Außenradien", "=<<Masse>>.arm_b / 2"), ("Innenradien Motorarme", "=<<Masse>>.innen_r"), ("Kehlen am oberen Auge", "=<<Masse>>.kehle_r"),
                          ("Neigung im Einbau", "=<<Lage>>.neigung")], (170, 250))
    def mm(tab, feld):
        return f"=<<{tab}>>.{feld}"

    def lesbar(n):
        return n.replace("Saeule", "Säule").replace("_", " ")
    tabelle("Bohrbild", [("Loch", "x", "y", "Ø")] + [(lesbar(n), mm("Loecher", n + "_x"), mm("Loecher", n + "_y"), mm("Loecher", n + "_d")) for n, *_ in rm.LOECHER], (88, 72, 72, 62))
    tabelle("Oeffnungsliste", [("Öffnung", "x", "y", "in x", "in y")] + [(lesbar(n), *(mm("Oeffnungen", f"{n}_{k}") for k in "xylb")) for n, *_ in rm.OEFFNUNGEN], (70, 72, 72, 66, 66))
    doc.recompute()


# ------------------------------------------------------------------ Blätter
class Blatt:
    def __init__(self, doc, name, titel, nr, massstab):
        self.doc = doc
        self.b = doc.addObject("TechDraw::DrawPage", name)
        self.b.Label = f"Zeichnung {nr} · {titel}"
        v = doc.addObject("TechDraw::DrawSVGTemplate", "Vorlage_" + name)
        v.Template = VORLAGE
        self.b.Template = v
        self.b.ProjectionType = next(w for w in self.b.getEnumerationsOfProperty("ProjectionType") if w.lower().startswith("first"))
        t = v.EditableTexts
        t.update({"page_number": f"{nr} / {len(BLAETTER)}", "fc-date": STAND, "Sachnummer": f"{NUMMER}-{nr}", "projekt": "Rocker-Bogie · Lernmodell", "document_type": "Studie",
                  "Genehmiger": "ungeprüft", "author_name": "KI-gestützt", "owner_1": "unger-robotics", "drawing_title": titel, "fc-sc": massstab})
        v.EditableTexts = t
        doc.recompute()
        self.b.ViewObject.doubleClicked()             # Blatt öffnen, sonst fehlt im PDF das Schriftfeld
        warte()

    def ansicht(self, name, titel, quellen, blick, rechts, x, y, massstab=1.0, verdeckt=False, dick=0.35):
        o = self.doc.addObject("TechDraw::DrawViewPart", name)
        self.b.addView(o)
        o.Label, o.Source, o.Direction, o.XDirection = titel, quellen, V(*blick), V(*rechts)
        o.ScaleType, o.Scale, o.X, o.Y = "Custom", massstab, x, y
        o.HardHidden, o.SmoothVisible, o.SeamVisible = verdeckt, False, False
        self.doc.recompute()
        warte(bis=lambda: len(o.getVisibleEdges()) > 0)
        o.ViewObject.LineWidth, o.ViewObject.HiddenWidth, o.ViewObject.ArcCenterMarks = dick, 0.18, False
        return o

    def mass(self, a, name, art, x, y, text="%.1w", klammer=False, strecke=None, kanten=None):
        """Maß an der Strecke S_<strecke oder name>; kanten = [(Objekt, "EdgeN"), …] für Durchmesser, Radius und Winkel."""
        d = self.doc.addObject("TechDraw::DrawViewDimension", "Mass_" + name)
        d.Type = art
        kanten = kanten or [(self.doc.getObject("S_" + (strecke or name)), "Edge1")]
        d.References2D = [(a, "")] * len(kanten)
        d.References3D = kanten
        d.MeasureType = "Projected"                   # „True“ gäbe den räumlichen Abstand statt x oder y
        self.b.addView(d)
        d.FormatSpec, d.Arbitrary, d.X, d.Y = f"({text})" if klammer else text, False, x, y
        d.ViewObject.Font, d.ViewObject.Fontsize, d.ViewObject.Arrowsize, d.ViewObject.LineWidth = SCHRIFT, 3.5, 2.5, 0.18
        return d

    def text(self, name, zeilen, x, y, groesse=3.5):
        t = self.doc.addObject("TechDraw::DrawViewAnnotation", "Text_" + name)
        self.b.addView(t)
        t.Text, t.Font, t.TextSize, t.X, t.Y = zeilen, SCHRIFT, groesse, x, y
        return t

    def position(self, a, nr, ausdruck_x, ausdruck_y, x, y):
        """Positionsnummer; der Zielpunkt folgt dem Modell, gemessen ab Mitte der Ansicht."""
        p = self.doc.addObject("TechDraw::DrawViewBalloon", f"Pos_{nr}")
        p.SourceView, p.Text, p.BubbleShape, p.EndType = a, str(nr), "Circular", "Dot"
        self.b.addView(p)
        p.setExpression("OriginX", rm.a(ausdruck_x))
        p.setExpression("OriginY", rm.a(ausdruck_y))
        p.X, p.Y = x / a.Scale, y / a.Scale                              # FreeCAD misst hier in Modellmaß
        p.ViewObject.Font, p.ViewObject.Fontsize, p.ViewObject.LineWidth = SCHRIFT, 3.5, 0.18
        return p

    def tabelle(self, blattname, ende, x, y, groesse=3.0):
        o = self.doc.addObject("TechDraw::DrawViewSpreadsheet", "Tab_" + blattname)
        self.b.addView(o)
        o.Source, o.CellStart, o.CellEnd, o.Font, o.TextSize, o.LineWidth, o.X, o.Y = self.doc.getObject(blattname), "A1", ende, SCHRIFT, groesse * 3.78, 0.35, x, y
        return o


VON_LINKS, VON_VORN, VON_OBEN = ((0, 1, 0), (-1, 0, 0)), ((1, 0, 0), (0, 1, 0)), ((0, 0, 1), (-1, 0, 0))


def zusammenbau(doc):
    b = Blatt(doc, "Blatt1", "Mars-Rover, Zusammenbau", 1, "1 : 2")
    alle = [o for o in rm.teile(doc, False) if not o.Name.endswith(("_Reifen_L", "_Reifen_R", "_Profil_L", "_Profil_R"))]
    alle += [doc.getObject(f"Zeichnungsrad_{n}{s}") for n in "VMH" for s in "LR"]
    seite = b.ansicht("Vorderansicht", "Linke Fahrzeugseite", alle, *VON_LINKS, 125, 235, 0.5)
    vorn = b.ansicht("Seitenansicht", "Ansicht von vorn", alle, *VON_VORN, 312, 235, 0.5)
    oben = b.ansicht("Draufsicht", "Draufsicht", alle, *VON_OBEN, 125, 100, 0.5)
    b.ansicht("Raumbild", "Räumliche Ansicht", alle, (1.1, 0.9, 0.62), (-0.9, 1.1, 0), 267, 128, 0.23, dick=0.25)
    b.mass(seite, "radstand_v", "DistanceX", -28, -53)
    b.mass(seite, "radstand_h", "DistanceX", 28, -53)
    b.mass(seite, "laenge", "DistanceX", 0, -61, klammer=True)
    b.mass(seite, "x_gelenk", "DistanceX", -9, 49)
    b.mass(seite, "z_gelenk", "DistanceY", -84, -26)
    b.mass(seite, "z_dreh", "DistanceY", 95, -20)
    b.mass(seite, "z_deck", "DistanceY", 103, -16)
    b.mass(seite, "hoehe", "DistanceY", 111, 0, klammer=True)
    b.mass(seite, "boden_frei", "DistanceY", 87, -26, klammer=True)
    b.mass(seite, "rad_d", "DistanceY", 80, -34, "Ø%.1w")
    b.mass(vorn, "spur_v", "DistanceX", 0, -52)
    b.mass(vorn, "breite", "DistanceX", 0, -60, klammer=True)
    b.mass(oben, "spur_h", "DistanceY", 88, 0)
    b.mass(oben, "balken_l", "DistanceY", -96, 0)
    b.mass(oben, "balken_x", "DistanceX", 0, -72)
    b.mass(oben, "panel_l", "DistanceY", 80, 0)
    b.mass(seite, "nick", "Angle", -54, 14, "%.1w", kanten=[(doc.S_nick_a, "Edge1"), (doc.S_nick_b, "Edge1")])

    def x(a):
        return f"(x_vorn + x_hinten) / 2 - ({a})"

    def z(a):
        return f"({a}) - z_oben / 2"

    def am_chassis(u, w):
        """Punkt im Chassisrahmen (u nach vorn, w nach oben ab Mitte der Deckfläche) in Einbaulage."""
        return f"x_deck + ({u}) * cos(nick) - ({w}) * sin(nick)", f"z_deck + ({u}) * sin(nick) + ({w}) * cos(nick)"
    for nr, (px, pz), bx, by in ((1, am_chassis("chassis_l / 2", "-25 mm"), -72, 4), (3, ("-0.465 * arm_v", "z_dreh - 0.166 * arm_v"), 28, -27), (4, ("x_gelenk + 9 mm", "z_gelenk - 9 mm"), -28, -36), (10, am_chassis("-3 mm - saeule_x", "44 mm"), 62, 32),
                                 (11, am_chassis("-30 mm", "20 mm"), 20, 34), (12, am_chassis("95 mm", "52 mm"), -60, 40), (14, am_chassis("76 mm", "9 mm"), -66, 27), (16, am_chassis("60 mm", "52 mm"), -14, 37), (17, am_chassis("27.3 mm", "14 mm"), -14, 27.5),
                                 (18, am_chassis("78 mm", "-blech - acryl_t - acryl_h / 2"), -74, -7), (20, am_chassis("-3 mm", "saeule_h + blech / 2"), 40, 35)):
        b.position(seite, nr, x(px), z(pz), bx, by)
    for nr, px, py, bx, by in ((7, "x_vorn - 12 mm", "-y_bogie - 10 mm", -72, 18), (8, "x_vorn", "y_rad_v", -86, -38), (9, "x_deck - 40 mm", "-40 mm", 70, 34)):
        b.position(oben, nr, x(px), f"-({py})", bx, by)
    for nr, py, pz, bx, by in ((2, "chassis_b / 2 + halter_a / 2", "z_dreh", 66, 2), (5, "balken_l / 4", "z_balken + blech / 2", 58, 28), (6, "-y_rocker - 6 mm", "z_balken - 1.2 mm", -62, 24), (13, "0 mm", am_chassis("chassis_l / 2", "-us_t")[1], 0, -32)):
        b.position(vorn, nr, py, z(pz), bx, by)
    b.tabelle("Stueckliste", f"C{len(STUECKLISTE) + 1}", 362, 110)
    b.text("Bezug", ["Bezug A: Fahrbahn, z = 0", "Bezug B: Längsmittelebene, y = 0", "Bezug C: Rocker-Achse, x = 0", "Höhe der Deckfläche in Chassismitte", "Maße in Klammern sind Hilfsmaße", "Nennbreite mit 37 mm je Rad, Profil vereinfacht"], 268, 76, 3.0)
    return b


def einzelteile(doc):
    b = Blatt(doc, "Blatt2", "Rocker und Bogie", 2, "1 : 1")
    ro = b.ansicht("Rocker_Ansicht", "Rocker, Platte D", [doc.V_Rocker], *VON_LINKS, 134, 212)
    rk = b.ansicht("Rocker_Kante", "Rocker, Kante", [doc.V_Rocker], *VON_OBEN, 134, 118)
    bo = b.ansicht("Bogie_Ansicht", "Bogie, Platte F", [doc.V_Bogie], *VON_LINKS, 318, 208)
    bk = b.ansicht("Bogie_Kante", "Bogie, Kante", [doc.V_Bogie], *VON_OBEN, 318, 128)
    b.mass(ro, "arm_v", "DistanceX", -34, 56)
    b.mass(ro, "motor_u", "DistanceX", 41, 56)
    b.mass(ro, "motor_w", "DistanceY", 104, -4)
    b.mass(ro, "koppel_u", "DistanceX", 8, 64)
    b.mass(ro, "koppel_w", "DistanceY", 44, 32)
    b.mass(ro, "lochabstand", "Distance", 78, -56)
    b.mass(ro, "arm_b", "DistanceY", -30, 25)
    b.mass(ro, "nase", "DistanceX", -84, 46)
    b.mass(ro, "bogen_u1", "DistanceX", -2, 7)
    b.mass(ro, "bogen_u2", "DistanceX", -12, -3)
    for name, x, y, text, klammer in (("bogen_r1", 1, -18, "R%.1w", False), ("bogen_r2", 14, -34, "R%.1w", False), ("bogen_r3", 78, 12, "R%.1w", True)):
        b.mass(ro, name, "Radius", x, y, text, klammer, kanten=[(doc.getObject("S_" + name), "Edge1")])
    b.mass(ro, "motor_w0", "Angle", 38, -38, "%.1w", kanten=[(doc.S_lochabstand, "Edge1"), (doc.S_waagrecht, "Edge1")])
    b.mass(ro, "rocker_loch", "Diameter", -62, 0, "5× Ø%.1w", kanten=[(doc.Rocker_Loch_Bogie, "Edge2")])
    b.mass(rk, "rocker_blech", "DistanceY", -100, 0)
    b.mass(bo, "bogie_arm_v", "DistanceX", -21, 50)
    b.mass(bo, "bogie_arm_m", "DistanceY", 50, -21)
    b.mass(bo, "bogie_loch", "DistanceY", -50, 12)
    b.mass(bo, "bogie_lochabstand", "DistanceY", -50, 25)
    b.mass(bo, "bogie_loch_m0", "DistanceX", 12, -50)
    b.mass(bo, "bogie_loch_m", "DistanceX", 26, -50)
    b.mass(bo, "bogie_arm_b", "DistanceX", -34, 58)
    b.mass(bo, "bogie_loch_d", "Diameter", 14, 24, "5× Ø%.1w", kanten=[(doc.Bogie_Loch_Gelenk, "Edge2")])
    b.mass(bk, "bogie_blech", "DistanceY", -50, 0)
    b.tabelle("Kennwerte", "B9", 92, 58)
    b.text("Rocker", ["Pos. 3 · Rocker, Platte D, 2 Stück", "links wie gezeichnet, rechts spiegelbildlich"], 76, 92, 3.5)
    b.text("Bogie", ["Pos. 4 · Bogie, Platte F, 2 Stück", "links wie gezeichnet, rechts spiegelbildlich", "im Einbau um 45° gedreht"], 318, 100, 3.5)
    b.text("Hinweis", ["Bezug C: Loch senkrecht unter dem Auge", "Eigene Kontur für den Modellversuch", "Nicht für die Fertigung freigegeben"], 200, 72, 3.0)
    return b


def chassis(doc):
    b = Blatt(doc, "Blatt3", "Chassis, Platte A", 3, "1 : 1")
    p = [doc.V_Chassis]
    seite = b.ansicht("Chassis_Seite", "Linke Seite", p, *VON_LINKS, 140, 243)
    vorn = b.ansicht("Chassis_Vorn", "Front", p, *VON_VORN, 322, 243)
    oben = b.ansicht("Chassis_Oben", "Deckfläche", p, *VON_OBEN, 140, 134)
    b.mass(seite, "oben_l", "DistanceX", 0, 29)
    b.mass(seite, "seite_l", "DistanceX", 0, -28)
    b.mass(seite, "chassis_l", "DistanceX", 0, -36)
    b.mass(seite, "front_h", "DistanceY", -98, 0)
    b.mass(seite, "seite_h", "DistanceY", 107, 6)
    b.mass(seite, "schraeg_h", "DistanceY", 98, 16)
    b.mass(seite, "achse_x", "DistanceX", 7, -6)
    b.mass(seite, "achse_t", "DistanceY", 42, 12)
    b.mass(seite, "halter_loch", "DistanceX", 14, 12)
    b.mass(seite, "seite_loch", "Diameter", -34, -17, "3× Ø%.1w", kanten=[(doc.Seite_V, "Edge2")])
    b.mass(vorn, "chassis_b", "DistanceX", 0, -28)
    b.mass(vorn, "us_abstand", "DistanceX", 0, 6)
    b.mass(vorn, "us_t", "DistanceY", 54, 6)
    b.mass(vorn, "us_d", "Diameter", -36, 6, "2× Ø%.1w", kanten=[(doc.US_R, "Edge2")])
    b.mass(vorn, "fase", "DistanceX", -62, -34, "%.1w × 45°")
    b.mass(oben, "saeule_x", "DistanceX", 35, 54)
    b.mass(oben, "saeule_mitte", "DistanceX", 2, 54)
    b.mass(oben, "saeule_y", "DistanceY", 97, 0)
    b.mass(oben, "balken_mitte", "DistanceX", -12, -53)
    b.tabelle("Bohrbild", f"D{len(rm.LOECHER) + 1}", 300, 152)
    b.tabelle("Oeffnungsliste", f"E{len(rm.OEFFNUNGEN) + 1}", 357, 81)
    b.text("Achsen", ["Tabellen: x ab Chassismitte in Fahrtrichtung (im Blatt nach links),", "y ab Längsmitte nach links (im Blatt nach unten), Maße in mm"], 100, 68, 3.0)
    b.text("Blech", ["Aluminiumblech, Dicke siehe Blatt 2", "Kanten ohne Biegeradius, Schlitzenden der Deckfläche eckig gezeichnet", "Lochlagen nach Z0112V11 angenähert, Lüftung frei gewählt"], 92, 48, 3.0)
    return b


def massliste(doc):
    """Maßzahlen, wie sie auf den Blättern stehen."""
    return {o.Name[5:]: round(o.getRawValue(), 4) for o in doc.Objects if o.TypeId == "TechDraw::DrawViewDimension"}


SOLL = {                                              # Maß der Zeichnung = Formel aus dem Modell, zur Kontrolle nach jeder Ableitung
    "radstand_v": "x_vorn - x_mitte", "radstand_h": "x_mitte - x_hinten", "laenge": "x_vorn - x_hinten + rad_d", "hoehe": "z_oben", "boden_frei": "z_heck", "spur_v": "2 * y_rad_v",
    "spur_h": "2 * y_rad_h", "breite": "2 * y_rad_v + rad_b", "balken_x": "x_balken", "bogen_r3": "bogen_r2 + arm_b", "rocker_loch": "bohrung", "bogie_loch_d": "bohrung",
    "rocker_blech": "blech", "bogie_blech": "blech", "bogie_arm_v": "bogie_arm", "bogie_arm_m": "bogie_arm", "bogie_lochabstand": "lochabstand", "bogie_loch_m0": "bogie_loch", "bogie_loch_m": "lochabstand",
    "bogie_arm_b": "arm_b", "seite_loch": "bohrung", "balken_mitte": "balken_x", "saeule_mitte": "3 mm",
}


def massfehler(doc):
    """Vergleicht jede Maßzahl der Blätter mit dem Wert aus dem Modell. Leere Liste heißt: alles stimmt."""
    aus = []
    for name, ist in massliste(doc).items():
        soll = doc.Masse.evalExpression(rm.a(SOLL.get(name, name)))
        soll = float(getattr(soll, "Value", soll))
        if abs(ist - soll) > 2e-3:
            aus.append(f"{name}: Blatt {ist}, Modell {soll:.4f}")
    return aus


def inhalt_zeigen(doc):
    """Blendet Ansichten, Maße und Texte ein. FreeCAD blendet sie mit dem Blatt aus, das Blatt bliebe beim nächsten Öffnen leer."""
    for name in BLAETTER:
        for o in doc.getObject(name).Views:
            o.ViewObject.Visibility = False                              # nur ein Wechsel lädt die Ansicht wirklich
            o.ViewObject.Visibility = True


def blaetter_rechnen(doc):
    """Rechnet alle Ansichten neu und wartet, bis TechDraw im Hintergrund fertig ist. Erst dann stimmen die Maßzahlen."""
    ansichten = [o for o in doc.Objects if o.TypeId == "TechDraw::DrawViewPart"]
    for name in BLAETTER:
        doc.getObject(name).ViewObject.Visibility = True
    inhalt_zeigen(doc)
    for o in ansichten:
        o.touch()
    doc.recompute()
    warte(0.5)
    warte(bis=lambda: all(len(o.getVisibleEdges()) > 0 for o in ansichten))
    for o in doc.Objects:
        if o.TypeId == "TechDraw::DrawViewDimension":
            o.touch()
    doc.recompute()
    warte(bis=lambda: all(massliste(doc).values()))
    if falsch := massfehler(doc):
        raise RuntimeError("Maßzahlen passen nicht zum Modell: " + "; ".join(falsch))


def pdf(doc, ziel):
    """Gibt alle Blätter in eine PDF-Datei aus."""
    blaetter_rechnen(doc)
    with tempfile.TemporaryDirectory() as t:
        teile = []
        for name in BLAETTER:
            teile.append(os.path.join(t, name + ".pdf"))
            TechDrawGui.exportPageAsPdf(doc.getObject(name), teile[-1])
            warte()
            if os.path.getsize(teile[-1]) < 35000:                       # Keine leeren Blätter zulassen
                raise RuntimeError(f"{name} ist leer ausgegeben worden")
        qpdf = shutil.which("qpdf") or "/opt/homebrew/bin/qpdf"
        subprocess.run([qpdf, "--empty", "--pages", *teile, "--", ziel], check=True)
        subprocess.run([qpdf, "--check", ziel], check=True)


def aufraeumen(doc):
    """Beim Öffnen soll nur der Rover sichtbar sein."""
    rm.aussehen(doc)
    for o in doc.Objects:
        if o.ViewObject and (o.TypeId.startswith("Fem::") or o.isDerivedFrom("Fem::FemMeshObject") or o.isDerivedFrom("Fem::FemResultObject") or o.isDerivedFrom("TechDraw::DrawPage")):
            o.ViewObject.Visibility = False
    inhalt_zeigen(doc)


def speichern(doc, ziel):
    App.ParamGet("User parameter:BaseApp/Preferences/Document").SetBool("CreateBackupFiles", False)      # gilt nur im Profil von bauen.py
    doc.saveAs(os.path.join(ziel, rm.NAME + ".FCStd"))


def neu(ziel, melde):
    """Legt Modell und Zeichnungsblätter einmalig an."""
    doc = rm.baue()
    massstrecken(doc)
    blatt_tabellen(doc)
    for f in (zusammenbau, einzelteile, chassis):
        f(doc)
        melde(f.__name__)
    aufraeumen(doc)
    speichern(doc, ziel)
    melde(f"{rm.NAME}.FCStd angelegt, {len(doc.Objects)} Objekte")


def ableiten(ziel, melde):
    """Öffnet die FCStd und leitet FEM-Ergebnis, PDF, STEP und Netze daraus ab."""
    t0 = time.time()
    doc = rm.oeffne(ziel)
    with tempfile.TemporaryDirectory() as t:
        erg = rf.alles(doc, t)
    melde(f"FEM {time.time() - t0:.1f} s")
    pdf(doc, os.path.join(ziel, rm.NAME + "-Zeichnung-A3.pdf"))
    melde(f"PDF {time.time() - t0:.1f} s")
    import ImportGui
    ImportGui.export([o for o in rm.teile(doc, False)], os.path.join(ziel, rm.NAME + ".step"))
    melde(f"STEP {time.time() - t0:.1f} s")
    netze = rn.schreibe(doc, os.path.join(ziel, "Quellen", "netze.json"))
    aufraeumen(doc)
    speichern(doc, ziel)
    with open(os.path.join(ziel, "FEM", "Ergebnis.json"), "w", encoding="utf-8") as f:
        json.dump({"kennung": rm.kennung(doc, "fem"), "bauteil": "Rocker links, Platte D", "faelle": erg, "masse_zeichnung": massliste(doc)}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    rn.stand_eintragen(ziel, doc, {rm.NAME + "-Zeichnung-A3.pdf": "geometrie", rm.NAME + ".step": "geometrie", "Quellen/netze.json": "anzeige", "FEM/Ergebnis.json": "ergebnis"})
    melde(f"fertig {time.time() - t0:.1f} s, {netze} Dreiecke · " + ", ".join(f"{f}: {k['vonMises_ungestoert_MPa']:.1f} MPa" for f, k in erg.items()))


if os.environ.get("PROTOKOLL"):
    QtCore.QLocale.setDefault(QtCore.QLocale(QtCore.QLocale.German))     # Maßzahlen mit Komma
    fehler = 0
    with open(os.environ["PROTOKOLL"], "w", encoding="utf-8") as prot:
        try:
            {"neu": neu, "ableiten": ableiten}[os.environ["SCHRITT"]](os.environ["ROVER"], lambda s: (prot.write(s + "\n"), prot.flush()))
        except Exception:
            prot.write(traceback.format_exc())
            fehler = 1
    with open(os.environ["PROTOKOLL"], encoding="utf-8") as prot:
        os.write(1, prot.read().encode())
    os.remove(os.environ["PROTOKOLL"])
    os._exit(fehler)
