"""Prüft die Abhängigkeiten: ändert ein Testmaß an einer Kopie und leitet dort alles neu ab.

    python3 rover_test.py              Testmaß Blechdicke 1,5 -> 2,0 mm, dazu Einzeländerungen und Kinematik
    python3 rover_test.py arm_v 90     anderes Testmaß in mm
    python3 rover_test.py einzeln      nur die Einzeländerungen
    python3 rover_test.py kinematik    nur Bewegung und Radlasten, wenige Sekunden

Das Original wird nur gelesen; am Ende vergleicht das Skript seine Prüfsummen. Ergebnis: ../Test/Pruefbericht.json
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HIER = Path(__file__).resolve().parent
CAD = HIER.parent
MODELL = "Mars-Rover.FCStd"
MATRIX = [("Masse", "blech", "2 mm"), ("Masse", "arm_v", "90 mm"), ("Masse", "motor_w", "65 mm"), ("Masse", "arm_b", "14 mm"), ("Masse", "bogen_r2", "85 mm"), ("Masse", "bogie_arm", "46 mm"), ("Masse", "lochabstand", "17.3 mm"),
          ("Masse", "rad_d", "80 mm"), ("Masse", "rad_b", "30 mm"), ("Masse", "chassis_l", "190 mm"), ("Masse", "chassis_b", "100 mm"), ("Masse", "achse_t", "20 mm"), ("Masse", "balken_l", "144 mm"), ("Masse", "saeule_h", "40 mm"),
          ("Masse", "panel_x", "35 mm"), ("Masse", "nick", "2 deg"), ("Masse", "bohrung", "3.4 mm"), ("Loecher", "R3_1_x", "-6 mm"), ("Masse", "stein_h", "20 mm"), ("Masse", "masse_ges", "1.2 kg"), ("Masse", "lastfaktor", "2"), ("Masse", "netz", "2 mm")]
STELLUNGEN = (219, 461, 801, 909, 1034, 1151)         # mm Fahrweg mit den größten Winkeln


# ------------------------------------------------------------------ Teil in FreeCAD
def kollisionen(doc, daten):
    """Bewegt die echten Körper in extreme Stellungen und sucht Überschneidungen zwischen verschiedenen Gliedern."""
    import itertools
    from math import degrees

    import FreeCAD as App
    import Part
    import rover_kinematik as rk
    import rover_modell as rm
    V, aus = App.Vector, {}
    f, weg = rk.fahrt(daten, 0.0, 1300.0)
    teile = [(o.Name, o.Glied, Part.getShape(o)) for o in rm.teile(doc, False) if "Profil" not in o.Name]
    for X in (0, *STELLUNGEN):
        lage, form = f.glieder(weg[X][1], weg[X][2]), {}
        for name, glied, s in teile:
            p0, p, (a, b, c) = lage[glied]
            r = App.Rotation(V(1, 0, 0), degrees(a)) * App.Rotation(V(0, 1, 0), degrees(b)) * App.Rotation(V(0, 0, 1), degrees(c))
            k = s.copy()
            k.Placement = App.Placement(V(*p), r) * App.Placement(V(*p0) * -1, App.Rotation()) * k.Placement
            form[name] = (k, k.BoundBox, glied)
        # in Ruhe zählen auch Teile desselben Gliedes, in Bewegung ändern sie ihre Lage zueinander nicht
        aus[X] = [[a, b, round(v, 1)] for a, b in itertools.combinations(form, 2) if (X == 0 or form[a][2] != form[b][2]) and form[a][1].intersect(form[b][1]) and (v := form[a][0].common(form[b][0]).Volume) > 0.5]
    return aus


def rundlauf(rm, ziel):
    """Vergleicht das frische mit dem gespeicherten und wieder geöffneten Modell, auch nach Änderungen."""
    import FreeCAD as App

    def lagen(doc):
        aus = []
        for werte in ({}, {"blech": "2 mm", "arm_v": "88 mm", "rad_d": "80 mm"}, {"chassis_l": "190 mm", "saeule_x": "60 mm"}):
            rm.setze(doc, werte)
            aus.append({o.Name: [round(c, 4) for c in (*o.Placement.Base, *o.Placement.Rotation.Q)] + ([round(o.Shape.Volume, 3)] if o.isDerivedFrom("Part::Feature") else []) for o in doc.Objects if hasattr(o, "Placement") and o.TypeId.startswith(("Part::", "App::Link"))})
        return aus
    doc = rm.baue()
    doc.saveAs(os.path.join(ziel, rm.NAME + ".FCStd"))
    frisch = lagen(doc)
    App.closeDocument(doc.Name)
    wieder = lagen(rm.oeffne(ziel))
    return {"gleich": frisch == wieder, "abweichend": sorted({n for a, b in zip(frisch, wieder) for n in a if a[n] != b.get(n)})}


def in_freecad():
    sys.path.insert(0, str(HIER))
    sys.dont_write_bytecode = True
    os.environ.pop("PROTOKOLL", None)
    os.environ.pop("AUFTRAG", None)
    import rover_fem as rf
    import rover_modell as rm
    auftrag, ziel = json.loads(os.environ["TEST"]), os.environ["ROVER"]

    def melde(aus):
        Path(os.environ["ERGEBNIS"]).write_text(json.dumps(aus, ensure_ascii=False), encoding="utf-8")
    if auftrag["art"] == "rundlauf":
        return melde(rundlauf(rm, ziel))
    doc = rm.oeffne(ziel)
    if auftrag["art"] == "kollision":
        return melde(kollisionen(doc, json.loads(Path(auftrag["netze"]).read_text(encoding="utf-8"))))
    from PySide import QtCore
    QtCore.QLocale.setDefault(QtCore.QLocale(QtCore.QLocale.German))
    import rover_zeichnung as rz

    def zustand():
        rz.blaetter_rechnen(doc)                                         # vergleicht zugleich jede Maßzahl mit dem Modell
        form = {}
        for o in doc.Objects:
            if o.isDerivedFrom("Part::Feature") and not o.Shape.isNull():
                k = o.Shape.BoundBox
                ecken = sum(v.X + 2 * v.Y + 3 * v.Z for v in o.Shape.Vertexes)     # erkennt auch ein verschobenes Loch bei gleichem Volumen
                form[o.Name] = tuple(round(c, 3) for c in (ecken, o.Shape.Volume, k.XMin, k.YMin, k.ZMin, k.XMax, k.YMax, k.ZMax))
        lage = {o.Name: tuple(round(c, 4) for c in (*o.Placement.Base, *o.Placement.Rotation.Q)) for o in rm.teile(doc)}
        return {"koerper": form, "lagen": lage, "zeichnung": rz.massliste(doc), "kennung": {a: rm.kennung(doc, a) for a in rm.KENNUNG}}

    def anders(a, b):
        return a is None or b is None or any(abs(x - y) > 0.01 for x, y in zip(a, b))
    if auftrag["art"] == "aendern":
        rm.setze(doc, {auftrag["mass"]: f"{auftrag['wert']} mm"})
        z = zustand()
        rz.speichern(doc, ziel)
        return melde({"zeichnung": z["zeichnung"]})
    aus, vorher = [], zustand()
    skizzen = [o for o in doc.Objects if o.TypeId == "Sketcher::SketchObject"]
    for tabelle, kurz, wert in auftrag["liste"]:
        t = doc.getObject(tabelle)
        zelle = t.getCellFromAlias(kurz)
        alt, zeile = t.getContents(zelle), {"mass": kurz, "neu": wert}
        try:
            rm.setze(doc, {kurz: wert}, tabelle)
            n = zustand()
            zeile.update({
                "vorlagen": [k for k, v in n["koerper"].items() if k.startswith("V_") and not k.endswith(("_Spiegel", "_rechts")) and anders(vorher["koerper"].get(k), v)],
                "lagen": sum(anders(vorher["lagen"][k], v) for k, v in n["lagen"].items()),
                "zeichnung": {k: [vorher["zeichnung"][k], v] for k, v in n["zeichnung"].items() if abs(v - vorher["zeichnung"][k]) > 1e-3},
                "veraltet": [a for a, k in n["kennung"].items() if k != vorher["kennung"][a]],
                "koerper_gueltig": all(o.Shape.isValid() for o in doc.Objects if o.Name.startswith("V_") and o.isDerivedFrom("Part::Feature")),
                "skizzen_bestimmt": all(s.FullyConstrained for s in skizzen), "fem_flaechen_gefunden": bool(rf.flaechen(doc)), "massfehler": rz.massfehler(doc)})
        except Exception as e:
            zeile["fehler"] = str(e)
        t.set(zelle, alt)
        doc.recompute()
        aus.append(zeile)
    ende = zustand()
    melde({"zeilen": aus, "abweichend": [k for k in vorher["koerper"] if anders(vorher["koerper"][k], ende["koerper"].get(k))] + [k for k in vorher["lagen"] if anders(vorher["lagen"][k], ende["lagen"][k])]
           + [k for a in ("zeichnung", "kennung") for k in vorher[a] if vorher[a][k] != ende[a][k]]})


# ------------------------------------------------------------------ Kinematik, ohne FreeCAD
def kinematik(ziel):
    """Vergleicht Python und JavaScript und prüft die Radlasten unabhängig über die Lageenergie."""
    import rover_kinematik as rk
    netze = ziel / "Quellen" / "netze.json"
    daten = json.loads(netze.read_text(encoding="utf-8"))
    f, weg = rk.fahrt(daten, 0.0, 1300.0)
    kontakt = max(abs(p[2] - f.bahn(p[0], n[1])[0]) for _, st, _ in weg for n, p in st["raeder"].items())
    lasten = [(w, n, X) for X, st, _ in weg for n, w in f.radlasten(st).items()]

    class Stufen(rk.Fahrwerk):
        """Ebene Fahrbahn, jedes Rad steht auf seiner eigenen Stufe."""
        stufe, zaehler = {}, 0

        def bahn(self, x, seite):
            n = "VMH"[self.zaehler % 3] + seite
            self.zaehler += 1
            return self.r + self.stufe[n], 0.0

    def energie(stufe):
        g = Stufen(daten)
        g.stufe = stufe
        st = g.stellung(0.0)
        e, lage = 0.0, g.glieder(st, {n: 0.0 for n in st["raeder"]})
        gesamt = sum(v["g"] for v in daten["glieder"].values())
        for k, v in daten["glieder"].items():
            p0, p, (phi, a, _) = lage[k]
            _, dz = rk.ry(a, v["ort"][0] - p0[0], v["ort"][2] - p0[2])
            z = p[2] + (v["ort"][1] - p0[1]) * rk.sin(phi) + dz * rk.cos(phi)
            e += (v["g"] + (1000 * daten["masse"]["masse_ges"] - gesamt if k == "Chassis" else 0)) * 9.81e-3 * z
        return e, g.radlasten(st)
    fehler, h = 0.0, 0.01
    for stufe in ({n: 0.0 for n in ("VL", "ML", "HL", "VR", "MR", "HR")}, {"VL": 20.0, "ML": 0.0, "HL": 5.0, "VR": 0.0, "MR": 12.0, "HR": 0.0}, {"VL": 0.0, "ML": 25.0, "HL": 0.0, "VR": 25.0, "MR": 0.0, "HR": 15.0}):
        last = energie(stufe)[1]
        for n in stufe:                                                  # Rad um h anheben: Zuwachs der Lageenergie = Radlast mal h
            hoch, tief = energie({**stufe, n: stufe[n] + h})[0], energie({**stufe, n: stufe[n] - h})[0]
            fehler = max(fehler, abs((hoch - tief) / (2 * h) - last[n]))
    aus = {"stellungen": len(weg), "kontaktfehler_mm": kontakt, "radlast_N": {"kleinste": [round(min(lasten)[0], 3), *min(lasten)[1:]], "groesste": [round(max(lasten)[0], 3), *max(lasten)[1:]]},
           "lastsumme_fehler_N": max(abs(sum(f.radlasten(st).values()) - daten["lage"]["gewicht"]) for _, st, _ in weg), "radlast_gegen_lageenergie_N": fehler,
           "groesste_neigung_grad": {k: round(max(abs(rk.degrees(w(st))) for _, st, _ in weg), 2) for k, w in (("chassis", lambda s: s["nicken"]), ("rocker", lambda s: max(s["rocker"].values(), key=abs)), ("rollen", lambda s: s["rollen"]),
                                                                                                             ("bogie_gegen_rocker", lambda s: max((s["bogie"][q] - s["rocker"][q] for q in "LR"), key=abs)))}}
    skript = """const fs=require('fs'),D=JSON.parse(fs.readFileSync(process.argv[1]));const F=new Function(fs.readFileSync(process.argv[2],'utf8')+';return Fahrwerk')();const f=new F(D),g=180/Math.PI;let st=null,w=null,a=[];
