#pragma once
#include "Arduino.h"

// Ein gezielt verkürztes Paket darf den Kalibrier- oder Filtercode nie erreichen.
class WireStub {
  public:
#if defined(ARDUINO_XIAO_ESP32S3)
    bool begin(int sda, int scl, uint32_t frequency_hz) {
        return sda == 5 && scl == 6 && frequency_hz == 400000;
    }
    void setTimeOut(uint16_t timeout_ms) { sim::wire_timeout_ms = timeout_ms; }
    int endTransmission(bool = true) {
        return sim::wire_timeout ? 5 : (sim::imu_connected ? 0 : 2);
    }
#else
    void begin() {}
    void setClock(unsigned long) {}
    void setWireTimeout(unsigned long, bool) {}
    bool getWireTimeoutFlag() const { return sim::wire_timeout; }
    int endTransmission(bool = true) { return sim::imu_connected ? 0 : 2; }
#endif
    void beginTransmission(int) {}
    int write(int) { return 1; }
    int requestFrom(int, int count) {
        size_ = sim::imu_connected ? count : 0;
        if (count == 14 && ++sim::packet_count == sim::short_packet_at)
            size_ = 13;
        index_ = 0;
        return size_;
    }
    int available() const { return size_ - index_; }
    int read() {
        if (!available()) throw std::runtime_error("I2C-Paket erschöpft");
        const int offset = index_++;
        if (size_ == 1) return sim::imu_id;
        if (offset == 4) return 0xc0;  // Beschleunigung Z = -16384 bei kopfüber montierter IMU
        const auto z_bits = static_cast<uint16_t>(sim::sensor_z_raw);
        if (offset == 12) return z_bits >> 8;
        if (offset == 13) return z_bits & 0xff;
        return 0;
    }

  private:
    int index_ = 0;
    int size_ = 0;
};
inline WireStub Wire;
