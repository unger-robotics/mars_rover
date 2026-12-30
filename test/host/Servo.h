#pragma once

#include "Arduino.h"

// Ersatz für den Uno-Servo. Die Regelung und die Begrenzung laufen in Actuator.cpp.
class Servo {
  public:
    void attach(int pin) { attached_ = pin == 6 && !sim::servo_fault; }
    bool attached() const { return attached_; }
    void write(int angle_deg) { sim::camera_angle_deg = angle_deg; }

  private:
    bool attached_ = false;
};
