"""Rechnet den Rocker (Platte D) unter den Radlasten, mit gmsh und CalculiX aus FreeCAD.

Rahmen: Ursprung in der Drehachse, x zum Bogie-Gelenk, y nach außen, z quer dazu nach oben. Die Last wirkt
senkrecht zur Fahrbahn, im Rahmen des Rockers also um den Winkel „neigung“ gedreht.

Zwei Lastfälle grenzen die Wirklichkeit ein:
  versatz   Radlast wirkt in der Radmitte, rund 50 mm neben dem Blech     Biegung und Verdrehung, maßgebend
  ebene     Radlast wirkt in der Blechebene                               untere Grenze zum Vergleich

Aufruf ohne Fenster:  freecadcmd rover_fem.py  mit der Umgebungsvariablen AUFTRAG = „netz <mm>“, Ausgabe nach ZIEL (JSON)
"""
import json
import math
import os
import shutil
import sys

import FreeCAD as App
import ObjectsFem

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import rover_modell as rm  # noqa: E402

V = App.Vector
RING = 0.3                                            # Höhe der Klemmringe im FEM-Körper, mm
FAELLE = {"versatz": "Last in Radmitte", "ebene": "Last in Blechebene"}
Q = "lochabstand / 2"
STELLEN = {                                           # Klemmstellen mit Lage im Rahmen des Rockers
    "Achse": ("0 mm", "0 mm"), "Bogie": ("arm_v", "0 mm"),
    "M1": (f"-motor_u - cos(motor_w0) * {Q}", f"-motor_w + sin(motor_w0) * {Q}"), "M2": (f"-motor_u + cos(motor_w0) * {Q}", f"-motor_w - sin(motor_w0) * {Q}"),
}
LASTEN = {                                            # Name: (Klemmstellen, Angriffspunkt längs und quer, seitliche Lage, Betrag)
    "Bogie": (("Bogie",), "arm_v", "0 mm", "y_rad_v", "last_bogie"),
    "Hinterrad": (("M1", "M2"), "rad_u", "rad_w", "y_rad_h", "last_rad"),
}


# ------------------------------------------------------------------ Körper für die FEM
def koerper(doc):
    """Rocker mit dünnen Klemmringen an Drehachse, Bogie-Gelenk und den zwei Motorschrauben."""
    b = rm.Bau(doc, "G08_FEM_Koerper", "08 FEM-Körper")
    teile = [doc.Rocker_roh]
    for n, (x, z) in STELLEN.items():
        teile.append(b.zylinder(f"Ring_innen_{n}", "klemm_d", f"{RING} mm", x, f"-{RING} mm", z, "y"))
        teile.append(b.zylinder(f"Ring_aussen_{n}", "klemm_d", f"{RING} mm", x, "blech", z, "y"))
    k = b.schnitt("Rocker_FEM", b.vereinigung("FEM_voll", teile), doc.Rocker_Werkzeuge)
    doc.recompute()
    if len(k.Shape.Solids) != 1 or not k.Shape.isValid():
        raise ValueError("FEM-Körper ist nicht zusammenhängend")
    return k


def orte(doc):
    """Mitten der Klemmstellen (x, z) in mm, abgelesen an den Ringen im Modell."""
    return {n: (doc.getObject(f"Ring_innen_{n}").Placement.Base.x, doc.getObject(f"Ring_innen_{n}").Placement.Base.z) for n in STELLEN}


def flaechen(doc):
    """Sucht die Stirnflächen der Klemmringe über ihre Lage, nicht über ihre Nummer."""
    t, wo = rm.mass(doc, "blech"), orte(doc)
    aus = {n: [] for n in STELLEN}
    for i, f in enumerate(doc.Rocker_FEM.Shape.Faces, 1):
        if f.Surface.TypeId != "Part::GeomPlane" or f.BoundBox.YLength > 1e-6 or min(abs(f.CenterOfMass.y + RING), abs(f.CenterOfMass.y - t - RING)) > 1e-6:
            continue
        n = min(wo, key=lambda n: math.hypot(f.CenterOfMass.x - wo[n][0], f.CenterOfMass.z - wo[n][1]))
        aus[n].append(f"Face{i}")
    if any(len(v) != 2 for v in aus.values()):
        raise ValueError(f"Klemmflächen unvollständig: {aus}")
    return aus


