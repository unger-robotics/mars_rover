/** @file Odometry.h
 * @brief Wegschätzung im Koordinatensystem des Startpunkts.
 */
#pragma once

namespace Logic {

/**
 * @brief Schätzt die Position aus Fahrzeit, Akkuspannung und Gierwinkel.
 *
 * Die positive x-Achse zeigt in Startrichtung. Bei +90° wächst y.
 * Das Modell setzt Vorwärtsfahrt ohne Schlupf voraus. Es wertet keine
 * Raddrehzahlen aus und erkennt weder Blockade noch Ausrollen.
 */
class Odometry {
  public:
    /// Setzt die geschätzte Position beim Start auf (0 cm, 0 cm).
    Odometry();

    /**
     * @brief Addiert den geschätzten Weganteil eines Zeitschritts.
     * @param yaw_deg Gierwinkel in Grad ab Startrichtung, positiv von x nach y.
     * @param dt_s Verstrichene Zeit in Sekunden, mindestens null.
     * @param voltage_v Gemessene Akkuspannung in Volt, mindestens null.
     * @param is_moving Nur bei Vorwärtsfahrt mit Wegfortschritt auf true setzen.
     * @pre Alle Zahlen müssen endlich sein. Der Aufrufer prüft die Messwerte.
     * @post Bei false oder einem Zeitschritt von null bleibt die Position gleich.
     */
    void update(float yaw_deg, float dt_s, float voltage_v, bool is_moving);

    /**
     * @brief Liest die geschätzte Längsposition.
     * @return x in cm relativ zum Ursprung, positiv in Startrichtung.
     */
    float get_x_cm() const { return x_cm_; }

    /**
     * @brief Liest die geschätzte Querposition.
     * @return y in cm relativ zum Ursprung, positiv in Richtung +90°.
     */
    float get_y_cm() const { return y_cm_; }

    /// Setzt beide Koordinaten auf null. Die Winkelreferenz verwaltet der Aufrufer.
    void reset();

  private:
    float x_cm_;
    float y_cm_;

    // Kalibrierung aus Phase 1.2 mit 193 cm gemessenem Weg bei 200 cm Sollweg.
    static constexpr float reference_speed_cm_per_s = 30.40f;
    static constexpr float reference_voltage_v = 8.08f;
};

} // namespace Logic
