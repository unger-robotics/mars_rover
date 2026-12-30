"""Leitet alle Dateien aus Mars-Rover.FCStd ab, unabhängige Schritte gleichzeitig.

    python3 bauen.py stand         zeigt, welche Dateien veraltet sind
    python3 bauen.py               leitet alles neu ab
    python3 bauen.py modell        FEM-Ergebnis und Blätter in der FCStd, PDF, STEP, netze.json
    python3 bauen.py fem           nur die Netzstudie
    python3 bauen.py film          .blend und Film (Blender)
    python3 bauen.py simulation    HTML-Datei
    python3 bauen.py neu           legt eine neue FCStd aus rover_modell.py an, wenn keine da ist

Reihenfolge der Abhängigkeiten: FCStd -> modell -> film und simulation. „fem“ braucht nur die FCStd.
Mit „--ziel ORDNER“ arbeitet alles an der FCStd in einem anderen Ordner, z. B. an einer Kopie.
Die FCStd vorher in FreeCAD speichern und schließen.
"""
import hashlib
import weitergabe
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

QUELLEN = Path(__file__).resolve().parent
ZIEL = QUELLEN.parent
if "--ziel" in sys.argv:
    stelle = sys.argv.index("--ziel")
    ZIEL = Path(sys.argv[stelle + 1]).resolve()
    del sys.argv[stelle:stelle + 2]
FC = Path(os.environ.get("FREECAD_BIN", "/Applications/FreeCAD.app/Contents/Resources/bin"))
BLENDER = os.environ.get("BLENDER_BIN", "/Applications/Blender.app/Contents/MacOS/Blender")
MODELL = "Mars-Rover.FCStd"
KERNE = os.cpu_count() or 4


# ------------------------------------------------------------------ Hilfen
def lauf(befehl, **umgebung):
    """Startet ein Programm ohne Tastatureingabe und bricht mit dessen Ausgabe ab, wenn es scheitert."""
    with tempfile.TemporaryDirectory() as profil:                        # eigenes FreeCAD-Profil, deine Einstellungen bleiben unberührt
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "FREECAD_USER_HOME": profil, "ROVER": str(ZIEL), **{k: str(v) for k, v in umgebung.items()}}
        p = subprocess.run([str(b) for b in befehl], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env, timeout=900)
    aus = "\n".join(z for z in p.stdout.splitlines() if z.strip() and not z.startswith(("This plugin", "No valid GL", "QOpenGL", "(qt.qpa", "OCCT(trace)")))
    if p.returncode:
        raise SystemExit(f"Fehler in {' '.join(map(str, befehl))}\n{aus[-3000:]}")
    return aus