# ------------------------------------------------------------------ Analysen
def analyse(doc, fall):
    an = ObjectsFem.makeAnalysis(doc, f"FEM_{fall}")
    an.Label = f"FEM · {FAELLE[fall]}"
    w = ObjectsFem.makeMaterialSolid(doc, f"Werkstoff_{fall}")
    w.Label = "Werkstoff · Aluminiumblech"
    fest = ObjectsFem.makeConstraintFixed(doc, f"Einspannung_{fall}")
    fest.Label = "Einspannung an der Rocker-Achse"
    teile = [w, fest]
    for n, (_, x, z, y, betrag) in LASTEN.items():
        c = ObjectsFem.makeConstraintRigidBody(doc, f"Last_{n}_{fall}")
        c.Label = f"Last {n}"
        c.TranslationalModeX = c.TranslationalModeZ = "Load"
        rm.setz(c, **{"ReferenceNode.x": x, "ReferenceNode.z": z, "ReferenceNode.y": f"{y} - y_rocker" if fall == "versatz" else "blech / 2",
                      "ForceX": f"-{betrag} * sin(neigung)", "ForceZ": f"{betrag} * cos(neigung)"})
        teile.append(c)
    netz = ObjectsFem.makeMeshGmsh(doc, f"Netz_{fall}")
    netz.Shape, netz.ElementOrder = doc.Rocker_FEM, "2nd"
    rm.setz(netz, CharacteristicLengthMax="netz")
    lo = ObjectsFem.makeSolverCalculiXCcxTools(doc, f"CalculiX_{fall}")
    lo.AnalysisType, lo.GeometricalNonlinearity, lo.SplitInputWriter = "static", False, False
    for o in [lo, *teile, netz]:
        an.addObject(o)
    return an


def bezuege(doc, fall):
    """Setzt Klemmflächen und Werkstoff neu. Nach einer Maßänderung können sich die Flächennummern verschoben haben."""
    k, fl = doc.Rocker_FEM, flaechen(doc)
    doc.getObject(f"Einspannung_{fall}").References = [(k, tuple(fl["Achse"]))]
    for n, (stellen, *_) in LASTEN.items():
        doc.getObject(f"Last_{n}_{fall}").References = [(k, tuple(f for s in stellen for f in fl[s]))]
    doc.getObject(f"Netz_{fall}").HighOrderOptimize = "Optimization"     # sonst entarten gekrümmte Elemente an den Löchern
    doc.getObject(f"Werkstoff_{fall}").Material = {"Name": "Aluminiumblech, Legierung unbekannt", "YoungsModulus": f"{rm.mass(doc, 'e_modul'):.0f} MPa", "PoissonRatio": f"{rm.mass(doc, 'nu'):g}",
                                                    "Density": f"{rm.ALU_DICHTE * 1e6:.0f} kg/m^3", "YieldStrength": f"{rm.mass(doc, 'streck'):g} MPa"}
    doc.recompute()


# ------------------------------------------------------------------ Rechnen
def programm(name):
    stellen = [os.path.join(App.getHomePath(), "bin"), os.path.dirname(sys.executable), os.path.join(sys.prefix, "bin")]
    return next((p for p in (os.path.join(o, name) for o in stellen) if os.path.isfile(p)), None) or shutil.which(name)


def rechne(doc, an, ordner, fertiges_netz=None):
    """Vernetzt (oder übernimmt ein fertiges Netz), rechnet und legt das Ergebnis in die Analyse. Liefert Ergebnisobjekt, Netz und Pfad der .dat-Datei."""
    from femmesh.gmshtools import GmshTools
    from femtools import ccxtools
    einst = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Fem/")
    for gruppe, name in (("Gmsh", "gmsh"), ("Ccx", "ccx")):
        if not einst.GetGroup(gruppe).GetString(name + "BinaryPath"):
            einst.GetGroup(gruppe).SetBool("UseStandard" + name.capitalize() + "Location", False)
            einst.GetGroup(gruppe).SetString(name + "BinaryPath", programm(name))
    netz = next(o for o in an.Group if o.isDerivedFrom("Fem::FemMeshObject"))
    loeser = next(o for o in an.Group if o.isDerivedFrom("Fem::FemSolverObjectPython"))
    if fertiges_netz:
        netz.FemMesh = fertiges_netz
    else:
        fehler = GmshTools(netz).create_mesh()
        if netz.FemMesh.VolumeCount == 0:
            raise RuntimeError(f"Kein Netz: {fehler}")
    os.makedirs(ordner, exist_ok=True)
    f = ccxtools.FemToolsCcx(an, loeser)
    f.purge_results()
    f.update_objects()
    f.setup_working_dir(ordner)
    f.setup_ccx()
    if meldung := f.check_prerequisites():
        raise RuntimeError(meldung)
    f.write_inp_file()
    text = open(f.inp_file_name, encoding="utf-8").read()                # Lagerkräfte je Knoten mit ausgeben
    satz = next(o.Name for o in an.Group if o.Name.startswith("Einspannung_"))
    if f"NSET={satz}" not in text:
        raise RuntimeError(f"Knotensatz {satz} fehlt in der Eingabedatei")
    with open(f.inp_file_name, "w", encoding="utf-8") as d:
        d.write(text.replace("*END STEP", f"*NODE PRINT, NSET={satz}\nRF\n*END STEP"))
    if f.ccx_run():
        raise RuntimeError("CalculiX ist abgebrochen, siehe " + ordner)
    f.load_results()
    loeser.WorkingDir = ""                                               # sonst steht der Pfad dieses Rechners in der Datei
    for o in list(doc.Objects):
        if o.TypeId == "Fem::FemPostPipeline":                           # doppelte Ablage derselben Felder
            doc.removeObject(o.Name)
    erg = next(o for o in an.Group if o.isDerivedFrom("Fem::FemResultObject"))
    return erg, netz.FemMesh, os.path.splitext(f.inp_file_name)[0] + ".dat"


