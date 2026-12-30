/**
 * @file main.cpp
 * @brief Fahrfreigabe, geregelte Geradeausfahrt und überwachte 180°-Wende.
 *
 * F1 bis F3 gelten vor jedem Anfahren und auch während der Drehphase.
 * Nach einem Fehler bleibt die Motorausgabe bis zum Reset gesperrt.
 */

#include "Config.h"
#include "hal/Actuator.h"
#include "hal/Motor.h"
#include "hal/Sensor.h"
#include "logic/DriveAssistant.h"
#include "logic/Odometry.h"
#include <Arduino.h>

/** @requirement F1 IMU überwachen
 * Bei fehlender IMU, fehlerhafter Kalibrierung oder ungültigen Daten
 * beide Motorbefehle auf null setzen und bis zum Reset sperren.
 */
/** @requirement F2 Fehlendes Echo abfangen
 * Bei 0 µs Pulsdauer beide Motorbefehle auf null setzen und bis zum Reset sperren.
 */
/** @requirement F3 Unplausible Distanz verwerfen
 * Bei einem Puls außerhalb der Prüfgrenzen den alten Abstand verwerfen,
 * beide Motorbefehle auf null setzen und bis zum Reset sperren.
 */
/** @requirement F4 Fehler der PWM-Ausgabe
 * Bei gemeldetem Ausfall der Motor- oder Servoausgabe keine neuen
 * Fahrbefehle zulassen und beide Motorseiten abschalten.
 */

namespace {

/// Positionsschätzung im Startkoordinatensystem.
Logic::Odometry odometry;
/// Integrierter Gierwinkel seit dem Start in Grad.
float yaw_deg = 0.0f;

/// Ergebnis eines Fahrzyklus oder einer Wende.
enum class ManeuverResult : uint8_t {
    Ok,            ///< Sensorprüfung bestanden oder Manöver beendet.
    Tilt,          ///< Kippgrenze überschritten.
    Timeout,       ///< Höchstdauer der Wende überschritten.
    NoProgress,    ///< Drehfortschritt zu gering.
    ImuFault,      ///< F1, keine verwertbare IMU-Messung.
    NoEcho,        ///< F2, kein vollständiger Ultraschallpuls.
    InvalidEcho,   ///< F3, kein plausibler Frontabstand.
    OutputFault,   ///< Die Motor- oder Servoausgabe ist nicht betriebsbereit.
};

/// Der erste Fehler sperrt jede weitere Fahrt bis zum Reset.
ManeuverResult fault_reason = ManeuverResult::Ok;

const __FlashStringHelper *result_text(ManeuverResult result) {
    switch (result) {
    case ManeuverResult::Ok:
        return F("OK");
    case ManeuverResult::Tilt:
        return F("Kippgrenze");
    case ManeuverResult::Timeout:
        return F("Zeitgrenze");
    case ManeuverResult::NoProgress:
        return F("kein Drehfortschritt");
    case ManeuverResult::ImuFault:
        return F("F1 IMU fehlt oder Daten ungueltig");
    case ManeuverResult::NoEcho:
        return F("F2 kein Echo");
    case ManeuverResult::InvalidEcho:
        return F("F3 ungueltiger Frontabstand");
    case ManeuverResult::OutputFault:
        return F("F4 PWM-Ausgabe ausgefallen");
    }
    return F("unbekannt");
}

void latch_fault(ManeuverResult reason) {
    // Der Stopp darf nicht auf freie Kapazität im seriellen Puffer warten.
    HAL::Motor::stop();
    fault_reason = reason;
    Serial.print(F("!!! FEHLER: "));
    Serial.print(result_text(reason));
    Serial.println(F(" -> Motoren aus, Neustart nur per Reset"));
}

// Nur bei Ok dürfen Regler und Odometrie die zugehörigen Messwerte verwenden.
ManeuverResult check_sensors(uint32_t now_ms) {
    if (!HAL::Motor::is_ready() || !HAL::Actuator::is_ready())
        return ManeuverResult::OutputFault;
    if (!HAL::Sensor::imu_update())
        return ManeuverResult::ImuFault;
    if (abs(HAL::Sensor::get_pitch_deg()) > Config::TurnMaxPitchDeg)
        return ManeuverResult::Tilt;

    switch (HAL::Sensor::ultrasonic_update(now_ms)) {
    case HAL::Sensor::EchoStatus::Valid:
        return ManeuverResult::Ok;
    case HAL::Sensor::EchoStatus::NoEcho:
        return ManeuverResult::NoEcho;
    case HAL::Sensor::EchoStatus::Unmeasured:
    case HAL::Sensor::EchoStatus::OutOfRange:
        return ManeuverResult::InvalidEcho;
    }
    return ManeuverResult::InvalidEcho;
}

/**
 * @brief Stoppt vor dem Drehen und überwacht Messwerte, Zeit und Fortschritt.
 * @return Ok nach der Wende oder bei inzwischen freier Strecke. Bei einem
 * Fehler sind die Motorbefehle null und der Aufrufer muss die Fahrt sperren.
 */
ManeuverResult perform_turn_180() {
    HAL::Motor::stop();
    Serial.println(F(">>> MANOEVER: Wende (180 Grad) <<<"));
    delay(500);

    // Nach der Standpause ist die Messung der Hauptschleife überholt.
    auto result = check_sensors(millis());
    if (result != ManeuverResult::Ok ||
        HAL::Sensor::get_ultrasonic_distance_cm() >= Config::ObstacleStopDistCm)
        return result;

    constexpr float stop_angle_deg = 180.0f - 2.5f; // geschätzter Auslauf
    float turned_deg = 0.0f;
    float progress_deg = 0.0f;
    const uint32_t start_ms = millis();
    uint32_t last_ms = start_ms;
    uint32_t progress_ms = start_ms;
    HAL::Motor::set_pwm(-Config::SpeedTurn, Config::SpeedTurn);
    if (!HAL::Motor::is_ready())
        return ManeuverResult::OutputFault;

    while (abs(turned_deg) < stop_angle_deg) {
        const uint32_t now_ms = millis();
        result = check_sensors(now_ms);
        if (result != ManeuverResult::Ok)
            break;

        const float dt_s = (now_ms - last_ms) / 1000.0f;
        last_ms = now_ms;
        const float yaw_rate_dps = HAL::Sensor::get_yaw_rate_dps();
        turned_deg += yaw_rate_dps * dt_s;
        if (abs(yaw_rate_dps) > 0.3f)
            yaw_deg += yaw_rate_dps * dt_s;
        odometry.update(yaw_deg, dt_s, HAL::Sensor::get_battery_voltage_v(), false);

        if (abs(turned_deg) >= progress_deg + Config::TurnMinProgressDeg) {
            progress_deg = abs(turned_deg);
            progress_ms = now_ms;
        }
        if (now_ms - progress_ms > Config::TurnStallTimeoutMs) {
            result = ManeuverResult::NoProgress;
            break;
        }
        if (now_ms - start_ms > Config::TurnTimeoutMs) {
            result = ManeuverResult::Timeout;
            break;
        }
    }

    HAL::Motor::stop();
    if (!HAL::Motor::is_ready())
        return ManeuverResult::OutputFault;
    if (result == ManeuverResult::Ok) {
        delay(1000);
        Logic::DriveAssistant::init();
    }
    return result;
}

} // namespace

