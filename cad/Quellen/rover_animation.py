"""Baut Mars-Rover.blend aus dem FreeCAD-Modell und rendert den Film.

Einfachster Weg: Blender/Mars-Rover.blend öffnen und die Leertaste drücken.
Neu bauen über bauen.py film. Die Umgebungsvariable ROVER nennt den Ordner mit der FCStd.

Gelesen wird nur netze.json: Geometrie, Gelenkpunkte, Massen, Fahrbahn, Hindernisse und Kraftpfeil stammen aus dem
FreeCAD-Modell. Die Bewegung rechnet rover_kinematik.py. Hier kommen nur Oberflächen, Licht, Kamera, Schrift und
Zeitablauf dazu.
"""
import json
import os
import subprocess
import sys
import tempfile
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
from mathutils import Euler, Quaternion, Vector

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
sys.dont_write_bytecode = True
import rover_kinematik as rk  # noqa: E402

CAD = Path(os.environ.get("ROVER", HIER.parent))
AUS = CAD / "Blender"
D = json.loads((CAD / "Quellen" / "netze.json").read_text(encoding="utf-8"))
M, L = D["masse"], D["lage"]
MM = 0.01                                             # 1 mm = 0,01 Blender-Einheiten
NAME, BILDRATE = "Mars-Rover", 24
TEMPO = 125.0                                         # mm/s; laut Motordaten sind höchstens etwa 149 mm/s möglich
STEHT, ANLAUF, AUSKLANG = 44, 12, 46                  # Bilder
X_ENDE = M["stein_x3"] + 205                          # Hinterräder sind über das letzte Hindernis hinweg


