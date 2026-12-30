#!/usr/bin/env bash
# Prüft die acht Übersetzungseinheiten der Fahrfirmware mit den Regeln aus Ausgabe 3.
set -euo pipefail
export LC_ALL=C
report=.pio/konventionen
pkg=${PLATFORMIO_PACKAGES_DIR:-"${PLATFORMIO_CORE_DIR:-$HOME/.platformio}/packages"}
core="$pkg/framework-arduino-avr"
avr="$pkg/toolchain-atmelavr"
tidy=${CLANG_TIDY:-$(command -v clang-tidy || echo /opt/homebrew/opt/llvm/bin/clang-tidy)}
if [[ ! -x "$tidy" || ! -f "$core/cores/arduino/Arduino.h" || ! -f .pio/libdeps/uno/SoftPWM/SoftPWM.h || ! -f .pio/libdeps/uno/Servo/src/Servo.h ]]; then
    echo "Voraussetzungen prüfen: CLANG_TIDY (Pfad zum Programm) und pio pkg install -e uno" >&2
    exit 2
fi
mkdir -p "$report"
# Die AVR-Header dienen hier nur der Analyse. Keine Objektdatei wird übernommen.
"$tidy" --config-file=.clang-tidy --header-filter='(src/|include/)' src/main.cpp src/hal/*.cpp src/logic/*.cpp -- \
    --target=avr -mmcu=atmega328p -std=gnu++17 -fno-exceptions -fno-threadsafe-statics \
    -DARDUINO_AVR_UNO -DF_CPU=16000000L -DARDUINO_ARCH_AVR -DARDUINO=10808 \
    -Iinclude -Isrc -isystem "$core/libraries/Wire/src" -isystem .pio/libdeps/uno/Servo/src \
    -isystem .pio/libdeps/uno/SoftPWM -isystem "$core/cores/arduino" -isystem "$core/variants/standard" \
    -isystem "$avr/avr/include" -isystem "$avr"/lib/gcc/avr/*/include \
    > "$report/clang.log" 2>&1 || { cat "$report/clang.log" >&2; exit 2; }
# Ein Header kann aus mehreren Dateien eingebunden werden. Pro Stelle nur einmal zählen.
awk -v prefix="$PWD/" '/warning: .*\[readability-identifier-naming\]/ {
    print (index($0, prefix) == 1 ? substr($0, length(prefix) + 1) : $0)
}' "$report/clang.log" | sort -u > "$report/namen.txt"
{
    cat Doxyfile
    cat <<'DOXY'

INPUT                  = include src test/host/rover_test.cpp
USE_MDFILE_AS_MAINPAGE =
OUTPUT_DIRECTORY       = .pio/konventionen
HAVE_DOT               = NO
EXTRACT_ALL            = NO
WARNINGS               = YES
WARN_IF_UNDOCUMENTED   = YES
WARN_IF_DOC_ERROR      = YES
WARN_IF_INCOMPLETE_DOC = YES
WARN_NO_PARAMDOC       = YES
DOXY
} | doxygen - > "$report/doxygen.log" 2>&1 || { cat "$report/doxygen.log" >&2; exit 2; }
sed -n '/warning:/p' "$report/doxygen.log" > "$report/kommentare.txt"
awk 'END {print NR " Namenshinweise in " FILENAME}' "$report/namen.txt"
awk 'END {print NR " Doxygen-Warnungen in " FILENAME}' "$report/kommentare.txt"
if [[ -s "$report/namen.txt" || -s "$report/kommentare.txt" ]]; then
    echo "Abweichungen im Bestand. Die Prüfung ändert keine Bezeichner oder Kommentare." >&2
    exit 1
fi
