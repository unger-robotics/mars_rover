"""Ergänzt fehlende Buchstabenziele in kurzen Listen von Doxygen 1.18."""

from pathlib import Path
import re


def complete_index(page: Path) -> int:
    """Setzt das Sprungziel am ersten passenden Listeneintrag, falls es fehlt."""
    html = page.read_text(encoding="utf-8")
    links = set(re.findall(r'href="#(index_[a-z])"', html))
    targets = set(re.findall(r'(?:id|name)="(index_[a-z])"', html))
    missing = links - targets
    for target in sorted(missing):
        # Bei kurzen Listen beginnt der Funktionsname direkt hinter <li>.
        html, count = re.subn(
            rf"^<li>(?={target[-1]})", f'<li id="{target}">', html,
            count=1, flags=re.MULTILINE | re.IGNORECASE,
        )
        if not count:
            raise ValueError(f"{page} enthält keinen Listeneintrag für {target}")
    if missing:
        page.write_text(html, encoding="utf-8")
    return len(missing)


if __name__ == "__main__":
    root = Path("docs/doxygen/html")
    pages = ("functions.html", "functions_func.html", "globals.html", "globals_func.html")
    added = sum(complete_index(root / name) for name in pages if (root / name).is_file())
    print(f"{added} fehlende Buchstabenziele im HTML-Index ergänzt.")
