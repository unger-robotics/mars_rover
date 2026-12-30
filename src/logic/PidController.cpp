/**
 * @file       PidController.cpp
 * @brief      Implementierung des diskreten PID-Regelalgorithmus.
 * @author     Jan Unger
 * @version    1.1.0
 *
 * @details
 * Diese Klasse transformiert die physikalische Theorie der Regelungstechnik
 * in ausführbaren Code. Ein PID-Regler versucht, einen gemessenen Istwert
 * an einen gewünschten Sollwert anzunähern, indem er drei Strategien
 * kombiniert:
 *
 * 1. **P (Proportional):** "Gegenwart". Je größer der Fehler, desto stärker der
 * Gegendruck. Vergleichbar mit einer Feder.
 * 2. **I (Integral):** "Vergangenheit". Summiert Fehler über die Zeit auf.
 * Beseitigt bleibende Abweichungen (z.B. wenn der Rover auf schiefem Boden
 * fährt).
 * 3. **D (Derivative):** "Zukunft". Reagiert auf die Änderungsgeschwindigkeit.
 * Wirkt wie ein Stoßdämpfer, der ein Überschwingen verhindert.
 *
 * **Mathematisches Modell (Diskretisierung):**
 * Da der Mikrocontroller in Zeitschritten (Ticks) arbeitet, werden Integrale zu
 * Summen und Differentiale zu Differenzenquotienten:
 * @f$ u(t) = K_p \cdot e(t) + K_i \cdot \sum (e \cdot \Delta t) + K_d \cdot
 * \frac{e(t) - e(t-1)}{\Delta t} @f$
 */

#include "logic/PidController.h"
#include <math.h>

namespace Logic {

PidController::PidController(float kp, float ki, float kd)
    : kp_(kp), ki_(ki), kd_(kd), previous_error_(0.0f), integral_(0.0f) {}

float PidController::compute(float setpoint, float measured, float dt_s) {
    float error = setpoint - measured;
    float proportional = kp_ * error;

    // Das Limit betrifft den gespeicherten Fehler, unabhängig vom I-Faktor.
    integral_ += error * dt_s;
    if (integral_ > integral_limit_) {
        integral_ = integral_limit_;
    } else if (integral_ < -integral_limit_) {
        integral_ = -integral_limit_;
    }
    float integral_term = ki_ * integral_;

    // Sehr kurze Zeitschritte würden Messrauschen im Differenzenquotienten verstärken.
    float derivative = 0.0f;
    if (dt_s > 0.0001f) {
        float error_rate = (error - previous_error_) / dt_s;
        derivative = kd_ * error_rate;
    }

    previous_error_ = error;
    return proportional + integral_term + derivative;
}

void PidController::reset() {
    previous_error_ = 0.0f;
    integral_ = 0.0f;
}

void PidController::set_tunings(float kp, float ki, float kd) {
    kp_ = kp;
    ki_ = ki;
    kd_ = kd;
}

} // namespace Logic
