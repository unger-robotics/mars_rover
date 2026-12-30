"""Setzt die Simulation zu einer einzigen HTML-Datei zusammen, die ohne Internet läuft.

Aufruf über bauen.py simulation. Geometrie, Gelenkpunkte und Massen kommen aus Quellen/netze.json und damit aus
Mars-Rover.FCStd. Die Bewegung steht in Vorlagen/kinematik.js, Aussehen und Ablauf in Vorlagen/simulation.html.
"""
import json
import os
from pathlib import Path

HIER = Path(__file__).resolve().parent
ZIEL = Path(os.environ.get("ROVER", HIER.parent))

netze = json.loads((ZIEL / "Quellen" / "netze.json").read_text(encoding="utf-8"))
seite = (HIER / "Vorlagen" / "simulation.html").read_text(encoding="utf-8")
lizenz = (HIER / "Vorlagen" / "three-LICENSE.txt").read_text(encoding="utf-8").strip()
if "Permission is hereby granted" not in lizenz or "-->" in lizenz:
    raise ValueError("Three.js-Lizenz überprüfen")
teile = {"/*LIZENZ*/": lizenz, "/*THREE*/": (HIER / "Vorlagen" / "three-buendel.min.js").read_text(encoding="utf-8"), "/*KINEMATIK*/": (HIER / "Vorlagen" / "kinematik.js").read_text(encoding="utf-8"),
         "/*NETZE*/": json.dumps(netze, ensure_ascii=False, separators=(",", ":"))}
for marke, inhalt in teile.items():
    if seite.count(marke) != 1 or "</script" in inhalt:
        raise SystemExit(f"{marke} lässt sich nicht einsetzen")
    seite = seite.replace(marke, inhalt)
(ZIEL / "Simulation").mkdir(exist_ok=True)
(ZIEL / "Simulation" / "Mars-Rover-Simulation.html").write_text(seite, encoding="utf-8")
