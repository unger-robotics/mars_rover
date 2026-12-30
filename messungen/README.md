# Messblatt MR-01

[Versuchsanleitung](../docs/projekt/GalaxyRVR-Praxis.md) · [CSV-Vorlage mit Messplan](MR-01-Vorlage.csv)

Die Vorlage enthält **120 geplante Einzelbeobachtungen**. Für Ultraschall, IR links und IR rechts sind je zwei Materialien, vier Referenzabstände und fünf Wiederholungen eingetragen. Alle Messwerte und Statusfelder sind leer. Eine Kopie je Aufbau als `MR-01-JJJJ-MM-TT-01.csv` anlegen. Diese Rohdateien bleiben über die lokale Git-Regel aus der Versionsverwaltung heraus.

Mit dem ersten Block für Ultraschall beginnen. Eine Zeile mit leerem `status` ist noch offen und zählt weder als Versuch noch als Ausfall. Für einen abgelesenen Wert `ok` eintragen, ein ausgebliebenes Echo als `no_echo` erfassen. Für die IR-Blöcke die Platte auf den jeweiligen Sensor ausrichten und nur dessen Anzeige übernehmen.

| Spalte | Bedeutung |
|:---|:---|
| `run_id`, `date`, `git_commit` | Kennung des Versuchs, Datum als JJJJ-MM-TT, Stand der eingesetzten Software. Lokale Änderungen unter `notes` ergänzen. |
| `sketch`, `sensor` | `ultraschall` mit `sonar` oder `ir` mit `ir_left` bzw. `ir_right` |
| `target`, `reference_mm`, `trial` | Heller Karton oder dunkler Stoff, Referenzabstand von der Sensorfront in mm, Wiederholung 1 bis 5 |
| `echo_us`, `distance_mm` | Nur bei gültigem Ultraschallecho. Rohdauer in µs, angezeigter Abstand in cm mal 10. |
| `ir_level` | Nur für IR. `LOW` für „BLOCKIERT“, `HIGH` für „Frei“. |
| `status`, `notes` | `ok`, `no_echo` oder `invalid`. Messmittel, Ausrichtung, Licht und Auffälligkeiten mitführen. |

Für jede Einzelbeobachtung eine Zeile schreiben. Komma als Trennzeichen und Dezimalpunkt verwenden. Bei fehlendem Echo bleiben beide Messfelder leer. Die Werte 0 und 999 sind dafür ungeeignet. IR und Ultraschall werden mit getrennten Sketchen erfasst und über Material, Abstand und Aufbau verglichen. Eine gemeinsame Zeitbasis besteht dabei nicht.

Fehler in mm = Median der gültigen Abstände minus Referenz. Ausfälle gesondert zählen. Als IR-Trefferquote die Zahl der LOW-Pegel durch die Zahl der gültigen IR-Beobachtungen teilen. Bei null gültigen Beobachtungen keine Quote angeben.
