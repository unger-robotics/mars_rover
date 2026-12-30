"""Verwende für diese PlatformIO-Bauprobe den gewählten AVR-Compiler."""

import os
from pathlib import Path

Import("env")  # PlatformIO stellt die SCons-Umgebung bereit.
if env.subst("$PIOPLATFORM") == "atmelavr":
    avr_bin = Path(os.environ["AVR_BIN"]).expanduser().resolve()
    if not os.access(avr_bin / "avr-g++", os.X_OK):
        raise SystemExit(f"Kein ausführbares avr-g++ in {avr_bin}")
    env.PrependENVPath("PATH", str(avr_bin))
