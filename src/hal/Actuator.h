/**
 * @file       Actuator.h
 * @brief      Schnittstelle für Zusatz-Aktoren (Servo & Licht).
 *
 * @details
 * Dieses Modul abstrahiert die Ansteuerung von Komponenten, die nicht
 * direkt zum Fahrwerk gehören.
 *
 * Architektur-Einordnung & Didaktik:
 * - Die Pinbelegung hängt vom Board ab. RGB ist nur am Uno belegt.
 * - Die Funktion `set_camera_angle_deg` begrenzt den Sollwinkel in der Software.
 *
 * @author     Jan Unger
 * @version    1.0.2
 * @date       2025-11-25
 */

#pragma once

#include <Arduino.h>
#include <stdint.h>

namespace HAL::Actuator {

/**
 * @brief Initialisiert Servo und LED-Treiber.
 *
 * @details
 * - Uno mit SoftPWM und Servo, XIAO mit LEDC.
 * - Fährt den Servo in Neutralposition (90°).
 * - Schaltet am Uno alle RGB-Kanäle aus.
 *
 * @pre Muss im setup() aufgerufen werden.
 */
void init();

/**
 * @brief Prüft die Initialisierung des Servotreibers.
 * @return false bei fehlender Zuordnung oder einem LEDC-Schreibfehler.
 */
[[nodiscard]] bool is_ready();

/**
 * @brief Setzt den Sollwinkel für die Kameraneigung ohne Positionsrückmeldung.
 * @param angle_deg Winkel in Grad am Servo, 90° entspricht der Startstellung.
 * @details Die Software begrenzt den Befehl auf 20° bis einschließlich 140°.
 * Am XIAO entsprechen 90° einem 1,5-ms-Impuls bei 50 Hz.
 */
void set_camera_angle_deg(int angle_deg);

// ----------------------------------------------------------------------
// DIAGNOSE-FUNKTIONEN (Nicht-blockierend)
// ----------------------------------------------------------------------

#if !defined(ARDUINO_XIAO_ESP32S3)
/**
 * @brief Testet die RGB-LEDs (Rot -> Grün -> Blau).
 *
 * @details
 * Funktion ist **nicht-blockierend**: Sie nutzt intern `millis()`, um
 * den Zustand nur einmal pro Sekunde zu wechseln.
 *
 * @note Muss zyklisch (z.B. in loop) aufgerufen werden, damit der
 * Wechsel stattfindet.
 */
void rgb_test();
#endif

/**
 * @brief Testet den Servo (Langsamer Sweep).
 *
 * @details
 * Funktion ist **nicht-blockierend**: Bewegt den Servo alle paar
 * Millisekunden um einen kleinen Schritt.
 *
 * @note Dient der Prüfung, ob der Servo mechanisch frei läuft.
 */
void servo_test();

} // namespace HAL::Actuator
