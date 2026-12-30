/** @file rover_test.cpp
 * @brief Prüft das Fahrprogramm mit simulierten Eingängen und protokolliert Motorbefehle.
 */
#include "Arduino.h"
#include "SoftPWM.h"
#include "hal/Actuator.h"
#include "hal/Motor.h"
#include "hal/Sensor.h"
#include "logic/Motion.h"
#include "logic/Odometry.h"
#include "logic/PidController.h"
#include <iostream>
#include <string_view>

void setup();
void loop();

namespace {
// Unabhängige Sollbelegung der Uno-Firmware. Der Drehsinn am Aufbau bleibt offen.
uint8_t channel_pwm[6] = {};
int left_pwm = 0;
int right_pwm = 0;
bool has_moved = false;
bool has_turned = false;
unsigned long turn_started_ms = 0;
unsigned long turn_duration_ms = 0;
}

namespace {
// Beide Simulatoren ordnen die vier Richtungsbefehle denselben Messkanälen zu.
void record_pwm(int pin, uint8_t value) {
    if (pin < 2 || pin > 5)
        throw std::runtime_error("Unerwarteter Motorpin");
    channel_pwm[pin] = value;
    if ((channel_pwm[2] && channel_pwm[3]) || (channel_pwm[5] && channel_pwm[4]))
        throw std::runtime_error("Beide Richtungen gleichzeitig aktiv");
    left_pwm = channel_pwm[2] - channel_pwm[3];
    right_pwm = channel_pwm[5] - channel_pwm[4];
    if (left_pwm < 0 && right_pwm > 0 && !has_turned) {
        has_turned = true;
        turn_started_ms = sim::time_ms;
    }
    if (left_pwm == 0 && right_pwm == 0 && has_turned && turn_duration_ms == 0)
        turn_duration_ms = sim::time_ms - turn_started_ms;
    has_moved |= value != 0;
}

}

#if defined(ARDUINO_XIAO_ESP32S3)
namespace {
int motor_channel(int pin) {
    switch (pin) {
    case 2: return 2;
    case 4: return 3;
    case 7: return 5;
    case 8: return 4;
    default: throw std::runtime_error("Unerwarteter XIAO-Motorpin");
    }
}
}

/**
 * @brief Prüft die PWM-Konfiguration im XIAO-Modell und belegt einen Kanal.
 * @param pin ESP32-GPIO für Motor oder Servo.
 * @param frequency_hz Sollfrequenz in Hz.
 * @param bits Auflösung des Tastverhältnisses in Bit.
 * @return false beim simulierten Fehler der Kanalzuordnung.
 */
bool ledcAttach(uint8_t pin, uint32_t frequency_hz, uint8_t bits) {
    if (pin >= 45 || sim::attached[pin])
        throw std::runtime_error("Pinbelegung der PWM");
    const bool servo = pin == 44;
    if (servo ? (frequency_hz != 50 || bits != 14) : (frequency_hz != 1000 || bits != 8))
        throw std::runtime_error("PWM-Frequenz oder Auflösung");
    if (pin == sim::attach_fault_pin || (servo && sim::servo_fault))
        return false;
    sim::attached[pin] = true;
    return true;
}

/**
 * @brief Erfasst Motor- und Servoausgaben des XIAO-Treibers.
 * @param pin GPIO mit zuvor zugeordnetem LEDC-Kanal.
 * @param duty PWM-Stufen bei der jeweiligen Kanalauflösung.
 * @return false beim simulierten Schreibfehler.
 */
bool ledcWrite(uint8_t pin, uint32_t duty) {
    if (pin >= 45 || !sim::attached[pin])
        throw std::runtime_error("Schreiben ohne LEDC-Kanal");
    if (pin == sim::write_fault_pin)
        return false;
    if (pin == 44)
        sim::servo_duty = duty;
    else if (duty <= 255)
        record_pwm(motor_channel(pin), duty);
    else
        throw std::runtime_error("PWM außerhalb des Motorbereichs");
    return true;
}

/**
 * @brief Gibt einen simulierten PWM-Kanal frei.
 * @param pin Zuvor belegter GPIO.
 * @return true bei Freigabe. Ein unbelegter Kanal löst einen Testfehler aus.
 */
bool ledcDetach(uint8_t pin) {
    if (pin >= 45 || !sim::attached[pin])
        throw std::runtime_error("Freigabe ohne LEDC-Kanal");
    sim::attached[pin] = false;
    return true;
}

