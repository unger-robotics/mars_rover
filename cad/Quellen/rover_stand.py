"""Vergleicht die abgeleiteten Dateien mit den Maßen in Mars-Rover.FCStd. Aufruf: python3 bauen.py stand"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import rover_modell as rm  # noqa: E402
import rover_netze as rn  # noqa: E402

BEFEHL = {"FEM/Netzstudie.json": "fem", "Blender/": "film", "Simulation/": "simulation"}
ALLE = ["Mars-Rover-Zeichnung-A3.pdf", "Mars-Rover.step", "FEM/Ergebnis.json", "FEM/Netzstudie.json", "Quellen/netze.json", "Blender/Mars-Rover.blend", "Blender/Mars-Rover-Film.mp4", "Simulation/Mars-Rover-Simulation.html"]


def pruefe(ziel):
    """Liefert je Datei (Name, Zustand, Befehl) und für die FEM-Ergebnisse in der FCStd dasselbe."""
    doc = rm.oeffne(ziel)
    jetzt = {art: rm.kennung(doc, art) for art in rm.KENNUNG}
    pfad = os.path.join(ziel, "stand.json")
    stand = json.load(open(pfad, encoding="utf-8")) if os.path.exists(pfad) else {}
    aus = []
    for fall in ("versatz", "ebene"):
        an = doc.getObject(f"FEM_{fall}")
        aus.append((f"FCStd: Ergebnis FEM_{fall}", "fehlt" if not an else "aktuell" if an.Kennung == jetzt["fem"] else "veraltet", "modell"))
    for name in ALLE:
        datei, s = os.path.join(ziel, name), stand.get(name)
        if not os.path.exists(datei) or not s:
            z = "fehlt"
        elif s["kennung"] != jetzt[s["haengt_an"]]:
            z = "veraltet"
        else:
            z = "aktuell" if rn.pruefsumme(datei) == s["sha256"] else "von Hand geändert"
        aus.append((name, z, next((b for a, b in BEFEHL.items() if name.startswith(a)), "modell")))
    return aus


if os.environ.get("ROVER"):
    import traceback
    fehler = 0
    try:
        liste = pruefe(os.environ["ROVER"])
        print("---")
        for name, zustand, befehl in liste:
            print(f"{zustand:18} {name}" + ("" if zustand == "aktuell" else f"   -> python3 bauen.py {befehl}"))
    except Exception:
        traceback.print_exc()
        fehler = 1
    sys.stdout.flush()
    os._exit(fehler)
