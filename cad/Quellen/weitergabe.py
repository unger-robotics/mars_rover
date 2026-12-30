"""Entfernt Rechnerpfade aus den Ausgabeformaten, bevor die Prüfsummen entstehen."""
import os
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile


def pruefe(daten):
    if re.search(rb'(?:/Users/|/home/|/private/var/|file:///|[A-Za-z]:[\\/]Users[\\/])', daten):
        raise ValueError("Lokaler Pfad in der Ausgabe. Vor der Weitergabe prüfen.")


def vorlage_relativ(datei):
    """FreeCAD bettet alle Blätter ein. Die externe Vorlagenreferenz bleibt relativ."""
    with tempfile.TemporaryDirectory(dir=datei.parent) as tmp:
        neu = Path(tmp) / datei.name
        with ZipFile(datei) as quelle, ZipFile(neu, "w") as ziel:
            for info in quelle.infolist():
                daten = quelle.read(info)
                if info.filename == "Document.xml":
                    daten, n = re.subn(rb'<String value="[^"]*/Rover-A3\.svg"\s*/>',
                                       b'<String value="Quellen/Vorlagen/Rover-A3.svg"/>', daten)
                    if n != 3:
                        raise ValueError("Die drei Vorlagen der Studie prüfen")
                pruefe(daten)
                ziel.writestr(info, daten)
        with ZipFile(neu) as test:
            if test.testzip() is not None:
                raise ValueError("FCStd-Archiv beschädigt")
        os.replace(neu, datei)


def blender_pruefen(datei):
    """Die Dateiauswahl kann trotz Werkseinstellungen das private Home-Verzeichnis speichern."""
    daten = subprocess.check_output(["zstd", "-qdc", datei])
    # Nur den exakt bekannten, nullterminierten Ordner im festen Zeichenfeld ersetzen.
    # Feldgröße und alle Blockgrenzen bleiben dabei erhalten.
    home = os.fsencode(Path.home())
    if len(home) > 3 and b"\0" + home + b"\0" in daten:
        daten = daten.replace(b"\0" + home + b"\0", b"\0" + b"//".ljust(len(home), b"\0") + b"\0")
        pruefe(daten)
        with tempfile.TemporaryDirectory(dir=datei.parent) as tmp:
            neu = Path(tmp) / datei.name
            subprocess.run(["zstd", "-q", "-o", neu], input=daten, check=True)
            if subprocess.check_output(["zstd", "-qdc", neu]) != daten:
                raise ValueError("Blender-Kompression prüfen")
            os.replace(neu, datei)
    pruefe(daten)
