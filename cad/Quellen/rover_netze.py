"""Schreibt die Geometrie des Modells als netze.json für Blender und Three.js und führt stand.json.

Jede Vorlage steht einmal als Dreiecksnetz in der Datei, jede Verknüpfung nur mit Lage, Farbe und Glied.
Es kommt nichts hinzu: Auch Fahrbahn, Hindernisse, Kraftpfeil und alle Gelenkpunkte stehen im FreeCAD-Modell.
"""
import hashlib
import json
import os

import MeshPart
import Part

import rover_modell as rm

FEIN = {"V_Reifen": 0.26, "V_Chassis": 0.3, "V_Rocker": 0.2, "V_Bogie": 0.2}


def netz(form, winkel):
    """Dreiecksnetz; winkel ist die größte Richtungsänderung je Segment in rad (0,4 = 16 Ecken je Kreis)."""
    m = MeshPart.meshFromShape(Shape=form, LinearDeflection=0.12, AngularDeflection=winkel, Relative=False)
    p, f = m.Topology
    return {"p": [round(c, 3) for v in p for c in (v.x, v.y, v.z)], "i": [i for d in f for i in d]}


def massen(doc):
    """Masse in g und Schwerpunkt je Glied. Kaufteile mit fester Masse, Blechteile aus Volumen mal Dichte."""
    glieder = {}
    for o in rm.teile(doc, False):
        if not o.Masse_g and o.Farbe != "alu" or o.Name.startswith("US_"):
            if not o.Masse_g:
                continue                              # Schrauben, Stecker und Leisten stecken in den Kaufteilen
        s = Part.getShape(o)
        g = o.Masse_g or s.Volume * rm.ALU_DICHTE
        c = s.CenterOfGravity if hasattr(s, "CenterOfGravity") else s.CenterOfMass
        e = glieder.setdefault(o.Glied, [0.0, 0.0, 0.0, 0.0])
        for i, w in enumerate((g, g * c.x, g * c.y, g * c.z)):
            e[i] += w
    return {k: {"g": round(m, 2), "ort": [round(q / m, 3) for q in (x, y, z)]} for k, (m, x, y, z) in glieder.items()}


def daten(doc):
    vorlagen, orte = {}, []
    for g in rm.GRUPPEN:
        for o in doc.getObject(g).Group:
            if o.TypeId != "App::Link":
                continue
            q = o.LinkedObject
            if q.Name not in vorlagen:
                vorlagen[q.Name] = netz(q.Shape, FEIN.get(q.Name.replace("_rechts", ""), 0.42))
            p = o.Placement
            orte.append({"name": o.Name, "gruppe": g[4:], "glied": o.Glied, "netz": q.Name, "farbe": o.Farbe, "ort": [round(c, 4) for c in p.Base], "quat": [round(c, 7) for c in p.Rotation.Q]})
    return {"kennung": rm.kennung(doc, "anzeige"), "einheit": "mm; x in Fahrtrichtung, y nach links, z nach oben; Fahrbahn z = 0, Rocker-Achse x = 0; quat = x, y, z, w",
            "masse": {z[0]: round(rm.mass(doc, z[0]), 6) for z in rm.MASSE}, "lage": {z[0]: round(rm.mass(doc, z[0]), 6) for z in rm.LAGE},
            "glieder": massen(doc), "farben": rm.FARBEN, "netze": vorlagen, "teile": orte}


def schreibe(doc, datei):
    d = daten(doc)
    with open(datei, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    return sum(len(d["netze"][t["netz"]]["i"]) // 3 for t in d["teile"])


# ------------------------------------------------------------------ Stand der abgeleiteten Dateien
def pruefsumme(datei):
    with open(datei, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def stand_eintragen(ziel, doc, dateien):
    """Merkt je abgeleiteter Datei, mit welchen Maßen sie entstanden ist."""
    pfad = os.path.join(ziel, "stand.json")
    stand = json.load(open(pfad, encoding="utf-8")) if os.path.exists(pfad) else {}
    for name, art in dateien.items():
        stand[name] = {"haengt_an": art, "kennung": rm.kennung(doc, art), "sha256": pruefsumme(os.path.join(ziel, name))}
    with open(pfad, "w", encoding="utf-8") as f:
        json.dump(stand, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
