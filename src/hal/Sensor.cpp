/**
 * @file       Sensor.cpp
 * @brief      Implementierung der Sensor-HAL (IMU, Ultraschall, IR, Batterie).
 *
 * @details
 * Dieses Modul ist die "Wahrnehmung" des Rovers. Es abstrahiert die rohen
 * elektrischen Signale (Spannungspegel, I2C-Register, Pulsdauern) in
 * physikalische Größen (Zentimeter, Grad, Volt).
 *
 * Architektur-Einordnung & Didaktik:
 * - **Hardware-Abstraktion:** Versteckt Register-Magie (MPU6050) und
 * Timing-Tricks (Ultraschall) vor der Logik-Schicht.
 * - **Sensor-Fusion:** Implementiert einen Komplementärfilter, um die
 * Schwächen einzelner Sensoren (Gyro-Drift, Accel-Rauschen) auszugleichen.
 *
 * @dependency Wire (I2C)
 */

#include "hal/Sensor.h"
#include "Config.h"
#include "Pins.h"
#include <Arduino.h>
#include <Wire.h>

// ==========================================================================
// INTERNE KONSTANTEN & HELPER (Anonymes Namespace)
// ==========================================================================
namespace {

// --- Batterie-Einstellungen (2S Li-Ion) ---
constexpr float BATTERY_MIN_V = 6.6f; // 3.3V pro Zelle (Leer)
constexpr float BATTERY_MAX_V = 8.4f; // 4.2V pro Zelle (Voll)
#if defined(ARDUINO_XIAO_ESP32S3)
constexpr float battery_divider = 3.0f; // 8,4 V am Akku entsprechen 2,8 V an A0.
#else
constexpr float adc_reference_v = 5.0f;
constexpr float battery_divider = 2.0f; // Teiler des Uno-Shields
#endif

// --- IMU (MPU6050) Register & Adressen ---
constexpr uint8_t MPU_ADDR = 0x68;
constexpr uint8_t REG_PWR_MGMT1 = 0x6B;
constexpr uint8_t REG_ACCEL_XOUT = 0x3B;
constexpr uint8_t REG_WHO_AM_I = 0x75;

// --- Umrechnungsfaktoren (Sensitivity) ---
// Einstellung: Accel +/- 2g, Gyro +/- 250deg/s
constexpr float ACC_LSB_PER_G = 16384.0f;
constexpr float GYRO_LSB_PER_DPS = 131.0f;

// --- Komplementärfilter (Sensor Fusion) ---
// Alpha bestimmt das Vertrauen in das Gyroskop.
// 0.98 = 98% Gyro (kurzfristig präzise), 2% Accel (langfristig stabil,
// korrigiert Drift).
constexpr float FILTER_ALPHA = 0.98f;

// --- Interne Zustandsvariablen ---
bool is_imu_available = false;
bool is_imu_calibrated = false;

// Bisheriger 10-Hz-Takt und Messbereich des Rover-Treibers (F2/F3).
constexpr uint32_t ping_interval_ms = 100;
constexpr unsigned long echo_timeout_us = 18000;
constexpr float min_distance_cm = 2.0f;
constexpr float max_distance_cm = 400.0f;
constexpr float distance_cm_per_us = 0.01715f; // 343 m/s, Hin- und Rückweg
HAL::Sensor::EchoStatus echo_status = HAL::Sensor::EchoStatus::Unmeasured;
uint32_t last_ping_ms = 0;
float last_distance_cm = NAN;

// Hilfsstruktur für 3D-Vektoren
struct Vec3f {
    float x;
    float y;
    float z;
};

// Kalibrierungs-Offsets (Nullpunkt-Verschiebung)
Vec3f g_accOffsetLSB{0, 0, 0};
Vec3f g_gyroOffsetLSB{0, 0, 0};

// Gefilterte Orientierung (Output)
float g_pitch = 0.0f; // Nase hoch/runter
float g_roll = 0.0f;  // Seitliches Kippen
unsigned long g_lastFilterMicros = 0;

// Rohwerte im Rover-Koordinatensystem (für Getter)
Vec3f g_lastGyro_dps{0, 0, 0};

// ----------------------------------------------------------------------
// Low-Level I2C Helper
// ----------------------------------------------------------------------

// Der AVR meldet zusätzlich zum Rückgabewert ein gespeichertes Timeout-Flag.
bool end_transfer(bool send_stop) {
    if (Wire.endTransmission(send_stop) != 0)
        return false;
#if !defined(ARDUINO_XIAO_ESP32S3)
    if (Wire.getWireTimeoutFlag())
        return false;
#endif
    return true;
}

// F1: Auch ein abgebrochener Registerzugriff darf kein altes Paket freigeben.
bool read_registers(uint8_t start, uint8_t *bytes, uint8_t count) {
    Wire.beginTransmission(MPU_ADDR);
    if (Wire.write(start) != 1 || !end_transfer(false))
        return false;

    if (Wire.requestFrom(MPU_ADDR, count) != count || Wire.available() != count)
        return false;
#if !defined(ARDUINO_XIAO_ESP32S3)
    if (Wire.getWireTimeoutFlag())
        return false;
#endif

    for (uint8_t i = 0; i < count; ++i) {
        const int value = Wire.read();
        if (value < 0)
            return false;
        bytes[i] = static_cast<uint8_t>(value);
    }
    return true;
}

// Oberes Byte zuerst. Auf dem Uno ist int nur 16 Bit breit.
int16_t signed_word(const uint8_t *bytes) {
    const uint16_t bits = (static_cast<uint16_t>(bytes[0]) << 8) | bytes[1];
    return static_cast<int16_t>(bits);
}

bool read_imu_raw(int16_t &ax, int16_t &ay, int16_t &az,
                  int16_t &gx, int16_t &gy, int16_t &gz) {
    uint8_t packet[14];
    if (!read_registers(REG_ACCEL_XOUT, packet, sizeof(packet)))
        return false;

    ax = signed_word(packet);
    ay = signed_word(packet + 2);
    az = signed_word(packet + 4);
    // Bytes 6 und 7 enthalten die Temperatur.
    gx = signed_word(packet + 8);
    gy = signed_word(packet + 10);
    gz = signed_word(packet + 12);
    return true;
}

bool init_imu() {
#if defined(ARDUINO_XIAO_ESP32S3)
    if (!Wire.begin(Pin::I2C_SDA, Pin::I2C_SCL, 400000))
        return false;
    Wire.setTimeOut(3); // Millisekunden im ESP32-Core
#else
    Wire.begin();
    Wire.setClock(400000);
    Wire.setWireTimeout(3000 /* µs */, true /* Bus bei Timeout zurücksetzen */);
#endif

    Wire.beginTransmission(MPU_ADDR);
    if (Wire.write(REG_PWR_MGMT1) != 1 || Wire.write(0x00) != 1 ||
        !end_transfer(true))
        return false;
    delay(10);

    uint8_t device_id;
    return read_registers(REG_WHO_AM_I, &device_id, 1) && device_id == 0x68;
}

} // namespace

