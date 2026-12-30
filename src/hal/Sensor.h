/**
 * @file       Sensor.h
 * @brief      Schnittstelle für die Wahrnehmung (Perzeption).
 *
 * @details
 * Dieses Modul bündelt alle Sensoren.
 *
 * Architektur-Einordnung & Didaktik:
 * - **Polling-Prinzip:** Funktionen wie `ultrasonic_update()` müssen zyklisch
 * gerufen werden. Sie "holen" die Daten und speichern sie zwischen.
 * - Für die Fahrt zuerst den Status der Aktualisierung prüfen. Bei einem
 * Fehler darf kein früherer Messwert die Fahrt freigeben (F1 bis F3).
 *
 * @author     Jan Unger
 */

#pragma once

#include <Arduino.h>

namespace HAL::Sensor {

// ==========================================================================
// 1. INITIALISIERUNG
// ==========================================================================

/**
 * @brief Initialisiert die Sensoren und verwirft Echostatus und IMU-Freigabe.
 *
 * @details
 * - IMU: Verbindungstest und Wake-Up.
 * - IR am Uno auf INPUT schalten.
 * - Ultraschall: Erst beim ersten Ping die Datenleitung umschalten.
 *
 * @pre Einmal im setup() bei gestoppten Motoren aufrufen.
 * @return true bei bestätigter MPU6050. Bei false Fahrt sperren (F1).
 */
[[nodiscard]] bool init();

// ==========================================================================
// 2. ULTRASCHALL (Distanz)
// ==========================================================================

/// Ergebnis des letzten Messversuchs am Frontsensor.
enum class EchoStatus : uint8_t {
    Unmeasured, ///< Noch kein Ping seit dem Start.
    Valid,      ///< Echo innerhalb der Prüfgrenzen.
    NoEcho,     ///< Keine vollständige Pulsdauer (F2).
    OutOfRange, ///< Pulsdauer außerhalb des gültigen Bereichs (F3).
};

/**
 * @brief Aktualisiert die Frontmessung beim ersten Aufruf und ab 100 ms Abstand.
 * @param now_ms Beginn des Abfragezyklus in ms laut millis().
 * @return Status des letzten Versuchs. Unter 100 ms bleibt er unverändert.
 * @details Ein Ping wartet mit einem Zeitlimit von 18 000 µs auf ein Echo.
 * Gültig sind positive Dauern bis einschließlich dieses Limits, die eine
 * Distanz größer als 2 cm und kleiner als 400 cm ergeben.
 * @safety Nur Valid erlaubt eine Fahrentscheidung. Jeder Fehlversuch
 * verwirft den vorherigen Abstand und verlangt einen gesperrten Stopp.
 */
[[nodiscard]] EchoStatus ultrasonic_update(uint32_t now_ms = millis());

/**
 * @brief Liest den Speicher des letzten Ultraschallversuchs ohne neue Messung.
 * @return Abstand von der Sensorfront in cm oder NaN bei fehlendem oder
 * ungültigem Echo. Für die Fahrt vorher im selben Zyklus ultrasonic_update prüfen.
 */
float get_ultrasonic_distance_cm();

/**
 * @brief Fragt den Frontsensor ab und meldet Statuswechsel oder Änderungen über 2 cm.
 */
void ultrasonic_test();

// ==========================================================================
// 3. INFRAROT (Hindernis/Abgrund)
// ==========================================================================

#if !defined(ARDUINO_XIAO_ESP32S3)
/**
 * @brief Fragt den linken IR-Eingang am Uno ab.
 * @return true bei LOW, abhängig von Reflexion und Schaltschwelle.
 */
bool is_left_ir_blocked();

/**
 * @brief Fragt den rechten IR-Eingang am Uno ab.
 * @return true bei LOW, abhängig von Reflexion und Schaltschwelle.
 */
bool is_right_ir_blocked();

/**
 * @brief Gibt am Uno höchstens alle 200 ms beide IR-Zustände seriell aus.
 */
void ir_test();
#endif

// ==========================================================================
// 4. BATTERIE (Energie)
// ==========================================================================

/**
 * @brief Liest die geteilte Akkuspannung am ADC.
 * @return Akkuspannung in Volt. Uno mit 5 V Referenz und halber Spannung an A3,
 * XIAO mit einem Drittel der Spannung an A0 und Messwert in Millivolt.
 * @pre Den Spannungsteiler und den ADC-Bereich am jeweiligen Aufbau prüfen.
 */
float get_battery_voltage_v();

/**
 * @brief Schätzt den Ladezustand aus einer neuen Spannungsmessung.
 * @return 0 bis 100 Prozent, linear zwischen 6,6 V und 8,4 V, außen begrenzt.
 */
uint8_t get_battery_percent();

// ==========================================================================
// 5. IMU (Lage & Bewegung)
// ==========================================================================

/**
 * @brief Kalibriert die Nullpunkte (Offsets).
 *
 * @pre Der Rover steht während der gesamten Kalibrierung still.
 * @param samples Anzahl vollständiger IMU-Pakete, mindestens 1.
 * @return true nach vollständiger Kalibrierung. Fehlende IMU, null
 * Messungen oder ein I²C-Fehler sperren die Verwendung der IMU (F1).
 */
[[nodiscard]] bool imu_calibrate(uint16_t samples = 500);

/**
 * @brief Liest Sensoren, filtert Rauschen und berechnet Winkel.
 *
 * @return true bei kalibrierter IMU, vollständigem 14-Byte-Paket und
 * endlichen Winkeln in Grad sowie endlicher Gierrate in Grad pro Sekunde.
 * @safety Bei false keine gespeicherten Werte weiterverwenden. Auch
 * während einer Wende sofort stoppen und die Fahrt sperren.
 */
[[nodiscard]] bool imu_update();

/**
 * @brief Liest die gespeicherte Längsneigung.
 * @pre imu_update() war im aktuellen Zyklus erfolgreich.
 * @return Winkel in Grad, positiv bei angehobener Front.
 */
float get_pitch_deg();

/**
 * @brief Liest die gespeicherte Querneigung.
 * @pre imu_update() war im aktuellen Zyklus erfolgreich.
 * @return Rollwinkel um die Längsachse in Grad.
 */
float get_roll_deg();

/**
 * @brief Liest die gespeicherte Gierrate um die Hochachse des Rovers.
 * @pre imu_update() war im aktuellen Zyklus erfolgreich.
 * @return Grad pro Sekunde mit gegenüber der Sensorachse Z umgekehrtem Vorzeichen.
 */
float get_yaw_rate_dps();

/**
 * @brief Aktualisiert die IMU und gibt bei Erfolg periodisch Winkel und Gierrate aus.
 */
void imu_test();

} // namespace HAL::Sensor
