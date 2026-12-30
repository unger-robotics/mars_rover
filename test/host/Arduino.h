#pragma once

// Nur im Rechnertest sichtbar. Die Uhr läuft in festen Schritten, ohne Echtzeitbezug.
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <string_view>

using std::abs;
using std::isfinite;
using std::isinf;
using std::isnan;
using __FlashStringHelper = char;
#define F(text) text

constexpr double PI = 3.141592653589793;
constexpr int LOW = 0, HIGH = 1, INPUT = 0, OUTPUT = 1;
constexpr int A3 = 17, A4 = 18, A5 = 19;
#if defined(ARDUINO_XIAO_ESP32S3)
constexpr uint8_t A0 = 1, D1 = 2, D3 = 4, SDA = 5, SCL = 6;
constexpr uint8_t D7 = 44, D8 = 7, D9 = 8, D10 = 9;
bool ledcAttach(uint8_t pin, uint32_t frequency_hz, uint8_t bits);
bool ledcWrite(uint8_t pin, uint32_t duty);
bool ledcDetach(uint8_t pin);
#endif

namespace sim {
inline unsigned long time_ms = 0;
inline unsigned long echo_us = 2000;  // 34,3 cm laut Sensor.cpp
inline unsigned int ping_count = 0;
inline unsigned int override_ping = 0; // 1-basiert, 0 deaktiviert die Änderung.
inline unsigned long override_echo_us = 0;
inline bool imu_connected = true;
inline bool wire_timeout = false;
inline uint8_t imu_id = 0x68;
inline unsigned int packet_count = 0;
inline unsigned int short_packet_at = 0; // 1-basiert, ohne WHO_AM_I.
inline std::string_view fault_code;
inline int16_t sensor_z_raw = 0;
inline bool servo_fault = false;
inline int camera_angle_deg = -1;
inline int ir_left = HIGH;
inline int ir_right = HIGH;
#if defined(ARDUINO_XIAO_ESP32S3)
inline bool attached[45] = {};
inline int attach_fault_pin = -1;
inline int write_fault_pin = -1;
inline uint32_t servo_duty = 0;
inline uint16_t wire_timeout_ms = 0;
#endif
}

inline void delay(unsigned long duration_ms) {
    sim::time_ms += duration_ms;
    if (sim::time_ms > 30000) throw std::runtime_error("Zeitlimit der Simulation");
}
inline unsigned long millis() { delay(10); return sim::time_ms; }
inline unsigned long micros() { return sim::time_ms * 1000; }
inline void delayMicroseconds(unsigned int) {}
inline void pinMode(int, int) {}
#if defined(ARDUINO_XIAO_ESP32S3)
void digitalWrite(int pin, int value);
inline uint32_t analogReadMilliVolts(int pin) {
    if (pin != 1) throw std::runtime_error("Unerwarteter Akkuanschluss");
    return 2700;
}
#else
inline void digitalWrite(int, int) {}
inline int digitalRead(int pin) {
    if (pin == 8) return sim::ir_left;
    if (pin == 7) return sim::ir_right;
    throw std::runtime_error("Unerwarteter IR-Eingang");
}
inline int analogRead(int) { return 827; }
#endif
inline unsigned long pulseIn(int pin, int, unsigned long) {
#if defined(ARDUINO_XIAO_ESP32S3)
    if (pin != 9) throw std::runtime_error("Unerwarteter XIAO-Echopin");
#else
    if (pin != 10) throw std::runtime_error("Unerwarteter Uno-Echopin");
#endif
    ++sim::ping_count;
    return sim::ping_count == sim::override_ping ? sim::override_echo_us : sim::echo_us;
}
inline int constrain(int value, int lower, int upper) {
    return value < lower ? lower : (value > upper ? upper : value);
}

struct SerialStub {
    void begin(unsigned long) {}
    void print(const char *text) {
        const std::string_view message{text};
        if (message.size() >= 3 && message[0] == 'F' && message[2] == ' ')
            sim::fault_code = message.substr(0, 2);
    }
    template <typename... Args> void print(Args...) {}
    template <typename... Args> void println(Args...) {}
};
inline SerialStub Serial;
