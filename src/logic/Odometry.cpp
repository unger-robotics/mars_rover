#include "logic/Odometry.h"
#include <Arduino.h> // PI, cos, sin

namespace Logic {

Odometry::Odometry() : x_cm_(0.0f), y_cm_(0.0f) {}

void Odometry::reset() {
    x_cm_ = 0.0f;
    y_cm_ = 0.0f;
}

void Odometry::update(float yaw_deg, float dt_s, float voltage_v, bool is_moving) {
    // Bei einer Drehung auf der Stelle ändert sich nur der externe Gierwinkel.
    if (!is_moving) {
        return;
    }

    // Das Spannungsmodell skaliert den für den Fahrversuch kalibrierten Wert.
    float speed_factor = voltage_v / reference_voltage_v;
    float speed_cm_per_s = reference_speed_cm_per_s * speed_factor;
    float step_cm = speed_cm_per_s * dt_s;
    float yaw_rad = yaw_deg * (PI / 180.0f);

    x_cm_ += step_cm * cos(yaw_rad);
    y_cm_ += step_cm * sin(yaw_rad);
}

} // namespace Logic
