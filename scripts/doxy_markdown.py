"""Bereite die verlinkten Projektnotizen nur für Doxygen auf."""

from os.path import relpath
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit


def format_quantity(match: re.Match) -> str:
    """Übertrage die im Praxisheft verwendeten siunitx-Einheiten in lesbaren Text."""
    values, unit = match.groups()
    symbols = {
        r"\centi\metre": "cm",
        r"\centi\metre\per\second": "cm/s",
        r"\micro\second": "µs",
        r"\milli\second": "ms",
        r"\second": "s",
        r"\volt": "V",
    }
    if unit not in symbols:
        return f"`{match.group()}`"
    return ", ".join(f"{n.replace('.', ',')} {symbols[unit]}" for n in values.split(";"))


def for_doxygen(source: Path) -> str:
    """Erhalte Markdown-Links und Codebeispiele beim Wechsel vom PDF- zum HTML-Satz."""
    def local_link(match: re.Match) -> str:
        # Bei mehreren README.md im Baum muss Doxygen den Pfad ab Projektwurzel kennen.
        url = urlsplit(match.group(1))
        if url.scheme or url.netloc or not url.path:
            return match.group()
        base = "." if url.path.endswith(".md") else "docs/doxygen/html"
        target = relpath(source.parent / url.path, base)
        return "](" + url._replace(path=target).geturl() + ")"

    text = source.read_text(encoding="utf-8")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)
    anchors = set(re.findall(r"\]\(#([-\w]+)\)", text))

    def heading(match: re.Match) -> str:
        # Nur verlinkte Überschriften erhalten explizite, lesbare Sprungziele.
        slug = re.sub(r"[^\w -]", "", match[1].lower()).replace(" ", "-")
        return match[0] + (" {#" + slug + "}" if slug in anchors else "")

    blocks = re.split(r"(^```.*?^```[ \t]*$)", text, flags=re.M | re.S)
    for i in range(0, len(blocks), 2):
        part = re.sub(r"^\\(?:newpage|renewcommand\{\\UrlFont\}.*|setstretch\{[\d.]+\}.*)$",
                      "", blocks[i], flags=re.M)
        part = re.sub(r"^#+ (.+)$", heading, part, flags=re.M)
        part = part.replace(r"o.\ J.", "o. J.")
        part = re.sub(r"\\qty(?:list)?\{([^}]+)\}\{([^}]+)\}", format_quantity, part)
        part = re.sub(r"\$\$(.*?)\$\$", r"\\f[\1\\f]", part, flags=re.S)
        part = re.sub(r"\$([^$\n]+)\$", r"\\f$\1\\f$", part)
        blocks[i] = re.sub(r"\]\(([^)\n]+)\)", local_link, part)
    return "".join(blocks)


if __name__ == "__main__":
    print(for_doxygen(Path(sys.argv[1])), end="")
