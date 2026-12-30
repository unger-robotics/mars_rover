/**
 * @file       Motor.cpp
 * @brief      Low-Level-Treiber für DC-Motoren (H-Brücke).
 *
 * @details
 * Dieses Modul übersetzt PWM-Sollwerte (-255 bis +255) in elektrische
 * Signale für die H-Brücke.
 *
 * Architektur-Einordnung & Didaktik:
 * - **Hardware-Abstraktion:** Der Code hier weiß, welche Pins HIGH/LOW
 * sein müssen, damit der Motor dreht. Die Schichten darüber (Logic) wissen
 * nur "Fahre Vorwärts".
 * - **Safety:** Hier findet das "Clamping" statt. Egal was die Logik fordert,
 * wir senden niemals mehr als `Config::SpeedMax` an die Hardware.
 *
 * @dependency SoftPWM am Uno, LEDC am XIAO ESP32S3
 */

#include "hal/Motor.h"
#include "Config.h"
#include "Pins.h"
#include <Arduino.h>
#if !defined(ARDUINO_XIAO_ESP32S3)
#include <SoftPWM.h>
#endif

// ==========================================================================
// INTERNE HELPER (Anonyme Namespace)
// ==========================================================================
namespace {

constexpr uint8_t motor_pins[] = {Pin::MotorL_Forward, Pin::MotorL_Reverse,
                                  Pin::MotorR_Forward, Pin::MotorR_Reverse};
bool outputs_ready = false;

#if defined(ARDUINO_XIAO_ESP32S3)
constexpr uint32_t motor_frequency_hz = 1000;
constexpr uint8_t motor_resolution_bits = 8;
uint8_t attached_count = 0;

// Bei Teilausfall auch die bis dahin funktionierenden Kanäle abschalten.
void disable_outputs() {
    outputs_ready = false;
    for (uint8_t i = 0; i < attached_count; ++i)
        ledcDetach(motor_pins[i]);
    attached_count = 0;
    for (const auto pin : motor_pins) {
        pinMode(pin, OUTPUT);
        digitalWrite(pin, LOW);
    }
}
#endif

void write_pwm(uint8_t pin, uint8_t duty) {
#if defined(ARDUINO_XIAO_ESP32S3)
    if (outputs_ready && !ledcWrite(pin, duty))
        disable_outputs();
#else
    SoftPWMSet(pin, duty);
#endif
}

// Vor dem Einschalten einer Richtung zuerst die Gegenrichtung zurücknehmen.
void drive_single_motor(uint8_t forward_pin, uint8_t reverse_pin, int pwm) {
    pwm = constrain(pwm, -Config::SpeedMax, Config::SpeedMax);
    if (pwm > 0) {
        write_pwm(reverse_pin, 0);
        write_pwm(forward_pin, pwm);
    } else {
        write_pwm(forward_pin, 0);
        write_pwm(reverse_pin, -pwm);
    }
}

} // namespace

namespace HAL::Motor {

void init() {
#if defined(ARDUINO_XIAO_ESP32S3)
    disable_outputs();
    for (const auto pin : motor_pins) {
        if (!ledcAttach(pin, motor_frequency_hz, motor_resolution_bits)) {
            disable_outputs();
            return;
        }
        ++attached_count;
    }
#else
    SoftPWMBegin();
    for (const auto pin : motor_pins)
        SoftPWMSetFadeTime(pin, 0, 0);
#endif
    outputs_ready = true;
    stop();
}

bool is_ready() { return outputs_ready; }

void set_pwm(int left_pwm, int right_pwm) {
    if (!outputs_ready)
        return;
    drive_single_motor(Pin::MotorL_Forward, Pin::MotorL_Reverse, left_pwm);
    drive_single_motor(Pin::MotorR_Forward, Pin::MotorR_Reverse, right_pwm);
}

void stop() { set_pwm(0, 0); }

void motor_test_logic() {
    static unsigned long last_change_ms = 0;
    static uint8_t step = 0; // 0..4

    unsigned long now_ms = millis();

    // Zustandswechsel alle `Config::TestPhaseDuration` ms
    if (now_ms - last_change_ms < Config::TestPhaseDuration) {
        return;
    }
    last_change_ms = now_ms;

    // Wir nutzen den definierten Test-Speed aus Config.h
    int test_pwm = Config::SpeedTest;

    switch (step) {
    case 0:
        Serial.println(F("[Test] Motor: Vorwärts"));
        set_pwm(test_pwm, test_pwm);
        break;
    case 1:
        Serial.println(F("[Test] Motor: Rückwärts"));
        set_pwm(-test_pwm, -test_pwm);
        break;
    case 2:
        Serial.println(F("[Test] Motor: Drehung Links"));
        set_pwm(-test_pwm, test_pwm);
        break;
    case 3:
        Serial.println(F("[Test] Motor: Drehung Rechts"));
        set_pwm(test_pwm, -test_pwm);
        break;
    default:
        Serial.println(F("[Test] Motor: Stopp"));
        stop();
        // Die Bedingung unten hält den Endzustand bis zum Neustart fest.
        step = 255;
        break;
    }

    if (step != 255) {
        step++;
    }
}

} // namespace HAL::Motor
