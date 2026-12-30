/**
 * @file    main.cpp
 * @brief   Finale Firmware Phase 1: PID-Cruise + Odometrie + Obstacle
 * Avoidance.
 * @version 1.4.0 (Phase 1 Gold)
 * @date    2025-11-25
 *
 * @details
 * Kombiniert alle Features aus Phase 1:
 * - PID-Regelung (mit Bias-Trimm) für geraden Lauf.
 * - Odometrie (Koppelnavigation) zur Positionsbestimmung.
 * - Inertia-Kompensierte 180° Wenden bei Hindernissen.
 */

#include "../experiment_guard.h"
#include "Config.h"
#include "hal/Actuator.h"
#include "hal/Motor.h"
#include "hal/Sensor.h"
#include "logic/DriveAssistant.h"
#include "logic/Odometry.h"
#include <Arduino.h>

// ==========================================================================
// KONFIGURATION
// ==========================================================================

constexpr uint8_t CRUISE_SPEED = 100;
constexpr uint8_t TURN_SPEED = 80;
constexpr float STOP_DISTANCE_CM = 15.0f;

// ==========================================================================
// GLOBALE INSTANZEN
// ==========================================================================

Logic::Odometry odometry;
float globalYawAngle = 0.0f;

// ==========================================================================
// HILFSFUNKTIONEN
// ==========================================================================

/**
 * @brief Führt eine 180° Wende aus und aktualisiert dabei die Odometrie.
 */
void perform_turn_180() {
    Serial.println(F(">>> MANÖVER: Wende (180°) <<<"));
    HAL::Motor::stop();
    delay(500);
    if (!Experiment::check_path() ||
        HAL::Sensor::get_ultrasonic_distance_cm() >= STOP_DISTANCE_CM)
        return;

    // Wir wollen 180 Grad drehen.
    // Stoppen bei 177.5 Grad (2.5 Grad Trägheit / Inertia)
    const float targetDelta = 180.0f;
    const float stopThreshold = targetDelta - 2.5f;

    float turnedAmount = 0.0f;
    const uint32_t turn_start_ms = millis();
    if (!Experiment::check_turn(turn_start_ms))
        return;
    unsigned long lastTime = turn_start_ms;

    HAL::Motor::set_pwm(-TURN_SPEED, TURN_SPEED);

    while (abs(turnedAmount) < stopThreshold) {
        if (!Experiment::check_path() || !Experiment::check_turn(turn_start_ms))
            return;
        unsigned long now = millis();
        float dt = (now - lastTime) / 1000.0f;
        lastTime = now;

        float rate = HAL::Sensor::get_yaw_rate_dps();

        // 1. Fortschritt der Drehung messen
        turnedAmount += rate * dt;

        // 2. Globalen Winkel mitführen (wichtig für Rückweg!)
        if (abs(rate) > 0.3f)
            globalYawAngle += rate * dt;

        // 3. Odometrie updaten (im Stand, nur Winkel ändert sich)
        odometry.update(globalYawAngle, dt, HAL::Sensor::get_battery_voltage_v(),
                        false);

    }

    HAL::Motor::stop();
    delay(1000);

    // Regler resetten, da wir jetzt in die Gegenrichtung schauen
    Logic::DriveAssistant::init();
}

// ==========================================================================
// SETUP & LOOP
// ==========================================================================

void setup() {
    Serial.begin(115200);
    delay(1000);
    Serial.println(F("=== GALAXY RVR: PHASE 1 FINAL ==="));

    if (!Experiment::begin(100))
        return;
    Logic::DriveAssistant::init();
    odometry.reset();

    Serial.println(F("--> System bereit. Start in 2s..."));
    delay(2000);
}

void loop() {
    // 1. Zeit & Physik
    static unsigned long lastLoopTime = 0;
    unsigned long now = millis();
    float dt = (now - lastLoopTime) / 1000.0f;
    lastLoopTime = now;
    if (dt > 0.1f)
        dt = 0.0f;

    if (!Experiment::check_path())
        return;

    // Globalen Winkel tracken
    float yawRate = HAL::Sensor::get_yaw_rate_dps();
    if (abs(yawRate) > 0.3f)
        globalYawAngle += yawRate * dt;

    // 2. Logik
    float dist = HAL::Sensor::get_ultrasonic_distance_cm();

    if (dist > 0.1f && dist < STOP_DISTANCE_CM) {
        // Hindernis -> Wenden
        perform_turn_180();
        lastLoopTime = millis(); // Timer reset nach blockierendem Manöver
    } else {
        // Freie Fahrt -> PID Cruise
        bool safe = Logic::DriveAssistant::update(CRUISE_SPEED);
        if (!safe) {
            HAL::Motor::stop();
            while (true)
                delay(100); // Not-Halt
        }

        // Odometrie: Wir fahren (isMoving = true)
        odometry.update(globalYawAngle, dt, HAL::Sensor::get_battery_voltage_v(),
                        true);
    }

    // 3. Telemetrie (alle 1s reicht hier)
    static unsigned long lastPrint = 0;
    if (now - lastPrint > 1000) {
        lastPrint = now;
        Serial.print(F("[POS] X:"));
        Serial.print(odometry.get_x_cm(), 0);
        Serial.print(F(" Y:"));
        Serial.print(odometry.get_y_cm(), 0);
        Serial.print(F(" | Bat:"));
        Serial.print(HAL::Sensor::get_battery_voltage_v(), 1);
        Serial.println(F("V"));
    }

    delay(5);
}