/**
 * @brief Prüft die Rücknahme einer Motorausgabe nach einem LEDC-Fehler.
 * @param pin ESP32-GPIO des jeweiligen Ausgangs.
 * @param value Erwarteter Pegel LOW am Motor nach dem Abkoppeln des PWM-Kanals.
 */
void digitalWrite(int pin, int value) {
    if (pin == 9 || pin == 44) return;
    if (value != LOW || sim::attached[pin])
        throw std::runtime_error("Ungültige Rücknahme der Motor-PWM");
    record_pwm(motor_channel(pin), 0);
}
#else
/**
 * @brief Erfasst jeden Schreibvorgang vor der Timer-Ausgabe am Uno.
 * @param pin Motorleitung D2 bis D5 oder RGB-Ausgang D11 bis D13.
 * @param value PWM-Sollwert des einzelnen Kanals von 0 bis 255.
 * @param hardset Timer-Neustart der Bibliothek, im Test ohne Wirkung.
 */
void SoftPWMSet(int8_t pin, uint8_t value, uint8_t hardset) {
    (void)hardset;
    if (pin < 11 || pin > 13)
        record_pwm(pin, value);
}
#endif

namespace {
bool is_stopped() { return left_pwm == 0 && right_pwm == 0; }

// Eine wieder erreichbare IMU und ein freies Echo dürfen die Sperre nicht lösen.
// Auch ein Anfahrimpuls mit anschließendem Stopp wäre ein Fehler.
bool stays_stopped(std::string_view expected_code) {
    std::cout << "Meldung " << sim::fault_code << ", PWM " << left_pwm << "/" << right_pwm;
    if (!is_stopped() || sim::fault_code != expected_code)
        return false;
    sim::imu_connected = true;
    sim::imu_id = 0x68;
    sim::wire_timeout = false;
    sim::short_packet_at = 0;
    sim::echo_us = 2000;
    sim::override_ping = 0;
    sim::sensor_z_raw = 0;
    has_moved = false;
    for (const auto wait_ms : {110, 1100}) {
        delay(wait_ms);
        loop();
        if (has_moved || !is_stopped())
            return false;
    }
    std::cout << ", nach Rückkehr 0/0";
    return true;
}

/**
 * @brief Prüft die Sensorausfälle mit simulierten Eingängen und echten Motorbefehlen.
 * @param id Fallkennung aus dem Makefile.
 * @return true bei erwarteter Fehlermeldung und gesperrtem Antrieb.
 */
bool check_fault(std::string_view id) {
    sim::imu_connected = id != "F1";
    if (id == "F1_ID") sim::imu_id = 0x69;
    if (id == "F1_KAL") sim::short_packet_at = 50;
    setup();

    if (id == "F1" || id == "F1_ID" || id == "F1_KAL") {
        const unsigned int expected_packets = id == "F1_KAL" ? 50 : 0;
        if (sim::packet_count != expected_packets || !is_stopped() ||
            sim::fault_code != "F1")
            return false;
    } else if (id == "F3" || id == "F2_FAHRT" || id == "F1_BUS" ||
               id == "F1_KURZ" || id == "F1_TIMEOUT") {
        loop();
        if (left_pwm != 95 || right_pwm != 105 || sim::ping_count != 1)
            return false;
        delay(110);
        has_moved = false;
        if (id == "F3") sim::echo_us = 100;
        if (id == "F2_FAHRT") sim::echo_us = 0;
        if (id == "F1_BUS") sim::imu_connected = false;
        if (id == "F1_KURZ") sim::short_packet_at = sim::packet_count + 1;
        if (id == "F1_TIMEOUT") sim::wire_timeout = true;
    } else if (id == "F2") {
        sim::echo_us = 0;
    } else if (id == "F3_START") {
        sim::echo_us = 116; // 1,9894 cm
    } else if (id == "F3_ZEIT") {
        sim::echo_us = 18001;
    } else {
        return false;
    }

    loop();
    const auto code = id.substr(0, 2);
    if (code != "F1" && !isnan(HAL::Sensor::get_ultrasonic_distance_cm())) {
        std::cout << "Trotz Fehlversuch noch Abstand in cm "
                  << HAL::Sensor::get_ultrasonic_distance_cm();
        return false;
    }
    return !has_moved && stays_stopped(code);
}

bool check_turn(std::string_view id) {
    setup();
    sim::echo_us = 874;
    sim::sensor_z_raw = -131 * 90;
    if (id == "F1_WENDE") {
        // Erste Abfrage während der Drehung, nach Hauptschleife und Standpause.
        sim::short_packet_at = sim::packet_count + 3;
    } else {
        sim::override_ping = id == "F2_WENDE" ? 3 : 2;
        if (id == "FREI_PAUSE") sim::override_echo_us = 2000;
    }
    loop();
    if (!is_stopped())
        return false;
    if (id == "FREI_PAUSE") {
        if (has_moved || sim::ping_count != 2) return false;
        sim::echo_us = 2000;
        sim::sensor_z_raw = 0;
        loop();
        std::cout << "Keine Wende, danach PWM " << left_pwm << "/" << right_pwm;
        return !has_turned && left_pwm == 95 && right_pwm == 105;
    }
    if (id == "F2_PAUSE")
        return !has_moved && sim::ping_count == 2 && stays_stopped("F2");
    std::cout << "Drehphase " << turn_duration_ms << " ms, ";
    if (!has_turned || turn_duration_ms == 0) return false;
    if (id == "F1_WENDE")
        return turn_duration_ms == 10 && stays_stopped("F1");
    return sim::ping_count == 3 && turn_duration_ms <= 100 && stays_stopped("F2");
}

// HAL separat prüfen. Hier wird keine Fahrfreigabe erteilt.
bool check_ping(uint32_t start_ms) {
    using namespace HAL::Sensor;
    if (!init() || !isnan(get_ultrasonic_distance_cm())) return false;
    sim::echo_us = 117; // 2,00655 cm
    if (ultrasonic_update(start_ms) != EchoStatus::Valid ||
        abs(get_ultrasonic_distance_cm() - 2.00655f) > 0.0001f) return false;
    sim::echo_us = 0;
    if (ultrasonic_update(start_ms + 99) != EchoStatus::Valid ||
        sim::ping_count != 1) return false;
    if (ultrasonic_update(start_ms + 100) != EchoStatus::NoEcho ||
        !isnan(get_ultrasonic_distance_cm())) return false;
    sim::echo_us = 18000;
    if (ultrasonic_update(start_ms + 199) != EchoStatus::NoEcho ||
        sim::ping_count != 2) return false;
    const auto status = ultrasonic_update(start_ms + 200);
    std::cout << "Start " << start_ms << " ms, " << sim::ping_count << " Pings";
    return status == EchoStatus::Valid && sim::ping_count == 3 &&
           abs(get_ultrasonic_distance_cm() - 308.7f) < 0.001f;
}

// Ein Wechsel der Verstärkungen muss den Speicher erhalten, reset() muss ihn löschen.
bool check_pid_memory() {
    Logic::PidController pid(0.0f, 1.0f, 0.0f);
    const float limited = pid.compute(200.0f, 0.0f, 1.0f);
    pid.set_tunings(1.0f, 0.5f, 1.0f);
    const float retained = pid.compute(0.0f, 10.0f, 1.0f);
    pid.reset();
    const float cleared = pid.compute(2.0f, 0.0f, 1.0f);
    std::cout << "Begrenzung, neue Faktoren, Reset " << limited << "/" << retained
              << "/" << cleared << " (Soll 100/-175/5)";
    return limited == 100.0f && retained == -175.0f && cleared == 5.0f;
}

bool check_position_reset() {
    Logic::Odometry odometry;
    if (odometry.get_x_cm() != 0.0f || odometry.get_y_cm() != 0.0f)
        return false;
    odometry.update(0, 1, 8.08f, true);
    odometry.update(-90, 1, 8.08f, true);
    const float x_cm = odometry.get_x_cm();
    const float y_cm = odometry.get_y_cm();
    odometry.reset();
    std::cout << "x/y in cm " << x_cm << "/" << y_cm << ", nach Reset "
              << odometry.get_x_cm() << "/" << odometry.get_y_cm();
    return abs(x_cm - 30.4f) < 0.001f && abs(y_cm + 30.4f) < 0.001f &&
           odometry.get_x_cm() == 0.0f && odometry.get_y_cm() == 0.0f;
}

bool check_motor_limits() {
    HAL::Motor::init();
    HAL::Motor::set_pwm(300, -301);
    const bool limited = left_pwm == 255 && right_pwm == -255;
    std::cout << "PWM " << left_pwm << "/" << right_pwm << " (Soll 255/-255)";
    HAL::Motor::set_pwm(-50, 50);
    const bool reversed = left_pwm == -50 && right_pwm == 50;
    HAL::Motor::stop();
    return limited && reversed && is_stopped();
}

bool check_directions() {
    Logic::Motion::init();
    const auto check_step = [](void (*command)(uint8_t), int left, int right) {
        command(73);
        std::cout << left_pwm << "/" << right_pwm << " ";
        const bool matches = left_pwm == left && right_pwm == right;
        Logic::Motion::stop_move();
        return matches && is_stopped();
    };
    return check_step(Logic::Motion::move_forward, 73, 73) &&
           check_step(Logic::Motion::move_backward, -73, -73) &&
           check_step(Logic::Motion::turn_left, -73, 73) &&
           check_step(Logic::Motion::turn_right, 73, -73);
}

bool check_board() {
    setup();
    if (!is_stopped() || !HAL::Motor::is_ready() || !HAL::Actuator::is_ready())
        return false;
#if defined(ARDUINO_XIAO_ESP32S3)
    if (sim::wire_timeout_ms != 3 || sim::servo_duty != 1229 ||
        abs(HAL::Sensor::get_battery_voltage_v() - 8.1f) > 0.001f)
        return false;
    HAL::Actuator::set_camera_angle_deg(0);
    const auto minimum = sim::servo_duty;
    HAL::Actuator::set_camera_angle_deg(180);
    std::cout << "XIAO, Servo an GPIO 44, ADC 2,7 V, I2C 3 ms";
    return minimum == 910 && sim::servo_duty == 1457;
#else
    if (sim::camera_angle_deg != 90) return false;
    HAL::Actuator::set_camera_angle_deg(0);
    if (sim::camera_angle_deg != 20) return false;
    HAL::Actuator::set_camera_angle_deg(180);
    sim::ir_left = LOW;
    if (!HAL::Sensor::is_left_ir_blocked() || HAL::Sensor::is_right_ir_blocked())
        return false;
    sim::ir_left = HIGH;
    sim::ir_right = LOW;
    std::cout << "Uno, Servo an D6, IR an D8/D7";
    return sim::camera_angle_deg == 140 && !HAL::Sensor::is_left_ir_blocked() &&
           HAL::Sensor::is_right_ir_blocked();
#endif
}

// Die historischen Programme starten einzeln mit ihrer eigenen setup/loop-Kombination.
bool check_experiment(std::string_view id) {
    setup();
    if (id == "ALT_BUS") {
        loop();
        loop(); // Die Gesamtdiagnose beginnt erst im zweiten Aufruf mit dem Motortest.
        if (is_stopped()) return false;
        sim::imu_connected = false;
        loop();
        return stays_stopped("F1");
    }
    sim::echo_us = 874;
    sim::sensor_z_raw = -131 * 90;
    if (id == "ALT_IMU_WENDE")
        sim::short_packet_at = sim::packet_count + 3;
    else
        sim::override_ping = id == "ALT_PAUSE" ? 2 : 3;
    loop();
    if (id == "ALT_PAUSE")
        return !has_moved && stays_stopped("F2");
    return has_turned && stays_stopped(id == "ALT_IMU_WENDE" ? "F1" : "F2");
}

/// Jeder Fall startet als eigener Prozess, damit auch lokale statische Variablen zurückgesetzt sind.
bool run_case(std::string_view id) {
    if (id == "BOARD") return check_board();
    if (id.substr(0, 4) == "ALT_") return check_experiment(id);
    if (id == "F4_SERVO") {
        sim::servo_fault = true;
        setup();
        sim::servo_fault = false;
        return !has_moved && stays_stopped("F4");
    }
#if defined(ARDUINO_XIAO_ESP32S3)
    if (id == "F4_START" || id == "F4_PWM") {
        if (id == "F4_START") sim::attach_fault_pin = 7;
        setup();
        if (id == "F4_PWM") {
            loop();
            if (left_pwm != 95 || right_pwm != 105) return false;
            sim::write_fault_pin = 7;
            loop();
            sim::write_fault_pin = -1;
        } else if (has_moved) return false;
        for (const int pin : {2, 4, 7, 8})
            if (sim::attached[pin]) return false;
        return !HAL::Motor::is_ready() && stays_stopped("F4");
    }
#endif
    if (id == "PID_SPEICHER") return check_pid_memory();
    if (id == "WEG_RESET") return check_position_reset();
    if (id == "PWM") return check_motor_limits();
    if (id == "RICHTUNG") return check_directions();
    if (id == "P") {
        Logic::PidController pid(0.6f, 0.0f, 0.0f);
        const float output = pid.compute(0, 10, 0.01f);
        std::cout << "Stellwert " << output << " (Soll -6)";
        return abs(output + 6.0f) < 0.001f;
    }
    if (id == "WEG") {
        Logic::Odometry odometry;
        odometry.update(0, 1, 8.08f, true);
        odometry.update(90, 1, 8.08f, true);
        odometry.update(90, 1, 8.08f, false);
        std::cout << "x/y in cm " << odometry.get_x_cm() << "/" << odometry.get_y_cm()
                  << " (Soll 30.4/30.4)";
        return abs(odometry.get_x_cm() - 30.4f) < 0.001f && abs(odometry.get_y_cm() - 30.4f) < 0.001f;
    }

    if (id == "PING") return check_ping(0);
    if (id == "UMLAUF") return check_ping(UINT32_MAX - 49);
    if (id == "F1_WENDE" || id == "F2_WENDE" || id == "F2_PAUSE" || id == "FREI_PAUSE")
        return check_turn(id);
    if (id.substr(0, 2) == "F1" || id.substr(0, 2) == "F2" || id.substr(0, 2) == "F3")
        return check_fault(id);

    setup();
    if (id == "FREI") {
        sim::echo_us = 875;  // 15,00625 cm
        loop();
        std::cout << "PWM " << left_pwm << "/" << right_pwm << " (Soll 95/105)";
        return left_pwm == 95 && right_pwm == 105 && !has_turned;
    }
    if (id != "WENDE" && id != "BLOCKADE" && id != "ZEIT") return false;

    sim::echo_us = 874;  // 14,9891 cm
    // Sensor Z zeigt nach unten. Sensor.cpp kehrt das Vorzeichen um.
    const int yaw_rate_dps = id == "WENDE" ? 90 : (id == "ZEIT" ? 20 : 0);
    sim::sensor_z_raw = static_cast<int16_t>(-131 * yaw_rate_dps);
    loop();
    const bool stopped = left_pwm == 0 && right_pwm == 0;
    sim::sensor_z_raw = 0;
    sim::echo_us = 2000;
    delay(110);
    has_moved = false;
    loop();
    std::cout << "Drehphase " << turn_duration_ms << " ms, danach PWM "
              << left_pwm << "/" << right_pwm;
    if (!has_turned || !stopped) return false;
    if (id == "WENDE")
        return turn_duration_ms == 1980 && left_pwm == 95 && right_pwm == 105;
    // Bei 10-ms-Schritten greift der strikte Vergleich > einen Schritt nach der Grenze.
    const unsigned long expected_ms = id == "ZEIT" ? 5010 : 810;
    return turn_duration_ms == expected_ms && !has_moved && left_pwm == 0 && right_pwm == 0;
}
}

/**
 * @brief Führt je Prozess einen Test mit festgelegten Sollwerten aus.
 * @param argc Anzahl der Argumente einschließlich Programmname, erwartet 2.
 * @param argv Programmname und Fallkennung aus dem Makefile.
 * @return 0 bei Erfolg, 1 bei Abweichung, 2 bei falscher Argumentanzahl.
 * @verifies F1 Start, Kalibrierung, IMU-Verbindung und Ausfall während der Wende.
 * @verifies F2 Ausbleibendes Echo beim Start, im Fahrbetrieb und beim Drehen.
 * @verifies F3 Nahwert nach Fernmessung und ungültige Pulsdauern.
 * @verifies F4 Servo-Initialisierung sowie LEDC-Zuordnung und Schreibfehler am XIAO.
 */
int main(int argc, char **argv) {
    if (argc != 2) return 2;
    std::cout << argv[1] << " | ";
    const bool passed = run_case(argv[1]);
    std::cout << (passed ? " | OK\n" : " | ABWEICHUNG\n");
    return passed ? 0 : 1;
}
