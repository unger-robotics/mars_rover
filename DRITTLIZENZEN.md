# Herkunft und Drittlizenzen · mars_rover

[Geltungsbereiche und Ausnahmen](LIZENZ.md) · [Nutzungsrechte](docs/nutzungsrechte.md) · Stand 01.01.2027

## Referenzbausatz und CAD

[Herstellerquellen und eigener WLAN-Plan](docs/hardware/QUELLEN.md) beschreiben den Bezug zu SunFounder GalaxyRVR, Arduino und ESP32-CAM. `docs/images/aiCAM_Wlan_IP.svg` und die daraus erzeugte PNG-Datei zeigen den Netzwerkaufbau schematisch. Fremde Fotos, Handbücher und Produktkennzeichen bleiben außerhalb der Freigabe.

Für den übrigen Projektcode gilt der [MIT-Text von 2025](LICENSE-MIT). Für Konstruktion, Rahmen, Skripte, Film und beide Vorschauen gilt die [MIT-Regel der CAD-Lernstudie](cad/LICENSE.md). Die Einzeldatei der Simulation enthält die [MIT-Lizenz von Three.js r188](cad/Quellen/Vorlagen/three-LICENSE.txt).

## Eingebundene Bibliotheken

[Hauptprojekt](platformio.ini) und [Beispiele](examples/platformio.ini) verwenden dieselben PlatformIO-Vorgaben. Der geprüfte lokale Stand beider Umgebungen ist unten angegeben. Die Versionsbereiche erlauben spätere Änderungen.

| Bibliothek | Vorgabe | Lokal | Bei Weitergabe |
|---|---|---|---|
| [Arduino Servo](https://github.com/arduino-libraries/Servo) | `^1.2.1` | 1.3.0 | [LGPL 2.1](LICENSES/Dritte/Servo.txt), Bibliothekshinweise beibehalten, bei gelinkter Firmware insbesondere zugehörige Bibliotheksquellen und erneutes Linken ermöglichen |
| [SoftPWM](https://github.com/bhagman/SoftPWM), Brett Hagman | `^1.0.0` | 1.0.1 | [MIT](LICENSES/Dritte/SoftPWM.txt), Erlaubnistext und Copyright mitgeben |

Die [Infografik](docs/hardware/Infografik.html) bezieht [MathJax 3.2.2](https://github.com/mathjax/MathJax/tree/3.2.2) extern über jsDelivr. Es gilt [Apache 2.0](LICENSES/Dritte/Apache-2.0.txt).

## KI-Mitwirkung

Im Projektverlauf nennt der Commit [`41dc5bc`](https://github.com/unger-robotics/mars_rover/commit/41dc5bc) Claude in seiner Mitwirkungszeile. Dieser Nachweis gilt für den betreffenden Beitrag. Am 31.12.2026 unterstützte OpenAI Codex die Arbeiten im Bereich Netzwerkgrafik und Quellenangaben. Am 01.01.2027 unterstützte OpenAI Codex die Kurzfassung der KI-Gesamtübersicht, die Korrektur der Verweise und die Trennung der Lizenztexte. Die Zuordnung fremder Inhalte richtet sich weiterhin nach ihrer Quelle.