def auflager(datei, knoten):
    """Kraft (N) und Moment (Nmm) der Einspannung um die Rocker-Achse, aus den Knotenkräften."""
    import numpy as np
    kraft, moment, lesen = np.zeros(3), np.zeros(3), False
    for z in open(datei, encoding="ascii", errors="replace").read().splitlines():
        if "forces (fx,fy,fz)" in z:
            lesen = True
            continue
        w = z.split()
        if lesen and len(w) == 4 and w[0].isdigit():
            k = np.array([float(q) for q in w[1:]])
            p = knoten[int(w[0])]
            kraft += k
            moment += np.cross([p.x, p.y, p.z], k)
    return kraft, moment


def handrechnung(doc, fall):
    """Vergleichsspannung in der Mitte des vorderen Arms: Stab mit Rechteckquerschnitt, Biegung und Verdrehung."""
    F, tau, b, t = rm.mass(doc, "last_bogie"), math.radians(rm.mass(doc, "neigung")), rm.mass(doc, "arm_b"), rm.mass(doc, "blech")
    e = rm.mass(doc, "y_rad_v") - rm.mass(doc, "y_rocker") - t / 2 if fall == "versatz" else 0.0
    # Verdrehung des Rechtecks (Reihe nach Saint-Venant): größte Schubspannung in der Mitte der langen Seite
    n = [2 * i + 1 for i in range(6)]
    summe_i = sum(math.tanh(k * math.pi * b / (2 * t)) / k ** 5 for k in n)
    drillflaeche = b * t ** 3 / 3 * (1 - 192 * t / (math.pi ** 5 * b) * summe_i)
    schub = F * math.cos(tau) * e / drillflaeche * t * (1 - 8 / math.pi ** 2 * sum(1 / (k * k * math.cosh(k * math.pi * b / (2 * t))) for k in n))
    laengs = -F * math.sin(tau) / (b * t)
    biegung = F * math.sin(tau) * e / (b * t * t / 6)
    return {"schub_MPa": round(schub, 2), "biegung_quer_MPa": round(biegung, 2), "laengs_MPa": round(laengs, 2),
            "vonMises_MPa": round(math.sqrt((biegung + abs(laengs)) ** 2 + 3 * schub ** 2), 2)}