// ==========================================================================
// PUBLIC API IMPLEMENTIERUNG
// ==========================================================================
namespace HAL::Sensor {

bool init() {
#if !defined(ARDUINO_XIAO_ESP32S3)
    pinMode(Pin::IR_Left, INPUT);
    pinMode(Pin::IR_Right, INPUT);
#endif
    echo_status = EchoStatus::Unmeasured;
    last_distance_cm = NAN;
    is_imu_calibrated = false;
    is_imu_available = init_imu();
    return is_imu_available;
}

// ----------------------------------------------------------------------
// ULTRASCHALL (Single Pin Trig/Echo Logic)
// ----------------------------------------------------------------------

EchoStatus ultrasonic_update(uint32_t now_ms) {
    // Die Differenz bleibt beim Überlauf des 32-Bit-Zählers korrekt.
    if (echo_status != EchoStatus::Unmeasured &&
        now_ms - last_ping_ms < ping_interval_ms)
        return echo_status;
    last_ping_ms = now_ms;

    // 1. Trigger Senden (10us High-Puls)
    pinMode(Pin::Ultrasonic_Trig, OUTPUT);
    digitalWrite(Pin::Ultrasonic_Trig, LOW);
    delayMicroseconds(2);
    digitalWrite(Pin::Ultrasonic_Trig, HIGH);
    delayMicroseconds(10);
    digitalWrite(Pin::Ultrasonic_Trig, LOW);

    // 2. Echo Empfangen (Pin auf Input schalten)
    pinMode(Pin::Ultrasonic_Echo, INPUT);

    const unsigned long duration_us = pulseIn(Pin::Ultrasonic_Echo, HIGH, echo_timeout_us);
    const float distance_cm = duration_us * distance_cm_per_us;
    if (duration_us == 0) {
        echo_status = EchoStatus::NoEcho;
    } else if (duration_us > echo_timeout_us || distance_cm <= min_distance_cm ||
               distance_cm >= max_distance_cm) {
        echo_status = EchoStatus::OutOfRange;
    } else {
        echo_status = EchoStatus::Valid;
    }

    // Ein verworfener Nahwert muss auch eine vorherige Fernmessung löschen.
    last_distance_cm = echo_status == EchoStatus::Valid ? distance_cm : NAN;
    return echo_status;
}

float get_ultrasonic_distance_cm() { return last_distance_cm; }

void ultrasonic_test() {
    static float last_log_cm = NAN;
    static EchoStatus previous = EchoStatus::Unmeasured;
    const auto status = ultrasonic_update();
    if (status != EchoStatus::Valid) {
        if (status != previous)
            Serial.println(status == EchoStatus::NoEcho ? F("US: kein Echo")
                                                        : F("US: ungueltiges Echo"));
    } else if (status != previous || abs(last_distance_cm - last_log_cm) > 2.0f) {
        Serial.print(F("[Test] US Distanz: "));
        Serial.print(last_distance_cm);
        Serial.println(F(" cm"));
        last_log_cm = last_distance_cm;
    }
    previous = status;
}

#if !defined(ARDUINO_XIAO_ESP32S3)
bool is_left_ir_blocked() { return digitalRead(Pin::IR_Left) == LOW; }

bool is_right_ir_blocked() { return digitalRead(Pin::IR_Right) == LOW; }

void ir_test() {
    static uint32_t last_log_ms = 0;
    const uint32_t now_ms = millis();
    if (now_ms - last_log_ms < 200)
        return;
    last_log_ms = now_ms;
    Serial.print(F("IR links/rechts (1 = LOW): "));
    Serial.print(is_left_ir_blocked());
    Serial.print('/');
    Serial.println(is_right_ir_blocked());
}
#endif

float get_battery_voltage_v() {
#if defined(ARDUINO_XIAO_ESP32S3)
    const float pin_v = analogReadMilliVolts(Pin::Battery) / 1000.0f;
#else
    const float pin_v = (analogRead(Pin::Battery) / 1023.0f) * adc_reference_v;
#endif
    return pin_v * battery_divider;
}

uint8_t get_battery_percent() {
    float v = get_battery_voltage_v();

    // Clamping 0..100%
    if (v <= BATTERY_MIN_V)
        return 0;
    if (v >= BATTERY_MAX_V)
        return 100;

    // Lineare Interpolation (für Li-Ion grob okay)
    return (uint8_t)((v - BATTERY_MIN_V) / (BATTERY_MAX_V - BATTERY_MIN_V) *
                     100);
}

// ----------------------------------------------------------------------
// IMU (Kalibrierung & Fusion)
// ----------------------------------------------------------------------

bool imu_calibrate(uint16_t samples) {
    is_imu_calibrated = false;
    if (!is_imu_available || samples == 0)
        return false;

    Serial.println(F("IMU: Kalibrierung... (Rover stillhalten!)"));

    long buffAx = 0, buffAy = 0, buffAz = 0;
    long buffGx = 0, buffGy = 0, buffGz = 0;

    for (uint16_t i = 0; i < samples; i++) {
        int16_t ax, ay, az, gx, gy, gz;
        if (!read_imu_raw(ax, ay, az, gx, gy, gz))
            return false;
        buffAx += ax;
        buffAy += ay;
        buffAz += az;
        buffGx += gx;
        buffGy += gy;
        buffGz += gz;
        delay(3); // Kleine Pause zwischen Samples
    }

    // Mittelwerte berechnen
    g_accOffsetLSB.x = buffAx / samples;
    g_accOffsetLSB.y = buffAy / samples;

    // WICHTIG: Z-Achse Kalibrierung ("Upside Down" Montage)
    // Wenn der Sensor kopfüber montiert ist, zeigt Z nach UNTEN.
    // Die Schwerkraft zieht aber auch nach UNTEN.
    // Der Sensor misst auf Z also ca. -1g (-16384 LSB).
    // Der Offset ist die Abweichung vom Erwartungswert.
    // Wir wollen, dass (Messung - Offset) = -1g ergibt.
    // Also: Offset = Messung - (-16384) = Messung + 16384.
    g_accOffsetLSB.z = (buffAz / samples) + ACC_LSB_PER_G;

    g_gyroOffsetLSB.x = buffGx / samples;
    g_gyroOffsetLSB.y = buffGy / samples;
    g_gyroOffsetLSB.z = buffGz / samples;

    is_imu_calibrated = true;
    g_lastFilterMicros = micros();
    Serial.println(F("IMU: Kalibrierung abgeschlossen."));
    return true;
}

bool imu_update() {
    if (!is_imu_calibrated)
        return false;

    // 1. Zeitbasis (dt) für Integration berechnen
    unsigned long now = micros();
    float dt = (now - g_lastFilterMicros) / 1000000.0f;
    g_lastFilterMicros = now;

    // 2. Rohdaten lesen
    int16_t axr, ayr, azr, gxr, gyr, gzr;
    if (!read_imu_raw(axr, ayr, azr, gxr, gyr, gzr))
        return false;

    // 3. Physikalische Einheiten & Offsets anwenden
    // Beschleunigung in g
    float ax = (axr - g_accOffsetLSB.x) / ACC_LSB_PER_G;
    float ay = (ayr - g_accOffsetLSB.y) / ACC_LSB_PER_G;
    float az = (azr - g_accOffsetLSB.z) / ACC_LSB_PER_G;

    // Gierraten in °/s (deg per sec)
    float gx = (gxr - g_gyroOffsetLSB.x) / GYRO_LSB_PER_DPS;
    float gy = (gyr - g_gyroOffsetLSB.y) / GYRO_LSB_PER_DPS;
    float gz = (gzr - g_gyroOffsetLSB.z) / GYRO_LSB_PER_DPS;

    // 4. Koordinaten-Transformation (Rover Frame)
    // MPU6050 ist "Kopfüber" montiert.
    // Sensor X = Rover X (Vorne)
    // Sensor Y = Rover Y (Rechts, wenn von oben gesehen? Nein, Y ist Links bei
    // MPU Standard) Sensor Z = Zeigt in den Boden. Wir mappen alles auf ein
    // Standard "Rechte-Hand-System" (X=Vorne, Y=Links, Z=Oben).

    float roverAx = ax;
    float roverAy = ay;
    float roverAz = -az; // Invertieren, damit +Z nach oben zeigt

    // Gyro Raten müssen passend rotiert werden
    float roverGx = gx;
    float roverGy = gy;
    float roverGz = -gz;

    // Speichern für Yaw-Regelung (DriveAssistant braucht das)
    g_lastGyro_dps.z = roverGz;

    // 5. Winkel aus Beschleunigung berechnen (Trigonometrie)
    // Nur gültig, wenn der Rover steht oder gleichförmig fährt (keine
    // Fliehkräfte).
    float accPitch =
        -(atan2(-roverAx, sqrt(roverAy * roverAy + roverAz * roverAz)) * 180.0 /
          PI);
    float accRoll = (atan2(roverAy, roverAz) * 180.0 / PI);

    // 6. SENSOR FUSION (Komplementärfilter)
    // Idee: Wir integrieren das Gyro (Winkel = Winkel_alt + Rate * Zeit).
    // Aber das driftet weg. Deshalb ziehen wir den Winkel langsam (zu 2%)
    // in Richtung des Accelerometer-Winkels (Schwerkraft-Vektor).

    g_pitch = FILTER_ALPHA * (g_pitch + roverGy * dt) +
              (1.0f - FILTER_ALPHA) * accPitch;
    g_roll = FILTER_ALPHA * (g_roll + roverGx * dt) +
             (1.0f - FILTER_ALPHA) * accRoll;
    return isfinite(g_pitch) && isfinite(g_roll) && isfinite(roverGz);
}

float get_pitch_deg() { return g_pitch; }
float get_roll_deg() { return g_roll; }
float get_yaw_rate_dps() { return g_lastGyro_dps.z; }

void imu_test() {
    if (!imu_update())
        return;
    static unsigned long lastP = 0;
    if (millis() - lastP > 200) {
        lastP = millis();
        Serial.print(F("[IMU] P:"));
        Serial.print(g_pitch, 1);
        Serial.print(F(" R:"));
        Serial.print(g_roll, 1);
        Serial.print(F(" YawRate:"));
        Serial.println(get_yaw_rate_dps(), 1);
    }
}

} // namespace HAL::Sensor
