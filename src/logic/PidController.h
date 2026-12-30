/**
 * @file       PidController.h
 * @brief      Generische PID-Regler-Klasse.
 *
 * @details
 * Diese Klasse implementiert einen zeitdiskreten PID-Regler
 * (Proportional-Integral-Derivative). Er wird verwendet, um physikalische
 * Größen (wie die Gierrate des Rovers) auf einen gewünschten Sollwert zu
 * regeln.
 *
 * Theorie:
 * - P-Anteil: Reagiert auf den aktuellen Fehler (Gegenwart).
 * - I-Anteil: Reagiert auf aufsummierte Fehler (Vergangenheit / stationäre
 * Genauigkeit).
 * - D-Anteil: Reagiert auf die Änderungsrate des Fehlers (Zukunft / Dämpfung).
 */

#pragma once

#include <Arduino.h> // Nötig für Datentypen und mathematische Hilfsfunktionen

namespace Logic {

/**
 * @brief Berechnet eine Stellgröße aus Sollwert minus Messwert.
 *
 * Die Verstärkungen legen die Einheit des Ausgangs fest. Der Fahrassistent
 * verwendet eine Gierrate in Grad pro Sekunde und eine Korrektur in PWM-Stufen.
 * Die Begrenzung auf den Motorbereich erfolgt erst nach dem Mischen.
 */
class PidController {
  public:
    /**
     * @brief Initialisiert die Verstärkungen und setzt den Reglerspeicher auf null.
     * @param kp Proportionalfaktor für die momentane Regelabweichung.
     * @param ki Integralfaktor für die über Sekunden summierte Abweichung.
     * @param kd Differenzialfaktor für die Änderung der Abweichung pro Sekunde.
     * @pre Alle drei Faktoren sind endlich.
     */
    PidController(float kp, float ki, float kd);

    /**
     * @brief Führt einen Regelschritt aus und aktualisiert den internen Zustand.
     * @param setpoint Sollwert, bei Geradeausfahrt 0 Grad pro Sekunde.
     * @param measured Messwert in derselben Einheit und mit demselben Vorzeichenbezug.
     * @param dt_s Zeit seit dem vorigen Schritt in Sekunden, mindestens null.
     * @return Summe aus P-, I- und D-Anteil ohne Ausgangsbegrenzung.
     * @pre Der Aufrufer übergibt endliche, gültige Werte.
     * @details Bei höchstens 0,0001 s entfällt der D-Anteil. Auch bei null
     * Sekunden wird die aktuelle Abweichung für den nächsten Schritt gespeichert.
     * Der Integralspeicher wird vor der Multiplikation mit ki auf ±100 begrenzt.
     */
    float compute(float setpoint, float measured, float dt_s);

    /// Löscht Integral und vorige Regelabweichung, behält die Verstärkungen.
    void reset();

    /**
     * @brief Ändert die Verstärkungen ohne Rücksetzen des Reglerspeichers.
     * @param kp Neuer endlicher Proportionalfaktor.
     * @param ki Neuer endlicher Integralfaktor.
     * @param kd Neuer endlicher Differenzialfaktor.
     */
    void set_tunings(float kp, float ki, float kd);

  private:
    float kp_;
    float ki_;
    float kd_;
    float previous_error_;
    float integral_;
    const float integral_limit_ = 100.0f;
};

} // namespace Logic
