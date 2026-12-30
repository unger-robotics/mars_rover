#pragma once

#include <cstdint>

// SoftPWM-Aufrufe von Motor- und RGB-Treiber. Der Test beobachtet die
// Sollwerte pro Pin. Timer, Ausgangsspannung und Mechanik werden nicht simuliert.
inline void SoftPWMBegin(uint8_t = 0) {}
inline void SoftPWMSetFadeTime(int8_t, uint16_t, uint16_t) {}
void SoftPWMSet(int8_t pin, uint8_t value, uint8_t hardset = 0);
