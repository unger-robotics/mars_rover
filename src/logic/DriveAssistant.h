/**
 * @file       DriveAssistant.h
 * @brief      Schnittstelle für Spurhalte- und Kippschutz-Assistent.
 *
 * @details
 * Deklariert die Initialisierungs- und Update-Funktion des Fahrassistenten.
 * Der Assistent nutzt IMU-Daten (Pitch, Gierrate), um:
 * - einen maximalen Kippwinkel zu überwachen (Kippschutz),
 * - bei Geradeausfahrt Gier-Abweichungen aktiv zu korrigieren.
 *
 * Der Gierratenregler ist mit aktivem P-Anteil konfiguriert. Die Faktoren
 * für den I- und den D-Anteil sind zurzeit null.
 *
 * Die Implementierung findet sich in @c DriveAssistant.cpp und verwendet
 * intern @c Logic::PidController, @c HAL::Sensor und @c HAL::Motor.
 */

#pragma once

#include <stdint.h> // explizite, plattformunabhängige Ganzzahltypen

namespace Logic::DriveAssistant {

/**
 * @brief Initialisiert den Assistenten und setzt Regler-Zustände zurück.
 *
 * @details
 * Setzt den internen PID-Regler (Integral-Speicher, letzter Fehler) sowie
 * die Zeitmessung für die Delta-t-Berechnung zurück.
 *
 * @note
 * Sollte einmalig im @c setup() der Anwendung aufgerufen werden, sowie
 * immer dann, wenn eine neue Mission startet, um "Integral Windup"
 * aus vorherigen Fahrten zu verhindern.
 */
void init();

/**
 * @brief Führt Spurhalte- und Kippschutzlogik aus und steuert die Motoren.
 *
 * @param base_pwm Gemeinsamer PWM-Sollwert vor Korrektur und Trimm, 0 bis 255.
 * @pre Die Anwendung hat die IMU im aktuellen Zyklus erfolgreich abgefragt.
 * @retval true Die korrigierten Befehle wurden an HAL::Motor::set_pwm übergeben.
 * @retval false Der Betrag der Längsneigung liegt über 45°. Kein neuer Motorbefehl.
 * @safety Bei false muss der Aufrufer stoppen. Auch bei einer Vorgabe von null
 * kann der Trimm Radbewegung anfordern. Für Stillstand HAL::Motor::stop verwenden.
 */
bool update(uint8_t base_pwm);

} // namespace Logic::DriveAssistant
