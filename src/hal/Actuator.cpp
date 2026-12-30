/**
 * @file       Actuator.cpp
 * @brief      Implementierung der Aktorik-HAL (Licht & Zusatz-Bewegung).
 *
 * @details
 * Dieses Modul kümmert sich um alles, was sich bewegt oder leuchtet,
 * aber NICHT zum Antriebsstrang gehört.
 *
 * Architektur-Einordnung & Didaktik:
 * - **Abstraktion:** Die App-Ebene ruft `set_camera_angle_deg(90)` auf, ohne zu
 * wissen, dass dahinter eine PWM-Generierung via `Servo.h` an Pin 6 steckt.
 * - Die zulässigen Winkel für die Mechanik sind am Aufbau zu prüfen.
 * - **Concurrency:** Test-Funktionen sind "nicht-blockierend" implementiert,
 * damit der Hauptprozessor nicht in einem `delay()` gefangen ist.
 *
 * @dependency Uno mit Servo und SoftPWM, XIAO mit LEDC für den Kameraservo.
 */

#include "hal/Actuator.h"
#include "Pins.h"
#include <Arduino.h>
#if !defined(ARDUINO_XIAO_ESP32S3)
#include <Servo.h>
#include <SoftPWM.h>
#endif

// ==========================================================================
// INTERNE HELPER (Anonyme Namespace -> "Private" im File-Scope)
// ==========================================================================
namespace {

bool servo_ready = false;
constexpr int min_angle_deg = 20;
constexpr int max_angle_deg = 140;

#if defined(ARDUINO_XIAO_ESP32S3)
constexpr uint32_t servo_frequency_hz = 50;
constexpr uint8_t servo_resolution_bits = 14;
#else
Servo camera_servo;
constexpr uint8_t rgb_brightness = 77;
#endif

} // namespace

namespace HAL::Actuator {

void init() {
#if defined(ARDUINO_XIAO_ESP32S3)
    servo_ready = ledcAttach(Pin::Servo, servo_frequency_hz, servo_resolution_bits);
    set_camera_angle_deg(90);
#else
    // 1. SoftPWM starten (Timer-basiertes PWM auf beliebigen Pins)
    SoftPWMBegin();

    // 2. Servo verbinden und in sichere Startposition fahren
    camera_servo.attach(Pin::Servo);
    servo_ready = camera_servo.attached();
    set_camera_angle_deg(90);

    // 3. RGB-LEDs konfigurieren
    // FadeTime = 0 bedeutet sofortiges Umschalten (hartes Blinken)
    SoftPWMSetFadeTime(Pin::RGB_R, 0, 0);
    SoftPWMSetFadeTime(Pin::RGB_G, 0, 0);
    SoftPWMSetFadeTime(Pin::RGB_B, 0, 0);

    // Initial alles aus
    SoftPWMSet(Pin::RGB_R, 0);
    SoftPWMSet(Pin::RGB_G, 0);
    SoftPWMSet(Pin::RGB_B, 0);
#endif
}

bool is_ready() { return servo_ready; }

void set_camera_angle_deg(int angle_deg) {
    if (!servo_ready)
        return;
    angle_deg = constrain(angle_deg, min_angle_deg, max_angle_deg);
#if defined(ARDUINO_XIAO_ESP32S3)
    // 1 bis 2 ms im 20-ms-Rahmen. Mittelstellung bei 1,5 ms.
    const uint32_t pulse_us = 1000UL + (angle_deg * 1000UL + 90) / 180;
    constexpr uint32_t period_us = 1000000UL / servo_frequency_hz;
    const uint32_t duty = ((pulse_us << servo_resolution_bits) + period_us / 2) / period_us;
    if (!ledcWrite(Pin::Servo, duty)) {
        servo_ready = false;
        ledcDetach(Pin::Servo);
        pinMode(Pin::Servo, OUTPUT);
        digitalWrite(Pin::Servo, LOW);
    }
#else
    camera_servo.write(angle_deg);
#endif
}

#if !defined(ARDUINO_XIAO_ESP32S3)
void rgb_test() {
    static unsigned long last_change_ms = 0; // "Gedächtnis" für letzte Zeit
    static uint8_t state = 0;            // 0=Rot, 1=Grün, 2=Blau

    unsigned long now_ms = millis();

    // Ist 1 Sekunde vergangen? Wenn nein, sofort zurück (nicht blockieren!)
    if (now_ms - last_change_ms < 1000UL) {
        return;
    }
    last_change_ms = now_ms;

    // Zustandsautomat für die Farben
    switch (state) {
    case 0: // ROT
        Serial.println(F("[Test] RGB: Rot"));
        SoftPWMSet(Pin::RGB_R, rgb_brightness);
        SoftPWMSet(Pin::RGB_G, 0);
        SoftPWMSet(Pin::RGB_B, 0);
        break;
    case 1: // GRÜN
        Serial.println(F("[Test] RGB: Grün"));
        SoftPWMSet(Pin::RGB_R, 0);
        SoftPWMSet(Pin::RGB_G, rgb_brightness);
        SoftPWMSet(Pin::RGB_B, 0);
        break;
    case 2: // BLAU
        Serial.println(F("[Test] RGB: Blau"));
        SoftPWMSet(Pin::RGB_R, 0);
        SoftPWMSet(Pin::RGB_G, 0);
        SoftPWMSet(Pin::RGB_B, rgb_brightness);
        break;
    }

    // Nächster Zustand (Rotlieren 0 -> 1 -> 2 -> 0 ...)
    state = (state + 1) % 3;
}

#endif

void servo_test() {
    static unsigned long last_move_ms = 0;
    static int angle_deg = 90;
    static int direction = 1; // +1 = hoch, -1 = runter

    // Logging-Filter: Nur Änderungen ausgeben, um Serial nicht zu fluten
    static int last_logged_angle_deg = -1;

    unsigned long now_ms = millis();

    // Update-Rate: 40ms (~25 Hz) für flüssige Bewegung
    if (now_ms - last_move_ms < 40UL) {
        return;
    }
    last_move_ms = now_ms;

    // Neuen Winkel berechnen
    angle_deg += (direction * 2); // 2 Grad pro Schritt

    // Richtungsumkehr an den Grenzen (Ping-Pong)
    if (angle_deg >= max_angle_deg) {
        angle_deg = max_angle_deg;
        direction = -1; // Rückwärtsgang
    } else if (angle_deg <= min_angle_deg) {
        angle_deg = min_angle_deg;
        direction = 1; // Vorwärtsgang
    }

    // Hardware ansteuern
    set_camera_angle_deg(angle_deg);

    // Diagnose-Ausgabe (nur alle 10 Grad)
    if (abs(angle_deg - last_logged_angle_deg) >= 10) {
        Serial.print(F("[Test] Servo: "));
        Serial.print(angle_deg);
        Serial.println(F(" Grad"));
        last_logged_angle_deg = angle_deg;
    }
}

} // namespace HAL::Actuator