for(let X=0;X<=1300;X++){const n=f.stellung(X,st);if(!st)w=Object.fromEntries(Object.keys(n.raeder).map(k=>[k,0]));else for(const k in w)w[k]+=Math.hypot(...n.raeder[k].map((c,i)=>c-st.raeder[k][i]));st=n;
if(X%10===0)a.push({z:st.z,rollen:st.rollen*g,nicken:st.nicken*g,rocker:{L:st.u.L[1]*g,R:st.u.R[1]*g},bogie:{L:st.u.L[2]*g,R:st.u.R[2]*g},balken:st.balken*g,weg:{...w},last:f.radlasten(st,D.masse.masse_ges)});}console.log(JSON.stringify(a))"""
    js = json.loads(subprocess.run([shutil.which("node") or "/opt/homebrew/bin/node", "-e", skript, str(netze), str(HIER / "Vorlagen" / "kinematik.js")], capture_output=True, text=True, check=True).stdout)

    def abstand(a, b):
        return max(abstand(a[k], b[k]) for k in a) if isinstance(a, dict) else abs(a - b)
    py = [{"z": st["z"], "rollen": rk.degrees(st["rollen"]), "nicken": rk.degrees(st["nicken"]), "rocker": {s: rk.degrees(w) for s, w in st["rocker"].items()}, "bogie": {s: rk.degrees(w) for s, w in st["bogie"].items()},
           "balken": rk.degrees(st["balken"]), "weg": rw, "last": f.radlasten(st)} for _, st, rw in weg[::10]]
    aus["python_gegen_javascript"] = max(abstand(a, b) for a, b in zip(py, js)) if len(py) == len(js) else "verschiedene Länge"
    return aus


# ------------------------------------------------------------------ Teil außerhalb
def freecad(ziel, **auftrag):
    import bauen
    with tempfile.TemporaryDirectory() as t:
        aus = Path(t) / "aus.json"
        bauen.lauf([bauen.FC / "freecad", HIER / "rover_test.py"], QT_QPA_PLATFORM="offscreen", ROVER=ziel, TEST=json.dumps(auftrag), ERGEBNIS=aus)
        return json.loads(aus.read_text(encoding="utf-8"))


def kette(ziel, *schritte):
    p = subprocess.run([sys.executable, str(HIER / "bauen.py"), "--ziel", str(ziel), *schritte], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(p.stdout[-1500:] + p.stderr[-1500:])
    return p.stdout


def zustaende(ziel):
    return {z[19:].split("   ->")[0]: z[:18].strip() for z in kette(ziel, "stand").splitlines() if len(z) > 19 and "stand:" not in z}


def summen(ordner):
    return {str(p.relative_to(ordner)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(ordner.rglob("*")) if p.is_file() and "Test" not in p.relative_to(ordner).parts and "__pycache__" not in p.parts}


def einzeln(gleichzeitig=5):
    """Ändert jedes Maß aus MATRIX für sich an einer Kopie und setzt es zurück. Dazu Rundlauf und Kollisionsprüfung."""
    with tempfile.TemporaryDirectory() as t:
        def auftrag(teil):
            ordner = Path(t) / str(teil)
            ordner.mkdir()
            if teil == "rundlauf":
                return freecad(ordner, art="rundlauf")
            shutil.copy2(CAD / MODELL, ordner)
            if teil == "kollision":
                return freecad(ordner, art="kollision", netze=str(CAD / "Quellen" / "netze.json"))
            return freecad(ordner, art="matrix", liste=MATRIX[teil::gleichzeitig])
        with ThreadPoolExecutor(gleichzeitig + 2) as pool:
            *teile, rund, koll = pool.map(auftrag, [*range(gleichzeitig), "rundlauf", "kollision"])
    zeilen = {z["mass"]: z for x in teile for z in x["zeilen"]}
    return {"einzelaenderungen": [zeilen[k] for _, k, _ in MATRIX], "nach_zuruecksetzen_abweichend": [a for x in teile for a in x["abweichend"]], "rundlauf": rund, "ueberschneidungen_je_fahrweg_mm": koll}


def haupt(mass="blech", wert="2.0"):
    t0, vorher = time.time(), summen(CAD)
    # Ein frisches Verzeichnis schützt auch fremde Kopien unter Test/.
    (CAD / "Test").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="versuch-", dir=CAD / "Test") as tmp:
        prueflauf(mass, wert, t0, vorher, Path(tmp))


def prueflauf(mass, wert, t0, vorher, ziel):
    for name in [*json.loads((CAD / "stand.json").read_text(encoding="utf-8")), MODELL, "stand.json"]:
        (ziel / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(CAD / name, ziel / name)
    alt = json.loads((ziel / "FEM/Ergebnis.json").read_text(encoding="utf-8"))
    b = {"testmass": mass, "wert_mm": float(wert)}
    with ThreadPoolExecutor(2) as pool:                                  # die Einzeländerungen lesen nur das Original und laufen nebenher
        nebenher = pool.submit(einzeln)
        b["stand_vor_aenderung"] = zustaende(ziel)
        b["zeichnung_sofort"] = freecad(ziel, art="aendern", mass=mass, wert=wert)["zeichnung"]
        b["stand_nach_aenderung"] = zustaende(ziel)
        print(f"Kopie geändert {time.time() - t0:.0f} s", flush=True)
        b.update(nebenher.result())
    print(f"Einzeländerungen {time.time() - t0:.0f} s", flush=True)
    kette(ziel, "modell", "fem", "film", "simulation")
    print(f"Kopie neu abgeleitet {time.time() - t0:.0f} s", flush=True)
    b["stand_nach_ableitung"] = zustaende(ziel)
    neu = json.loads((ziel / "FEM/Ergebnis.json").read_text(encoding="utf-8"))
    b["zeichnung_geaendert"] = {k: [alt["masse_zeichnung"][k], v] for k, v in neu["masse_zeichnung"].items() if abs(v - alt["masse_zeichnung"][k]) > 1e-3}
    b["zeichnung_sofort_gleich_abgeleitet"] = b.pop("zeichnung_sofort") == neu["masse_zeichnung"]
    b["fem"] = {f: {k: [alt["faelle"][f][k], neu["faelle"][f][k]] for k in ("vonMises_ungestoert_MPa", "arm_mitte_FEM_MPa", "sicherheit_gegen_dehngrenze")} | {"anheben_bogie_mm": [alt["faelle"][f]["bogie"]["anheben_mm"], neu["faelle"][f]["bogie"]["anheben_mm"]],
                    "arm_mitte_stab_MPa": [q["faelle"][f]["arm_mitte_stab"]["vonMises_MPa"] for q in (alt, neu)]} for f in neu["faelle"]}
    b["kinematik_original"], b["kinematik_kopie"] = kinematik(CAD), kinematik(ziel)
    b["original_unveraendert"] = summen(CAD) == vorher
    b["dauer_s"] = round(time.time() - t0)
    (CAD / "Test" / "Pruefbericht.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(b, ensure_ascii=False, indent=1))
    for phase, erwartet in (("stand_vor_aenderung", "aktuell"), ("stand_nach_ableitung", "aktuell")):
        if len(b[phase]) != 10 or set(b[phase].values()) != {erwartet}:
            raise SystemExit(f"Dateistand prüfen: {phase}")
    if not b["original_unveraendert"] or not b["rundlauf"]["gleich"] or b["nach_zuruecksetzen_abweichend"]:
        raise SystemExit("Das Original oder der Rücklauf weicht ab")
    if any(b["ueberschneidungen_je_fahrweg_mm"].values()):
        raise SystemExit("Überschneidungen im Modell prüfen")
    for a in b["einzelaenderungen"]:
        if a["massfehler"] or not all(a[k] for k in ("koerper_gueltig", "skizzen_bestimmt", "fem_flaechen_gefunden")):
            raise SystemExit("Parametertest fehlgeschlagen: " + a["mass"])
    for k in ("kinematik_original", "kinematik_kopie"):
        if b[k]["python_gegen_javascript"] > 1e-7 or b[k]["lastsumme_fehler_N"] > 1e-6:
            raise SystemExit("Bewegung oder Kräfte prüfen: " + k)


if os.environ.get("TEST"):
    import traceback
    fehler = 0
    try:
        in_freecad()
    except Exception:
        os.write(1, traceback.format_exc().encode())
        fehler = 1
    os._exit(fehler)
elif __name__ == "__main__":
    sys.dont_write_bytecode = True
    if sys.argv[1:] in (["einzeln"], ["kinematik"]):
        print(json.dumps(einzeln() if sys.argv[1] == "einzeln" else kinematik(CAD), ensure_ascii=False, indent=1))
    else:
        haupt(*sys.argv[1:])
