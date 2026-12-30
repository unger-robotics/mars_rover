# 🤝 Leitfaden für Code-Beiträge (CONTRIBUTING)

Willkommen beim **GalaxyRVR-Profi-Projekt**!

Dieses Projekt verfolgt einen hohen Standard in Bezug auf Software-Architektur und Dokumentationsqualität.
Unsere Philosophie ist die **doppelte Legitimation**: Der Code muss technisch exzellent (effizient, sicher, deterministisch) sein und gleichzeitig seine Funktionsweise didaktisch klar für Lernende vermitteln.

Bitte lesen Sie diesen Leitfaden sorgfältig durch, bevor Sie einen Pull Request (PR) einreichen.

---

## 1. Architektur-Regeln (Separation of Concerns)

Das Projekt nutzt eine strikte **3-Schichten-Architektur**.
Jeder Beitrag muss eindeutig einer dieser Ebenen zugeordnet werden.
**Verletzungen der Abhängigkeitsrichtung führen zur Ablehnung des PRs.**

### 1.1 Schichtenübersicht

| Schicht          | Verzeichnis      | Zweck & Verantwortung                                      | Erlaubte Abhängigkeiten                                  |
|:-----------------|:-----------------|:-----------------------------------------------------------|:---------------------------------------------------------|
| **1. Application** | `src/main.cpp`   | **Was** passiert wann? (FSM, Setup, Not-Aus).              | Kennt `Logic` & `HAL`.                                   |
| **2. Logic** | `src/logic/`     | **Wie** wird geregelt? (PID, Kinematik, Filter).           | Kennt nur `HAL`. Keine direkten Hardware-Pins nutzen!    |
| **3. HAL** | `src/hal/`       | **Womit** wird gearbeitet? (Treiber, Register, I²C, PWM).  | Kennt niemanden über sich. Keine Logic-Header einbinden! |

### 1.2 Goldene Regel der Abhängigkeit

Code darf nur Module importieren (`#include`), die **architektonisch unter ihm** stehen. Daten fließen von unten nach oben, Befehle von oben nach unten.

```mermaid
graph TD;
    Application --> Logic;
    Logic --> HAL;
    HAL --> Hardware;
```

-----

## 2\. Coding Guidelines

Wir schreiben Embedded-C++, das deterministisch, lesbar und ressourcenschonend ist.

Für neue Projektteile gelten die [vier Leitfäden](docs/konventionen/). C++-Funktionen und Variablen verwenden `snake_case`, Klassen `PascalCase`, private Felder einen abschließenden Unterstrich. Namen wie `get_yaw_rate_dps` und `x_cm_` tragen die Einheit. Vorgegebene Arduino-Schnittstellen bleiben erhalten. Öffentliche Verträge mit Einheit, Messbezug und Fehlerreaktion stehen einmal am Header.

### 2.1 C++-Standards & Typisierung

  * **Versionierung:**

      * **AVR (Arduino Uno):** C++17
          * *Einschränkung:* Keine STL, kein `std::vector`, kein `new`/`delete` zur Laufzeit (Heap-Fragmentierung vermeiden\!).
      * **XIAO-Fahrprofile und Boardtest:** C++20
          * *Feature:* STL erlaubt, `std::vector` erlaubt (mit Bedacht).

  * **Strenge Typen:**

      * Nutzen Sie `enum class` für Zustände, um Namenskonflikte zu vermeiden.
      * Vermeiden Sie `#define`-Makros für Konstanten; nutzen Sie stattdessen `constexpr` für Typsicherheit.

**Beispiele:**

🔴 **Schlecht (C-Style Makro):**

```cpp
#define SPEED 100
```

🟢 **Gut (Typsichere Konstante):**

```cpp
constexpr uint8_t cruise_pwm = 100;
```

### 2.2 Zeitverhalten (Non-Blocking I/O)

Für neue Funktionen in `loop()` und in Logik-Modulen ohne `delay()` arbeiten. Bekannte Ausnahmen im Bestand sind der Schleifentakt und die blockierende Wende. Auch während der Drehung bleiben die Sensorprüfungen aktiv.
Das System muss jederzeit reaktionsfähig bleiben (z. B. für Not-Aus-Signale oder Sensor-Updates).

Zeitsteuerung erfolgt ausschließlich über die Messung vergangener Zeit (Delta-Time):

$$ t_{\text{now}} - t_{\text{last}} \ge \Delta t $$