/**
 * @brief Initialisiert zuerst den Antrieb im Stillstand.
 * @satisfies F1 Sperrt den Start bei fehlender oder unkalibrierter IMU.
 * @satisfies F4 Prüft die Treiber vor der ersten Fahrentscheidung.
 */
void setup() {
    HAL::Motor::init();
    Serial.begin(115200);
    if (!HAL::Motor::is_ready()) {
        latch_fault(ManeuverResult::OutputFault);
        return;
    }
    delay(1000);
    if (!HAL::Sensor::init()) {
        latch_fault(ManeuverResult::ImuFault);
        return;
    }
    HAL::Actuator::init();
    if (!HAL::Actuator::is_ready()) {
        latch_fault(ManeuverResult::OutputFault);
        return;
    }
    Logic::DriveAssistant::init();
    odometry.reset();
    if (!HAL::Sensor::imu_calibrate(100)) {
        latch_fault(ManeuverResult::ImuFault);
        return;
    }

    Serial.println(F("IMU bereit. Erste Abstandsprüfung in 2 s."));
    delay(2000);
}

/**
 * @brief Prüft vor jeder Fahrentscheidung die Sperre und die Sensordaten.
 * @satisfies F1 Sperrt die Fahrt auch bei Ausfall während der Wende.
 * @satisfies F2 Verlangt ein vollständiges Echo vor der Fahrentscheidung.
 * @satisfies F3 Sperrt auch bei einem ungültigen Nahwert nach freier Strecke.
 * @satisfies F4 Bei einem PWM-Fehler bleibt der Fahrbetrieb gesperrt.
 */
void loop() {
    if (fault_reason != ManeuverResult::Ok) {
        HAL::Motor::stop();
        static uint32_t last_fault_ms = 0;
        const uint32_t now_ms = millis();
        if (now_ms - last_fault_ms > 1000) {
            last_fault_ms = now_ms;
            Serial.print(F("[FEHLER] "));
            Serial.print(result_text(fault_reason));
            Serial.println(F(" | Reset erforderlich"));
        }
        return;
    }

    static uint32_t last_loop_ms = 0;
    const uint32_t now_ms = millis();
    auto result = check_sensors(now_ms);
    if (result != ManeuverResult::Ok) {
        latch_fault(result);
        return;
    }

    float dt_s = (now_ms - last_loop_ms) / 1000.0f;
    last_loop_ms = now_ms;
    if (dt_s > 0.1f)
        dt_s = 0.0f;

    const float yaw_rate_dps = HAL::Sensor::get_yaw_rate_dps();
    if (abs(yaw_rate_dps) > 0.3f)
        yaw_deg += yaw_rate_dps * dt_s;

    if (HAL::Sensor::get_ultrasonic_distance_cm() < Config::ObstacleStopDistCm) {
        result = perform_turn_180();
        if (result != ManeuverResult::Ok) {
            latch_fault(result);
            return;
        }
        last_loop_ms = millis(); // Stillstandszeit nicht als Fahrweg integrieren.
    } else {
        if (!Logic::DriveAssistant::update(Config::SpeedCruise)) {
            latch_fault(ManeuverResult::Tilt);
            return;
        }
        if (!HAL::Motor::is_ready()) {
            latch_fault(ManeuverResult::OutputFault);
            return;
        }
        odometry.update(yaw_deg, dt_s, HAL::Sensor::get_battery_voltage_v(), true);
    }

    static uint32_t last_print_ms = 0;
    if (now_ms - last_print_ms > 1000) {
        last_print_ms = now_ms;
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
