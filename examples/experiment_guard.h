/** @file experiment_guard.h
 * @brief Fehlersperre für die einzeln gebauten Uno-Versuche mit Motorbefehlen.
 */
#pragma once

#include <Arduino.h>
#include "Config.h"
#include "hal/Actuator.h"
#include "hal/Motor.h"
#include "hal/Sensor.h"

namespace Experiment {

/// Bis zum erfolgreichen Start und nach jedem Fehler bleiben die Motoren aus.
inline bool locked = true;

/**
 * @brief Stoppt vor der Meldung und sperrt die folgenden Schleifendurchläufe.
 * @param reason Fehlerkennung und Ursache aus dem Flash-Speicher.
 * @return Immer false, damit der aufrufende Prüfschritt sofort abbrechen kann.
 */
inline bool lock(const __FlashStringHelper *reason) {
    HAL::Motor::stop();
    locked = true;
    Serial.print(reason);
    Serial.println(F(" -> Stopp bis Reset"));
    return false;
}

/**
 * @brief Initialisiert die Motoren im Stillstand und prüft die Startbedingungen.
 * @param samples Anzahl der vollständigen IMU-Pakete im Stillstand.
 * @pre Genau einmal in setup() aufrufen.
 * @return true nach erfolgreicher Kalibrierung, sonst gesperrter Stopp.
 */
[[nodiscard]] inline bool begin(uint16_t samples) {
    HAL::Motor::init();
    if (!HAL::Motor::is_ready())
        return lock(F("F4 Motor"));
    if (!HAL::Sensor::init())
        return lock(F("F1 IMU-Start"));
    HAL::Actuator::init();
    if (!HAL::Actuator::is_ready())
        return lock(F("F4 Servo"));
    Serial.println(F("IMU kalibrieren, Rover stillhalten."));
    if (!HAL::Sensor::imu_calibrate(samples))
        return lock(F("F1 Kalibrierung"));
    locked = false;
    return true;
}

/**
 * @brief Prüft die IMU vor jeder Nutzung gespeicherter Werte.
 * @return false bei bestehender Sperre oder neuem IMU-Fehler.
 */
[[nodiscard]] inline bool check_imu() {
    if (locked)
        return false;
    return HAL::Sensor::imu_update() || lock(F("F1 IMU-Messung"));
}

/**
 * @brief Prüft IMU und Frontabstand für die drei Ausweichversuche.
 * @return true bei gültigen Werten. Kein Echo und ungültige Echos sperren die Fahrt.
 */
[[nodiscard]] inline bool check_path() {
    if (!check_imu())
        return false;
    const auto status = HAL::Sensor::ultrasonic_update();
    if (status == HAL::Sensor::EchoStatus::Valid)
        return true;
    if (status == HAL::Sensor::EchoStatus::NoEcho)
        return lock(F("F2 Kein Echo"));
    return lock(F("F3 Abstand ungueltig"));
}

/**
 * @brief Begrenzt die blockierende Drehung bei fehlendem Fortschritt oder Kippen.
 * @param start_ms Beginn der Drehphase laut millis() in ms.
 * @pre Die IMU wurde in diesem Zyklus erfolgreich abgefragt.
 * @return true innerhalb der Zeit- und Neigungsgrenzen, sonst gesperrter Stopp.
 */
[[nodiscard]] inline bool check_turn(uint32_t start_ms) {
    if (millis() - start_ms > Config::TurnTimeoutMs)
        return lock(F("Wende Zeitgrenze"));
    if (abs(HAL::Sensor::get_pitch_deg()) > Config::TurnMaxPitchDeg)
        return lock(F("Wende Kippgrenze"));
    return true;
}

} // namespace Experiment
