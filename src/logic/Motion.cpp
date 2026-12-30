/**
 * @file       Motion.cpp
 * @brief      Basis-Kinematik für Differentialantrieb (Open Loop).
 *
 * @details
 * Dieses Modul implementiert die grundlegenden Bewegungsmuster ("Primitives")
 * für einen Roboter mit Differentialantrieb.
 *
 * Architektur-Einordnung:
 * - Es handelt sich um eine **Open-Loop-Steuerung** (Steuerung).
 * - Es findet KEINE Rückkopplung durch Sensoren statt.
 * - Befehle wie "Fahre geradeaus" gehen davon aus, dass beide Motoren
 * exakt gleich schnell drehen (was physikalisch selten der Fall ist).
 *
 * Für präzise, geregelte Fahrten (Closed Loop) sollte stattdessen der
 * @c Logic::DriveAssistant genutzt werden.
 *
 * @dependency HAL::Motor
 */

#include "logic/Motion.h"
#include "hal/Motor.h" // Zugriff auf Hardware-Treiber

namespace Logic::Motion {

void init() { HAL::Motor::init(); }

void move_forward(uint8_t pwm_magnitude) {
    HAL::Motor::set_pwm(pwm_magnitude, pwm_magnitude);
}

void move_backward(uint8_t pwm_magnitude) {
    const int pwm = -static_cast<int>(pwm_magnitude);
    HAL::Motor::set_pwm(pwm, pwm);
}

void turn_left(uint8_t pwm_magnitude) {
    const int pwm = pwm_magnitude;
    HAL::Motor::set_pwm(-pwm, pwm);
}

void turn_right(uint8_t pwm_magnitude) {
    const int pwm = pwm_magnitude;
    HAL::Motor::set_pwm(pwm, -pwm);
}

void stop_move() { HAL::Motor::stop(); }

} // namespace Logic::Motion
