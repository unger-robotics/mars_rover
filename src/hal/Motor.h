/**
 * @file       Motor.h
 * @brief      Schnittstelle für den Hardware-Treiber (H-Brücke).
 *
 * @details
 * Dieses Modul bildet die unterste Ebene der Antriebssteuerung (HAL).
 *
 * Architektur-Einordnung & Didaktik:
 * - **Open Loop:** Diese Ebene führt Befehle "blind" aus. Sie weiß nicht,
 * ob der Roboter tatsächlich fährt oder ob er gegen eine Wand drückt.
 * - **Abstraktion:** Versteckt die Komplexität der SoftPWM-Bibliothek
 * und der Pin-Manipulationen vor dem Rest des Systems.
 * - `stop()` nimmt die PWM zurück. Der Motor kann mechanisch auslaufen.
 *
 * @author     Jan Unger
 * @version    1.1.0
 * @date       2025-11-25
 */

#pragma once

#include <Arduino.h>
#include <stdint.h>

namespace HAL::Motor {

/**
 * @brief Initialisiert die Motor-Hardware.
 *
 * @details
 * - Konfiguriert Pins als Ausgänge.
 * - Startet SoftPWM am Uno oder vier LEDC-Kanäle am XIAO.
 * - Setzt alle vier PWM-Befehle auf null.
 *
 * @pre Muss einmalig im setup() gerufen werden.
 */
void init();

/**
 * @brief Prüft die Freigabe der Motorausgabe nach init().
 * @return true bei initialisiertem Treiber. Ein LEDC-Fehler sperrt beide Seiten.
 * @safety Die Abfrage liefert keine Rückmeldung über die mechanische Bewegung.
 */
[[nodiscard]] bool is_ready();

/**
 * @brief Gibt je einen vorzeichenbehafteten PWM-Befehl pro Motorgruppe aus.
 * @param left_pwm Linke Gruppe laut Pinbelegung, −255 bis +255 PWM-Stufen.
 * @param right_pwm Rechte Gruppe laut Pinbelegung, −255 bis +255 PWM-Stufen.
 * @details Positive Werte bedeuten vorwärts, negative rückwärts. Der Treiber
 * begrenzt beide Beträge einzeln auf Config::SpeedMax. Bei null werden beide
 * Richtungsleitungen der jeweiligen Gruppe auf null gesetzt.
 * @safety Der Aufrufer prüft vor der Freigabe die Sensoren und die Fehlersperre.
 */
void set_pwm(int left_pwm, int right_pwm);

/**
 * @brief Setzt alle vier Richtungsbefehle auf null. Der Rover kann ausrollen.
 * @safety Die Anwendung muss den Wiederanlauf nach einem Fehler separat sperren.
 */
void stop();

/**
 * @brief Diagnose-Funktion: Motor-Selbsttest.
 *
 * @details
 * Die Routine schaltet bei zyklischem Aufruf von Vorwärts- auf Rückwärtsfahrt,
 * dann auf Links- und Rechtsdrehung und schließlich auf Stopp.
 *
 * @safety Direkte Ansteuerung ohne Sensorprüfung. Nur am gesicherten Aufbau verwenden.
 */
void motor_test_logic();

} // namespace HAL::Motor