# ------------------------------------------------------------------ Werkstoffe und Netze
def linear(hexwert):
    werte = [int(hexwert[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [w / 12.92 if w <= 0.04045 else ((w + 0.055) / 1.055) ** 2.4 for w in werte] + [1.0]


def prinzip(m):
    return next(k for k in m.node_tree.nodes if k.type == "BSDF_PRINCIPLED")


def werkstoff(name, farbe, metall=0.0, rauheit=0.45, **mehr):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    b = prinzip(m)
    for k, v in {"Base Color": linear(farbe), "Metallic": metall, "Roughness": rauheit, **mehr}.items():
        b.inputs[k].default_value = v
    return m


ART = {"alu": (0.85, 0.36), "stahl": (1.0, 0.3), "gummi": (0.0, 0.75), "felge": (0.0, 0.4), "panel": (0.2, 0.25), "zelle": (0.3, 0.18), "schwarz": (0.0, 0.4), "boden": (0.0, 0.95), "stein": (0.0, 0.9)}


def koernig(m, hell, dunkel, feinheit, hoehe):
    """Körnige Oberfläche für Fahrbahn und Hindernisse: nur Farbe und Relief, die Form bleibt die aus FreeCAD."""
    nt, b = m.node_tree, prinzip(m)
    koord, grob, fein, rampe, relief = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeBump"))
    grob.inputs["Scale"].default_value, grob.inputs["Detail"].default_value = feinheit, 8.0
    fein.inputs["Scale"].default_value, fein.inputs["Detail"].default_value = feinheit * 9, 6.0
    rampe.color_ramp.elements[0].position, rampe.color_ramp.elements[1].position = 0.32, 0.7
    rampe.color_ramp.elements[0].color, rampe.color_ramp.elements[1].color = linear(dunkel), linear(hell)
    relief.inputs["Strength"].default_value, relief.inputs["Distance"].default_value = hoehe, 0.03
    for n in (grob, fein):
        nt.links.new(koord.outputs["Object"], n.inputs["Vector"])
    aus = [n.outputs["Fac"] if "Fac" in n.outputs else n.outputs[0] for n in (grob, fein)]
    nt.links.new(aus[0], rampe.inputs["Fac"])
    nt.links.new(rampe.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(aus[1], relief.inputs["Height"])
    nt.links.new(relief.outputs["Normal"], b.inputs["Normal"])


def netz(name, q):
    n = bpy.data.meshes.new(name)
    p, t = q["p"], q["i"]
    n.from_pydata([[c * MM for c in p[i:i + 3]] for i in range(0, len(p), 3)], [], [t[i:i + 3] for i in range(0, len(t), 3)])
    n.update()
    n.polygons.foreach_set("use_smooth", [True] * len(n.polygons))
    n.set_sharp_from_angle(angle=radians(32))
    n.materials.append(None)
    return n


def objekt(name, daten, sammlung, ort=(0, 0, 0)):
    o = bpy.data.objects.new(name, daten)
    sammlung.objects.link(o)
    o.location = [c * MM for c in ort]
    return o


# ------------------------------------------------------------------ Aufbau
def baue():
    """Teile aus dem Modell. Je Glied gibt es einen Träger im Drehpunkt, die Teile hängen daran."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sz = bpy.context.scene
    sz.name = NAME
    mats = {n: werkstoff(n, h, *ART.get(n, (0.0, 0.45))) for n, h in D["farben"].items()}
    prinzip(mats["acryl"]).inputs["Alpha"].default_value = 0.35
    koernig(mats["boden"], "#C4713F", "#8E4527", 0.7, 0.35)
    koernig(mats["stein"], "#9A5A3A", "#5E2F1D", 1.6, 0.7)
    e = prinzip(mats["pfeil"]).inputs
    e["Emission Color"].default_value, e["Emission Strength"].default_value = linear(D["farben"]["pfeil"]), 0.6
    samml, netze, traeger, pfeil = {}, {}, {}, {}
    for g in dict.fromkeys(t["gruppe"] for t in D["teile"]):
        samml[g] = bpy.data.collections.new(g)
        sz.collection.children.link(samml[g])
    f = rk.Fahrwerk(D)
    ruhe = f.glieder(f.stellung(0.0), {n: 0.0 for n in ("VL", "ML", "HL", "VR", "MR", "HR")})
    for k, (p0, _, _) in ruhe.items():
        traeger[k] = objekt("Glied_" + k, None, sz.collection, p0)
        traeger[k].empty_display_size, traeger[k].rotation_mode = 0.1, "QUATERNION"
    for t in D["teile"]:
        if t["netz"] not in netze:
            netze[t["netz"]] = netz(t["netz"], D["netze"][t["netz"]])
        if t["name"].startswith("Pfeil_"):
            pfeil[t["name"][6:]] = (netze[t["netz"]], t)
            continue
        o = objekt(t["name"], netze[t["netz"]], samml[t["gruppe"]])
        x, y, z, w = t["quat"]
        o.rotation_mode, o.rotation_quaternion = "QUATERNION", (w, x, y, z)
        p0 = ruhe[t["glied"]][0] if t["glied"] in ruhe else (0, 0, 0)
        o.location = [(a - b) * MM for a, b in zip(t["ort"], p0)]
        if t["glied"] in traeger:
            o.parent = traeger[t["glied"]]
        o.material_slots[0].link = "OBJECT"           # gleiches Netz, eigene Farbe
        o.material_slots[0].material = mats[t["farbe"]]
    # Kraftpfeil des Modells sechsmal, je Rad einer: Schaft wächst mit der Radlast
    kraft = {}
    sm = bpy.data.collections.new("Radlasten")
    sz.collection.children.link(sm)
    for n in ("VL", "ML", "HL", "VR", "MR", "HR"):
        fuss = objekt("Radlast_" + n, None, sm)
        fuss.empty_display_size = 0.1
        teile = {}
        for art, (daten, t) in pfeil.items():
            o = teile[art] = objekt(f"Radlast_{n}_{art}", daten, sm)
            o.parent = fuss
            o.material_slots[0].link, o.material_slots[0].material = "OBJECT", mats["pfeil"]
        kraft[n] = (fuss, teile["Schaft"], teile["Spitze"])
    return sz, f, traeger, kraft


# ------------------------------------------------------------------ Bewegung
def zeitplan():
    """Weg der Rocker-Achse je Bild: steht, fährt sanft an, rollt mit TEMPO, bremst, steht."""
    je = TEMPO / BILDRATE
    wege, x, v = [0.0] * STEHT, 0.0, 0.0
    while x < X_ENDE - 1e-9:
        rest = X_ENDE - x
        bremse = (2 * rest * je / ANLAUF) ** 0.5
        v = min(je, v + je / ANLAUF, max(bremse, je / ANLAUF))
        x = min(X_ENDE, x + v)
        wege.append(x)
    return wege + [X_ENDE] * AUSKLANG


def kanal(o, pfad, zeilen):
    """Legt für jedes Bild einen Wert an; zeilen = Liste gleich langer Tupel, erstes Bild ist 1."""
    n = len(zeilen[0])
    if o.animation_data is None:
        o.animation_data_create()
    ad = o.animation_data
    if ad.action is None:                             # ein Schlüssel über die Oberfläche legt Aktion, Ebene und Kanäle passend zur Blender-Fassung an
        setattr(o, pfad, zeilen[0])
    o.keyframe_insert(pfad, frame=1)
    for k in kurven(ad.action):
        if k.data_path != pfad or k.array_index >= n:
            continue
        k.keyframe_points.clear()
        k.keyframe_points.add(len(zeilen))
        k.keyframe_points.foreach_set("co", [w for b, z in enumerate(zeilen, 1) for w in (b, z[k.array_index])])
        k.keyframe_points.foreach_set("interpolation", [bpy.types.Keyframe.bl_rna.properties["interpolation"].enum_items["LINEAR"].value] * len(zeilen))
        k.update()


def kurven(aktion):
    if hasattr(aktion, "layers") and len(aktion.layers):
        return [k for e in aktion.layers for s in e.strips for b in s.channelbags for k in b.fcurves]
    return aktion.fcurves


def bewege(sz, f, traeger, kraft):
    wege = zeitplan()
    fein = 1.0                                        # Rollweg in Schritten von höchstens 1 mm aufsummieren
    st, weg, X = f.stellung(0.0), {n: 0.0 for n in kraft}, 0.0
    ort, dreh = {k: [] for k in traeger}, {k: [] for k in traeger}
    fuss, laenge, hoch, stellungen = {n: [] for n in kraft}, {n: [] for n in kraft}, {n: [] for n in kraft}, []
    for ziel in wege:
        n = max(1, int((ziel - X) / fein + 0.999))
        for i in range(n if ziel > X else 0):
            neu = f.stellung(X + (ziel - X) * (i + 1) / n, st)
            for k, p in neu["raeder"].items():
                weg[k] += (Vector(p) - Vector(st["raeder"][k])).length
            st = neu
        X = ziel
        for k, (_, p, (a, b, c)) in f.glieder(st, weg).items():
            q = Quaternion((1, 0, 0), a) @ Quaternion((0, 1, 0), b) @ Quaternion((0, 0, 1), c)
            if dreh[k] and q.dot(Quaternion(dreh[k][-1])) < 0:
                q.negate()                            # gleiche Drehung, kurzer Weg zwischen zwei Bildern
            ort[k].append([w * MM for w in p])
            dreh[k].append(tuple(q))
        last = f.radlasten(st)
        for n in kraft:
            x, y, z = st["raeder"][n]
            s = 1 if n[1] == "L" else -1
            h = max(last[n], 0.05) * M["pfeil_je_n"]
            fuss[n].append(((x) * MM, (y + s * (M["rad_b"] / 2 + 10)) * MM, (z - f.r) * MM))
            laenge[n].append((1.0, 1.0, h / M["pfeil_je_n"]))
            hoch[n].append((0.0, 0.0, h * MM))
        stellungen.append(st)
    for k, o in traeger.items():
        kanal(o, "location", ort[k])
        kanal(o, "rotation_quaternion", dreh[k])
    for n, (o, schaft, spitze) in kraft.items():
        kanal(o, "location", fuss[n])
        kanal(schaft, "scale", laenge[n])
        kanal(spitze, "location", hoch[n])
    sz.frame_start, sz.frame_end = 1, len(wege)
    return wege, stellungen


# ------------------------------------------------------------------ Kamera, Licht, Schrift
def schluessel(o, pfad, bild, wert):
    setattr(o, pfad, wert)
    o.keyframe_insert(pfad, frame=bild)


def blicke(sz, wege, stellungen):
    """Kamera schaut von links vorn, schwenkt beim zweiten Hindernis nach rechts vorn und geht am Ende in die Übersicht."""
    ende = len(wege)
    ziel = objekt("Blickpunkt", None, sz.collection)
    kam = objekt("Kamera", bpy.data.cameras.new("Kamera"), sz.collection)
    kam.data.lens = 52
    v = kam.constraints.new("TRACK_TO")
    v.target, v.track_axis, v.up_axis = ziel, "TRACK_NEGATIVE_Z", "UP_Y"
    sz.camera = kam
    # Stützstellen: (Weg oder Bild, Winkel gegen die Fahrtrichtung in Grad, Abstand mm, Höhe mm)
    def bild(x):
        return next(i for i, w in enumerate(wege, 1) if w >= x)
    stuetzen = [(1, 28, 900, 420), (STEHT, 50, 760, 250), (bild(M["stein_x1"] + 60), 66, 720, 190), (bild(M["stein_x2"] - 110), -40, 800, 300), (bild(M["stein_x2"] + 60), -62, 740, 200),
                (bild(M["stein_x3"] - 150), 30, 820, 260), (bild(M["stein_x3"] + 60), 62, 760, 180), (ende, 34, 980, 380)]

    def weich(b, spalte):
        for (b0, *a), (b1, *e) in zip(stuetzen, stuetzen[1:]):
            if b <= b1:
                t = min(max((b - b0) / (b1 - b0), 0), 1)
                return a[spalte] + (e[spalte] - a[spalte]) * t * t * (3 - 2 * t)
        return stuetzen[-1][spalte + 1]
    ks, zs = [], []
    for b, x in enumerate(wege, 1):
        w, a, h = radians(weich(b, 0)), 1.1 * weich(b, 1), weich(b, 2)
        zs.append(((x + 20) * MM, 0.0, 58 * MM))
        ks.append(((x + 20 + a * cos(w)) * MM, a * sin(w) * MM, h * MM))
    kanal(kam, "location", ks)
    kanal(ziel, "location", zs)
    # Sonne und zwei Flächenlichter; die Flächenlichter fahren mit, damit der Rover gleichmäßig hell bleibt
    sonne = bpy.data.lights.new("Sonne", "SUN")
    sonne.energy, sonne.angle, sonne.color = 3.2, radians(2), (1.0, 0.93, 0.84)
    o = objekt("Sonne", sonne, sz.collection, (0, 0, 900))
    o.rotation_euler = Euler((radians(38), radians(14), radians(150)))
    for name, wo, watt, gross in (("Licht links", (250, 700, 500), 170, 3.0), ("Licht rechts", (250, -700, 500), 170, 3.0)):
        li = bpy.data.lights.new(name, "AREA")
        li.energy, li.size = watt, gross
        o = objekt(name, li, sz.collection)
        c = o.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = ziel, "TRACK_NEGATIVE_Z", "UP_Y"
        kanal(o, "location", [((x + wo[0]) * MM, wo[1] * MM, wo[2] * MM) for x in wege])
    welt = bpy.data.worlds.new("Raumlicht")
    if welt.node_tree is None:
        welt.use_nodes = True
    h = next(k for k in welt.node_tree.nodes if k.type == "BACKGROUND")
    h.inputs["Color"].default_value, h.inputs["Strength"].default_value = linear("#E3C9B0"), 0.75
    sz.world = welt

    def komma(z, n=1):
        return f"{z:.{n}f}".replace(".", ",").replace("-", "−")
    grad = 180 / pi
    b3 = (bild(M["stein_x3"] - 190), ende - AUSKLANG)
    b2 = (bild(M["stein_x2"] - 190), b3[0] - 1)
    b1 = (STEHT, b2[0] - 1)

    def groesst(von, bis, was):
        return max((abs(was(s)) for s in stellungen[von - 1:bis]), default=0)
    texte = [(1, b1[0] - 1, "Mars-Rover · sechs Räder, zwei Rocker, zwei Bogies"),
             (*b1, f"Hindernis {komma(M['stein_h'], 0)} mm links: linker Rocker {komma(groesst(*b1, lambda s: s['rocker']['L']) * grad)}°, Chassis nur {komma(groesst(*b1, lambda s: s['nicken']) * grad)}°"),
             (*b2, "Hindernis rechts · der Balken gleicht die Neigung aus"),
             (*b3, f"Beide Seiten: Chassis neigt sich bis {komma(groesst(*b3, lambda s: s['nicken']) * grad)}°"),
             (b3[1] + 1, ende, f"Pfeile: Radlast bei {komma(M['masse_ges'], 2)} kg, {komma(M['pfeil_je_n'], 0)} mm je 1 N")]
    mat = werkstoff("Schrift", "#FFFFFF", 0.0, 1.0, **{"Emission Color": (1, 1, 1, 1), "Emission Strength": 1.0})
    grund = werkstoff("Schriftgrund", "#1B1512", 0.0, 1.0)
    for nr, (von, bis, text) in enumerate(texte, 1):
        c = bpy.data.curves.new(f"Schrift {nr}", "FONT")
        c.body, c.size, c.align_x = text, 0.0175, "CENTER"
        c.materials.append(mat)
        o = objekt(f"Schrift {nr}", c, sz.collection)
        o.parent, o.location = kam, (0, -0.177, -1.0)                    # vor der Kamera, unterer Bildrand
        bpy.context.view_layer.update()
        b = o.dimensions.x
        t = bpy.data.meshes.new(f"Schriftgrund {nr}")
        t.from_pydata([(-b / 2 - .014, -.0105, -.001), (b / 2 + .014, -.0105, -.001), (b / 2 + .014, .0205, -.001), (-b / 2 - .014, .0205, -.001)], [], [(0, 1, 2, 3)])
        t.materials.append(grund)
        g = objekt(f"Schriftgrund {nr}", t, sz.collection)
        g.parent, g.location = kam, o.location
        for q in (o, g):
            q.visible_shadow = False
            for bd, weg in ((1, von > 1), (von, False), (bis + 1, True)):
                schluessel(q, "hide_render", bd, weg)
                schluessel(q, "hide_viewport", bd, weg)


def ausgabe(sz):
    r = sz.render
    for motor in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            r.engine = motor
            break
        except TypeError:
            continue
    if hasattr(sz.eevee, "taa_render_samples"):
        sz.eevee.taa_render_samples = 24
    r.fps, r.resolution_x, r.resolution_y = BILDRATE, 1280, 720
    sz.view_settings.view_transform = "AgX"
    if hasattr(r.image_settings, "media_type"):
        r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
    r.filepath = f"//{NAME}-Film.mp4"
    sz["kennung"] = D["kennung"]                                          # Stand des FreeCAD-Modells


def rendere(anfang, ende, schritt, ordner):
    """Rendert Einzelbilder. Mehrere Aufrufe mit verschobenem Anfang teilen sich den Film."""
    sz = bpy.context.scene
    r = sz.render
    if hasattr(r.image_settings, "media_type"):
        r.image_settings.media_type = "IMAGE"
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 95
    for b in range(anfang, ende + 1, schritt):
        sz.frame_set(b)
        r.filepath = str(Path(ordner) / f"b{b:04d}.jpg")
        bpy.ops.render.render(write_still=True)


def alles():
    sz, f, traeger, kraft = baue()
    wege, stellungen = bewege(sz, f, traeger, kraft)
    blicke(sz, wege, stellungen)
    ausgabe(sz)
    sz.frame_set(1)
    # Probe: Räder in der Szene liegen dort, wo die Kinematik sie hinstellt
    for b in (1, len(wege) // 3, len(wege) // 2, len(wege)):
        sz.frame_set(b)
        bpy.context.view_layer.update()
        for n, p in stellungen[b - 1]["raeder"].items():
            ist = traeger["Rad_" + n].matrix_world.translation / MM
            if (ist - Vector(p)).length > 0.01:
                raise RuntimeError(f"Bild {b}, Rad {n}: Szene {tuple(ist)}, Rechnung {p}")
    sz.frame_set(1)
    AUS.mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b"//"
    bpy.ops.wm.save_as_mainfile(filepath=str(AUS / f"{NAME}.blend"), compress=True)
    print(f"Szene: {len(bpy.data.objects)} Objekte, {len(wege)} Bilder", flush=True)
    return len(wege)


def film(ende, gleichzeitig=3):
    """Verteilt die Bilder auf mehrere Blender-Prozesse und fügt sie mit ffmpeg zusammen."""
    with tempfile.TemporaryDirectory() as t:
        ps = [subprocess.Popen([bpy.app.binary_path, "--background", str(AUS / f"{NAME}.blend"), "--python", str(HIER / "rover_animation.py"), "--", "bilder", str(1 + i), str(ende), str(gleichzeitig), t],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(gleichzeitig)]
        for p in ps:
            p.wait()
        fehlt = [b for b in range(1, ende + 1) if not (Path(t) / f"b{b:04d}.jpg").exists()]
        if fehlt:
            raise RuntimeError(f"Bilder fehlen: {fehlt[:5]} …")
        subprocess.run([os.environ.get("FFMPEG_BIN", "/opt/homebrew/bin/ffmpeg"), "-v", "error", "-y", "-framerate", str(BILDRATE), "-i", f"{t}/b%04d.jpg", "-c:v", "libx264",
                        "-crf", "19", "-vf", "scale=in_range=full:out_range=tv,format=yuv420p", "-color_range", "tv", "-movflags", "+faststart", str(AUS / f"{NAME}-Film.mp4")], check=True)


argumente = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if argumente[:1] == ["bilder"]:
    rendere(*map(int, argumente[1:4]), argumente[4])
else:
    letztes = alles()
    if argumente[:1] == ["film"]:
        film(letztes)
