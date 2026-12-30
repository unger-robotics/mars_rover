/**
 * @file       DriveAssistant.cpp
 * @brief      Logik-Modul für assistierte Geradeausfahrt und Kippschutz.
 *
 * @details
 * Dieses Modul implementiert einen Regelkreis (Closed Loop Control), der den
 * Rover softwareseitig stabilisiert. Es kompensiert mechanische Imperfektionen
 * und äußere Störungen.
 *
 * **Architektur & Regelungstechnik:**
 * - **Feed-Forward (Steuerung):** Der statische `BIAS_TRIM` gleicht permanente
 * Hardware-Asymmetrien (z.B. unterschiedliche Reibung im Getriebe) aus,
 * bevor der Regler eingreift.
 * - **Feedback (Regelung):** Der PID-Regler (hier als reiner P-Regler
 * konfiguriert) reagiert auf dynamische Störungen (Teppichkanten, Schlupf).
 *
 * @author     Jan Unger
 * @version    1.4.0 (Final Phase 1)
 * @date       2025-11-25
 */

#include "logic/DriveAssistant.h"
#include "hal/Motor.h"
#include "hal/Sensor.h"
#include "logic/PidController.h"
#include <Arduino.h>

namespace Logic::DriveAssistant {

// ==========================================================================
// 1. REGLER-KONFIGURATION (TUNING)
// ==========================================================================

/**
 * @brief   PID-Koeffizienten für die Gierraten-Stabilisierung.
 *
 * @details
 * Konfiguration für "Soft-Response" um Oszillationen (Zittern) zu vermeiden.
 * - $K_p = 0.6$: Sanfte proportionale Gegenreaktion.
 * - $K_i = 0.0$: Deaktiviert, um "Integral Windup" (Drift) zu verhindern.
 * - $K_d = 0.0$: Deaktiviert, um Rauschverstärkung ("Derivative Kick") bei
 * Vibrationen zu meiden.
 */
static Logic::PidController yaw_pid(0.6f, 0.0f, 0.0f);

/**
 * @brief   Schwellenwert für Signal-Rausch-Unterdrückung.
 * @unit    Grad pro Sekunde (°/s)
 *
 * @details
 * Gyroskope rauschen minimal, auch im Stillstand. Werte unterhalb dieses Limits
 * werden als "0.0" interpretiert, um unnötige Regel-Eingriffe zu verhindern.
 *
 * @hardware MPU6050 Rauschverhalten
 */
constexpr float DEADZONE_DPS = 0.3f;

/**
 * @brief   Statischer Geradeauslauf-Ausgleich (Feed-Forward Bias).
 *
 * @details
 * Dient der Kompensation mechanischer Asymmetrien (z.B. linker Motor läuft
 * schwergängiger als rechter).
 *
 * **Wirkungsweise:**
 * - Positiver Wert: Reduziert Links, erhöht Rechts -> Steuert nach LINKS.
 * - Negativer Wert: Erhöht Links, reduziert Rechts -> Steuert nach RECHTS.
 *
 * @note    Wurde empirisch auf 5 ermittelt (Rover zog leicht nach rechts).
 */
constexpr int BIAS_TRIM = 5;

/**
 * @brief   Grenze für den Betrag der Längsneigung in Grad während der Geradeausfahrt.
 * @safety  Oberhalb der Grenze muss der Aufrufer den Antrieb stoppen.
 */
constexpr float MAX_PITCH_DEG = 45.0f;

// ==========================================================================
// 2. INTERNE ZUSTANDSVARIABLEN
// ==========================================================================

/// Zeitstempel in ms seit dem Start, zuletzt in init() oder update() erfasst.
static unsigned long last_update_ms = 0;

// ==========================================================================
// 3. IMPLEMENTIERUNG
// ==========================================================================

void init() {
    yaw_pid.reset();
    last_update_ms = millis();
}

bool update(uint8_t base_pwm) {
    unsigned long now_ms = millis();

    // A. Zeitbasis (Delta t) berechnen
    // Nötig für korrekte physikalische Einheiten im Regler (falls I/D genutzt).
    float dt_s = (now_ms - last_update_ms) / 1000.0f;
    last_update_ms = now_ms;

    // Schutz gegen Zeitsprünge (z.B. bei Debugging-Pausen)
    if (dt_s > 0.1f || dt_s <= 0.0f) {
        dt_s = 0.0f;
    }

    // B. Sensor-Fusion Abfrage
    float pitch_deg = HAL::Sensor::get_pitch_deg();
    float yaw_rate_dps = HAL::Sensor::get_yaw_rate_dps();

    // C. Sicherheits-Check (Safety Layer)
    if (abs(pitch_deg) > MAX_PITCH_DEG) {
        // Rückgabe false signalisiert der Main-Loop: "Unsicherer Zustand!"
        return false;
    }

    // D. Regelungs-Logik
    float correction_pwm = 0.0f;

    // Deadzone-Filterung: Nur regeln, wenn Bewegung > Rauschen
    if (abs(yaw_rate_dps) > DEADZONE_DPS) {
        // Sollwert: 0.0°/s (Keine Drehung)
        // Istwert:  yaw_rate_dps (Aktuelle Drehung)
        correction_pwm = yaw_pid.compute(0.0f, yaw_rate_dps, dt_s);
    } else {
        // WICHTIG: Reset im Ruhezustand
        // Verhindert, dass der Regler "Geisterfehler" aus der Vergangenheit
        // speichert, wenn der Rover eigentlich geradeaus fährt.
        yaw_pid.reset();
        correction_pwm = 0.0f;
    }

    // E. Aktuator-Mixing (Output Stage)
    // Die finale Geschwindigkeit setzt sich additiv zusammen:
    // $$ v_{out} = v_{basis} \pm (u_{pid} + u_{bias}) $$

    // Bias-Logik: Ein positiver BIAS_TRIM (5) bedeutet, wir wollen nach LINKS
    // korrigieren. Dafür muss Rechts schneller (+) und Links langsamer (-)
    // werden.
    int left_pwm =
        static_cast<int>(base_pwm) - static_cast<int>(correction_pwm) - BIAS_TRIM;
    int right_pwm =
        static_cast<int>(base_pwm) + static_cast<int>(correction_pwm) + BIAS_TRIM;

    // Hardware-Schutz: Werte auf zulässigen PWM-Bereich begrenzen
    left_pwm = constrain(left_pwm, -255, 255);
    right_pwm = constrain(right_pwm, -255, 255);

    HAL::Motor::set_pwm(left_pwm, right_pwm);

    // F. Telemetrie (Debug)
    // Ausgabe auf 5Hz limitiert, um den Bus nicht zu fluten
    static unsigned long last_debug_ms = 0;
    if (now_ms - last_debug_ms > 200) {
        last_debug_ms = now_ms;
        Serial.print(F("Gier:"));
        Serial.print(yaw_rate_dps, 2);
        Serial.print(F(" | Bias:"));
        Serial.print(BIAS_TRIM);
        Serial.print(F(" -> L:"));
        Serial.print(left_pwm);
        Serial.print(F(" R:"));
        Serial.println(right_pwm);
    }

    return true; // System stabil
}

} // namespace Logic::DriveAssistant
