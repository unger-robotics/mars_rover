/**
 * @file       main.cpp
 * @brief      "Hallo Welt" & Hardware-Selbsttest für Seeed XIAO ESP32S3.
 * @author     Jan Unger
 * @version    1.1.0 (ESP32 Focus)
 * @date       2025-11-26
 *
 * @details
 * Dieser Sketch dient als "Proof of Concept" für die moderne C++-Entwicklung
 * auf dem ESP32. Er demonstriert:
 * 1. **Modern C++ (C++20):** Nutzung von `std::vector` und Range-based Loops.
 * 2. **Non-Blocking I/O:** Zeitsteuerung ohne `delay()`.
 * 3. **Hardware-Check:** Blinken der User-LED (GPIO 21).
 *
 * @note
 * Um Konflikte mit den AVR-Treibern (HAL) zu vermeiden, nutzt dieser Sketch
 * keine Module aus `src/hal/` oder `src/logic/`, sondern ist standalone.
 *
 * @platform Seeed Studio XIAO ESP32S3
 */

#include <Arduino.h>
#include <inttypes.h>
#include <vector> // STL-Container (nur auf ESP32/ARM möglich, nicht auf AVR)

// ----------------------------------------------------------------------
// 1. HARDWARE-KONFIGURATION
// ----------------------------------------------------------------------

/**
 * @brief   Pin-Nummer der Onboard-User-LED.
 * @hardware XIAO ESP32S3: GPIO 21 (Low-Active? Zu prüfen).
 * @note    `constexpr` sorgt dafür, dass der Wert zur Compile-Zeit feststeht
 * und keinen RAM verbraucht.
 */
constexpr int user_led_pin = 21;

/**
 * @struct  SystemStatus
 * @brief   Datenstruktur für Telemetrie-Simulation.
 */
struct SystemStatus {
    const char *module_name; ///< Name des Subsystems
    uint32_t uptime_ms;        ///< Laufzeit in ms
    bool active;            ///< Status-Flag
};

// ----------------------------------------------------------------------
// 2. FUNKTIONEN
// ----------------------------------------------------------------------

/**
 * @brief   Verarbeitet Daten mittels C++ Standard Template Library (STL).
 *
 * @details
 * Zeigt, wie `std::vector` effizient per `const reference` übergeben wird,
 * um unnötige Datenkopien im RAM zu vermeiden.
 *
 * @param   data  Konstante Referenz auf den Vektor.
 */
void process_data(const std::vector<int> &data) {
    Serial.printf("[STL Check] Vektor Größe: %zu | Elemente: ", data.size());

    // Modern C++: Range-based for loop
    for (const int &val : data) {
        Serial.printf("%d ", val);
    }
    Serial.println();
}

// ----------------------------------------------------------------------
// 3. MAIN LOOP & SETUP
// ----------------------------------------------------------------------

/**
 * @brief   Initialisierung der Hardware.
 * @pre     USB-Serial muss verbunden sein.
 */
void setup() {
    // 1. Serielle Schnittstelle starten
    Serial.begin(115200);

    // 2. GPIO konfigurieren
    pinMode(user_led_pin, OUTPUT);

    // 3. Warten auf USB (wichtig bei Native USB des S3)
    // Wir warten max. 2 Sekunden, damit der Boot nicht ewig hängt,
    // falls kein PC angeschlossen ist.
    unsigned long start_ms = millis();
    while (!Serial && (millis() - start_ms < 2000)) {
        delay(10);
    }

    Serial.println("\n=== GALAXY RVR: ESP32 CORE TEST ===");
    Serial.printf("CPU Frequenz: %" PRIu32 " MHz\n", ESP.getCpuFreqMHz());
    Serial.printf("Flash Größe: %" PRIu32 " MiB\n",
                  ESP.getFlashChipSize() / (1024 * 1024));
}

/**
 * @brief   Hauptschleife (Nicht-blockierend).
 *
 * @details
 * Implementiert einen einfachen Scheduler, der alle 500ms:
 * 1. Die LED umschaltet (Heartbeat).
 * 2. Einen dynamischen Vektor erzeugt und verarbeitet.
 */
void loop() {
    static unsigned long last_update_ms = 0;
    static bool led_state = false;

    unsigned long now = millis();

    // Delta-Time Check (500ms Intervall)
    if (now - last_update_ms >= 500) {
        last_update_ms = now;

        // A. LED Toggeln
        led_state = !led_state;
        // Hinweis: Viele Onboard-LEDs sind "Low Active" (LOW = An).
        // Wir schreiben hier den logischen Zustand.
        digitalWrite(user_led_pin, led_state ? LOW : HIGH);

        // B. Modern C++ Features testen
        // Erstelle dynamisch einen Vektor mit Zufallszahlen
        std::vector<int> sensor_values = {
            10, 20, static_cast<int>(random(100, 999)) // Zufallswert
        };

        // Verarbeite die Daten
        process_data(sensor_values);
    }
}