**Richtiges Pattern:**

```cpp
static unsigned long last_execution_ms = 0;
unsigned long now = millis();

if (now - last_execution_ms >= interval_ms) {
    last_execution_ms = now;
    // ... Aktion durchführen ...
}
```

### 2.3 Dokumentation (Doxygen)

Code ohne Dokumentation existiert für uns nicht.
Wir nutzen Doxygen mit spezifischen Custom-Tags, um technische Zusammenhänge und Sicherheitsaspekte hervorzuheben.

**Pflicht für alle Header-Files (`.h`):**

  * `@brief` – Kurze, prägnante Beschreibung der Klasse/Funktion.
  * `@details` – Ausführliche Erklärung der Algorithmen (gerne mit LaTeX-Formeln für mathematische Hintergründe).
  * `@param` / `@return` – Beschreibung der Ein- und Ausgabewerte.

**Projekt-spezifische Tags (Wichtig):**

Nutzen Sie diese Tags, um Kontext zu schaffen:

  * `@safety` – Beschreibt Sicherheitsmechanismen.
      * *Beispiel:* „Stoppt Motoren sofort bei Verbindungsverlust.“
  * `@hardware` – Listet physische Abhängigkeiten auf.
      * *Beispiel:* „Benötigt Timer1 für PWM-Erzeugung.“
  * `@unit` – Gibt die physikalische Einheit an.
      * *Beispiele:* `m/s`, `PWM (0–255)`, `°/s`, `cm`.

-----

## 3\. Workflow & Git

Der [Firmware-Auftrag V0.2](docs/projekt/Anforderungsauftrag-V0.2.md) und der [Lernweg Curiosity V0.2](docs/projekt/Anforderungsauftrag-Curiosity-V0.2.md) sind getrennte Planungsfassungen. Bei Änderungen die Lernmodule C01 bis C12, die optionalen Versuche MR-01 bis MR-10 und die Voraussetzungen aus AP0 bis AP10 gegeneinander prüfen. Die Vorfassungen bleiben eigenständig lesbar.

`make curiosity` setzt den Lernweg, `make auftrag` den Firmware-Auftrag. Mit `make doku` die [Handreichungen](docs/README.md) einschließlich der einseitigen Lernübersicht bauen. Die zwölf Modulverweise in Markdown und HTML prüfen. Die [Entwicklerinfo](docs/projekt/Entwicklerinfo.md) nennt die Voraussetzungen.

### 3.1 Commit-Messages

Wir folgen der **Conventional-Commits**-Konvention, um die Git-Historie automatisch auswertbar und lesbar zu halten:

  * `feat(scope): ...`
      * für neue Funktionen (z. B. `feat(hal): add support for QMC6310 compass`)
  * `fix(scope): ...`
      * für Fehlerbehebungen (z. B. `fix(logic): correct PID windup on collision`)
  * `docs: ...`
      * für reine Dokumentationsänderungen
  * `refactor: ...`
      * für Code-Umbau ohne Funktionsänderung (z. B. Variablennamen ändern, Code verschieben)

### 3.2 Pull-Request-Checkliste

Bevor Sie einen PR öffnen, prüfen Sie bitte folgende Punkte:

  - [ ] `make test` ausführen und Abweichungen mit Testkennung festhalten. `make fehlerfaelle` wiederholt gezielt F1 bis F3.
  - [ ] `make konventionen` ohne Namenshinweise oder Doxygen-Warnungen abschließen. Die Voraussetzungen stehen im [Prüfprotokoll](docs/projekt/README.md).
  - [ ] `make uno` und die betroffenen [Einzelbeispiele](examples/README.md) bauen. Mit `make xiao` die beiden XIAO-Fahrprofile getrennt vom Boardtest bauen. Der Boardtest belegt nur die Funktion des Beispiels.
  - [ ] Vor dem Commit Repository, Dateiauswahl und `git diff --cached --check` prüfen. Rohmessungen und erzeugte Dokumente bleiben lokal.
  - [ ] **Architektur:** Wurde die Schichtentrennung (HAL / Logic / App) eingehalten?
  - [ ] **Doku:** Haben neue Funktionen entsprechende Doxygen-Kommentare inkl. `@safety` / `@unit`-Tags?
  - [ ] **Format:** Wurde der Code formatiert (Clang-Format / CppStyle)?

-----

Vielen Dank, dass Sie dazu beitragen, den GalaxyRVR besser zu machen\! 🚀