def fem_auftraege(auftraege, arbeit, gleichzeitig=4):
    """Rechnet mehrere FEM-Aufträge gleichzeitig. auftraege = {Name: Auftragstext}. Liefert {Name: Ergebnis}."""
    def einer(paar):
        name, text = paar
        ziel = Path(arbeit) / f"{name}.json"
        lauf([FC / "freecadcmd", QUELLEN / "rover_fem.py"], AUFTRAG=text, ZIEL=ziel, ARBEIT=Path(arbeit) / name, OMP_NUM_THREADS=max(1, KERNE // gleichzeitig))
        return name, json.loads(ziel.read_text(encoding="utf-8"))
    with ThreadPoolExecutor(gleichzeitig) as pool:
        return dict(pool.map(einer, auftraege.items()))


def schreibe(name, daten, einzug=2):
    datei = ZIEL / name
    datei.parent.mkdir(exist_ok=True)
    datei.write_text(json.dumps(daten, ensure_ascii=False, indent=einzug) + "\n", encoding="utf-8")


def stand_eintragen(dateien):
    """dateien = {Name: (Art, Kennung)}: merkt, mit welchen Maßen eine Datei entstanden ist."""
    pfad = ZIEL / "stand.json"
    stand = json.loads(pfad.read_text(encoding="utf-8")) if pfad.exists() else {}
    for name, (art, kennung) in dateien.items():
        stand[name] = {"haengt_an": art, "kennung": kennung, "sha256": hashlib.sha256((ZIEL / name).read_bytes()).hexdigest()[:16]}
    pfad.write_text(json.dumps(stand, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ Schritte
def neu():
    if (ZIEL / MODELL).exists():
        raise SystemExit(f"{MODELL} gibt es schon. Maße dort in der Tabelle „Masse“ ändern, zum Neuanlegen die Datei erst umbenennen.")
    zeichnung("neu")
    weitergabe.vorlage_relativ(ZIEL / MODELL)


def zeichnung(schritt):
    # Die Zeichnung braucht die Oberfläche von FreeCAD; sie läuft unsichtbar ohne Fenster.
    for ordner in ("FEM", "Quellen", "Blender", "Simulation"):
        (ZIEL / ordner).mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        print(lauf([FC / "freecad", QUELLEN / "rover_zeichnung.py"], QT_QPA_PLATFORM="offscreen", SCHRITT=schritt, OMP_NUM_THREADS=max(1, KERNE // 2), PROTOKOLL=Path(t) / "protokoll")[-300:])


def fem():
    weiten = ("1", "1.5", "2", "3")
    with tempfile.TemporaryDirectory() as arbeit:
        r = fem_auftraege({n: f"netz {n}" for n in weiten}, arbeit)
    schreibe("FEM/Netzstudie.json", {"kennung": r["1"]["kennung"], "laeufe": [r[n][fall] for fall in ("versatz", "ebene") for n in weiten]})
    stand_eintragen({"FEM/Netzstudie.json": ("netzstudie", r["1"]["kennung"])})


def modell():
    zeichnung("ableiten")
    weitergabe.vorlage_relativ(ZIEL / MODELL)


def anzeige_kennung():
    return json.loads((ZIEL / "Quellen" / "netze.json").read_text(encoding="utf-8"))["kennung"]


def film():
    (ZIEL / "Blender").mkdir(exist_ok=True)
    lauf([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python", QUELLEN / "rover_animation.py", "--", "film"])
    weitergabe.blender_pruefen(ZIEL / "Blender" / "Mars-Rover.blend")
    return {f"Blender/Mars-Rover{e}": ("anzeige", anzeige_kennung()) for e in (".blend", "-Film.mp4")}


def simulation():
    (ZIEL / "Simulation").mkdir(exist_ok=True)
    lauf([sys.executable, QUELLEN / "rover_simulation.py"])
    return {"Simulation/Mars-Rover-Simulation.html": ("anzeige", anzeige_kennung())}


def stand():
    print(lauf([FC / "freecadcmd", QUELLEN / "rover_stand.py"]).partition("---\n")[2])


SCHRITTE = {"neu": neu, "stand": stand, "fem": fem, "modell": modell, "film": film, "simulation": simulation}

if __name__ == "__main__":
    wahl = sys.argv[1:] or ["modell", "fem", "film", "simulation"]
    if unbekannt := [w for w in wahl if w not in SCHRITTE]:
        raise SystemExit(f"Unbekannt: {unbekannt}\n{__doc__}")
    for name in [n for n in ("neu", "modell") if n in wahl]:
        t = time.time()
        SCHRITTE[name]()
        print(f"{name}: {time.time() - t:.0f} s", flush=True)
    rest = [n for n in ("fem", "film", "simulation") if n in wahl]
    with ThreadPoolExecutor(3) as pool:
        for name, (dateien, t) in zip(rest, pool.map(lambda n: (lambda t0: (SCHRITTE[n](), time.time() - t0))(time.time()), rest)):
            if dateien:
                stand_eintragen(dateien)
            print(f"{name}: {t:.0f} s", flush=True)
    if "stand" in wahl:
        stand()
