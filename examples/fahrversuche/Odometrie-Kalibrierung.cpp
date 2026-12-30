/**
 * @file    main.cpp
 * @brief   Phase 1 Abschluss: Die "Quadrat-Mission".
 * @details Testet Odometrie (50cm) und Gyro (90°) im Zusammenspiel.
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

// Seitenlänge des Quadrats
constexpr float SIDE_LENGTH_CM = 50.0f;
// Nachlauf-Korrektur für Drehungen
constexpr float TURN_INERTIA_DEG = 2.5f;

// ==========================================================================
// GLOBALE INSTANZEN
// ==========================================================================

Logic::Odometry odometry;
float globalYawAngle = 0.0f;

// Zustände für unsere Mission
enum class MissionState {
    LEG_1,
    TURN_1,
    LEG_2,
    TURN_2,
    LEG_3,
    TURN_3,
    LEG_4,
    DONE
};

MissionState currentState = MissionState::LEG_1;

// Start-Koordinaten für das aktuelle Segment
float startX = 0.0f;
float startY = 0.0f;

// ==========================================================================
// HELPER
// ==========================================================================

void perform_turn(float targetAngleDeg) {
    Serial.print(F(">>> DREHUNG: "));
    Serial.println(targetAngleDeg);
    HAL::Motor::stop();
    delay(500);
    if (!Experiment::check_imu())
        return;

    float currentAngle = 0.0f;
    const uint32_t turn_start_ms = millis();
    if (!Experiment::check_turn(turn_start_ms))
        return;
    unsigned long lastTime = turn_start_ms;

    HAL::Motor::set_pwm(-TURN_SPEED, TURN_SPEED); // Links drehen

    while (abs(currentAngle) < (targetAngleDeg - TURN_INERTIA_DEG)) {
        if (!Experiment::check_imu() || !Experiment::check_turn(turn_start_ms))
            return;
        unsigned long now = millis();
        float dt = (now - lastTime) / 1000.0f;
        lastTime = now;

        float rate = HAL::Sensor::get_yaw_rate_dps();
        currentAngle += rate * dt;

        if (abs(rate) > 0.3f)
            globalYawAngle += rate * dt;

        odometry.update(globalYawAngle, dt, HAL::Sensor::get_battery_voltage_v(),
                        false);
    }
    HAL::Motor::stop();
    delay(1000);
    Logic::DriveAssistant::init();

    // Startpunkt für das nächste Segment neu setzen
    startX = odometry.get_x_cm();
    startY = odometry.get_y_cm();
}

// Berechnet Distanz seit Start des aktuellen Segments (Pythagoras)
float get_distance_driven_cm() {
    float dx = odometry.get_x_cm() - startX;
    float dy = odometry.get_y_cm() - startY;
    return sqrt(dx * dx + dy * dy);
}

// ==========================================================================
// MAIN
// ==========================================================================

void setup() {
    Serial.begin(115200);
    delay(1000);
    Serial.println(F("=== MISSION: QUADRAT FAHREN ==="));

    if (!Experiment::begin(100))
        return;
    Logic::DriveAssistant::init();
    odometry.reset();

    Serial.println(F("--> START in 3 Sekunden..."));
    delay(3000);

    startX = odometry.get_x_cm();
    startY = odometry.get_y_cm();
}

void loop() {
    // 1. Zeit & Physik Update
    static unsigned long lastLoopTime = 0;
    unsigned long now = millis();
    float dt = (now - lastLoopTime) / 1000.0f;
    lastLoopTime = now;
    if (dt > 0.1f)
        dt = 0.0f;

    if (!Experiment::check_imu())
        return;
    float yawRate = HAL::Sensor::get_yaw_rate_dps();
    if (abs(yawRate) > 0.3f)
        globalYawAngle += yawRate * dt;

    // Odometrie läuft immer mit, wenn wir nicht im Turn sind (dort manuell)
    // Wir übergeben 'true' (moving), es sei denn wir sind fertig.
    bool isActive = (currentState != MissionState::DONE);
    odometry.update(globalYawAngle, dt, HAL::Sensor::get_battery_voltage_v(),
                    isActive);

    // 2. State Machine
    switch (currentState) {

    // --- GERADEAUS-PHASEN ---
    case MissionState::LEG_1:
    case MissionState::LEG_2:
    case MissionState::LEG_3:
    case MissionState::LEG_4:
        if (!Logic::DriveAssistant::update(CRUISE_SPEED)) {
            Experiment::lock(F("Kippgrenze"));
            return;
        }

        if (get_distance_driven_cm() >= SIDE_LENGTH_CM) {
            HAL::Motor::stop();
            Serial.println(F("Schenkel fertig."));

            // Zustands-Wechsel
            if (currentState == MissionState::LEG_1)
                currentState = MissionState::TURN_1;
            else if (currentState == MissionState::LEG_2)
                currentState = MissionState::TURN_2;
            else if (currentState == MissionState::LEG_3)
                currentState = MissionState::TURN_3;
            else if (currentState == MissionState::LEG_4)
                currentState = MissionState::DONE;
        }
        break;

    // --- DREH-PHASEN ---
    case MissionState::TURN_1:
        perform_turn(90.0f);
        if (Experiment::locked)
            return;
        currentState = MissionState::LEG_2;
        break;
    case MissionState::TURN_2:
        perform_turn(90.0f);
        if (Experiment::locked)
            return;
        currentState = MissionState::LEG_3;
        break;
    case MissionState::TURN_3:
        perform_turn(90.0f);
        if (Experiment::locked)
            return;
        currentState = MissionState::LEG_4;
        break;

    // --- ENDE ---
    case MissionState::DONE:
        HAL::Motor::stop();
        // Optional: LED blinken oder Kamera wackeln als Jubel
        break;
    }

    // Debug Ausgabe
    static unsigned long lastPrint = 0;
    if (now - lastPrint > 500) {
        lastPrint = now;
        Serial.print(F("State: "));
        Serial.print((int)currentState);
        Serial.print(F(" | SegDist: "));
        Serial.print(get_distance_driven_cm());
        Serial.print(F(" | X:"));
        Serial.print(odometry.get_x_cm());
        Serial.print(F(" Y:"));
        Serial.println(odometry.get_y_cm());
    }

    delay(5);
}