def kennwerte(doc, fall, erg, netz, dat):
    import numpy as np
    knoten = erg.Mesh.FemMesh.Nodes
    u = dict(zip(erg.NodeNumbers, erg.DisplacementVectors))
    vm = dict(zip(erg.NodeNumbers, erg.vonMises))
    wo, t, d = orte(doc), rm.mass(doc, "blech"), rm.mass(doc, "klemm_d")
    tau = math.radians(rm.mass(doc, "neigung"))
    hoch = np.array([-math.sin(tau), 0, math.cos(tau)])                  # senkrecht zur Fahrbahn, im Rahmen des Rockers

    def frei(p):                                                         # Abstand zu den Klemmstellen mindestens eine Blechdicke
        return all(math.hypot(p.x - x, p.z - z) > d / 2 + t for x, z in wo.values())

    ort = max((i for i in vm if frei(knoten[i])), key=vm.get)
    spitze = max(vm, key=vm.get)
    aus = {"fall": FAELLE[fall], "blech_mm": t, "netz_mm": rm.mass(doc, "netz"), "knoten": netz.NodeCount, "elemente": netz.VolumeCount,
           "vonMises_ungestoert_MPa": round(vm[ort], 2), "ort_mm": [round(c, 1) for c in knoten[ort]], "vonMises_spitze_MPa": round(vm[spitze], 2), "spitze_ort_mm": [round(c, 1) for c in knoten[spitze]],
           "sicherheit_gegen_dehngrenze": round(rm.mass(doc, "streck") / vm[ort], 2)}
    fl, last, moment_soll = flaechen(doc), np.zeros(3), np.zeros(3)
    for n, (stellen, *_) in LASTEN.items():                              # Starrkörperbewegung der Klemmstelle: Verschiebung und Drehung
        c = doc.getObject(f"Last_{n}_{fall}")
        satz = {i for s in stellen for f in fl[s] for i in netz.getNodesByFace(doc.Rocker_FEM.Shape.getElement(f))}
        p0 = np.array(c.ReferenceNode)
        A, r = [], []
        for i in satz:
            x, y, z = np.array(knoten[i]) - p0
            A += [[1, 0, 0, 0, z, -y], [0, 1, 0, -z, 0, x], [0, 0, 1, y, -x, 0]]
            r += list(u[i])
        w = np.linalg.lstsq(np.array(A), np.array(r), rcond=None)[0]
        F = np.array([c.ForceX.getValueAs("N").Value, 0, c.ForceZ.getValueAs("N").Value])
        last += F
        moment_soll += np.cross(p0, F)
        aus[n.lower()] = {"kraft_N": round(float(np.linalg.norm(F)), 3), "anheben_mm": round(float(w[:3] @ hoch), 3), "drehung_grad": round(math.degrees(float(np.linalg.norm(w[3:]))), 3)}
    kraft, moment = auflager(dat, knoten)
    aus["lager_N"] = [round(float(q), 3) for q in kraft]
    aus["lagermoment_Nmm"] = [round(float(q), 1) for q in moment]
    aus["abweichung_kraft_N"] = round(float(np.linalg.norm(kraft + last)), 4)
    aus["abweichung_moment_Nmm"] = round(float(np.linalg.norm(moment + moment_soll)), 2)
    # Vergleich mit dem Stab: Mitte des vorderen Arms auf der Blechoberfläche
    mitte = [vm[i] for i, p in knoten.items() if i in vm and abs(p.x - rm.mass(doc, "arm_v") / 2) < 4 and abs(p.z) < 1.2 and min(abs(p.y), abs(p.y - t)) < 1e-6]
    aus["arm_mitte_FEM_MPa"] = round(sum(mitte) / len(mitte), 2) if mitte else None
    aus["arm_mitte_stab"] = handrechnung(doc, fall)
    return aus


def alles(doc, ordner, faelle=tuple(FAELLE)):
    """Rechnet beide Lastfälle am offenen Dokument. Fehlt die FEM noch, wird sie angelegt."""
    if not doc.getObject("Rocker_FEM"):
        koerper(doc)
    aus, netz = {}, None                                                 # beide Lastfälle rechnen auf demselben Netz
    for fall in faelle:
        an = doc.getObject(f"FEM_{fall}") or analyse(doc, fall)
        bezuege(doc, fall)
        erg, netz, dat = rechne(doc, an, os.path.join(ordner, fall), netz)
        erg.Label = f"Ergebnis · {FAELLE[fall]}"
        erg.Mesh.Label = f"Ergebnisnetz · {FAELLE[fall]}"
        if not hasattr(an, "Kennung"):
            an.addProperty("App::PropertyString", "Kennung", "Rover", "Prüfsumme der Maße, mit denen dieses Ergebnis gerechnet ist")
        an.Kennung = rm.kennung(doc, "fem")
        aus[fall] = kennwerte(doc, fall, erg, netz, dat)
    return aus


# ------------------------------------------------------------------ Aufruf ohne Fenster
if os.environ.get("AUFTRAG"):
    import traceback
    fehler = 0
    try:
        doc = rm.oeffne(os.environ["ROVER"])                             # wird nicht gespeichert
        rm.setze(doc, {"netz": os.environ["AUFTRAG"].split()[1] + " mm"})
        ergebnis = alles(doc, os.environ["ARBEIT"])
        with open(os.environ["ZIEL"], "w", encoding="utf-8") as f:
            json.dump({**ergebnis, "kennung": rm.kennung(doc, "netzstudie")}, f, ensure_ascii=False)
    except Exception:
        traceback.print_exc()
        fehler = 1
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(fehler)                                                     # sonst wartet freecadcmd auf Eingaben
