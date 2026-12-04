#pragma once

#include <Arduino.h>

namespace HardwareConfig
{
    constexpr uint8_t LED_PIN = 2;

    constexpr uint8_t BUTTON_PIN = 11;

    constexpr uint32_t SERIAL_BAUD_RATE = 115200;

    constexpr uint32_t BUTTON_DEBOUNCE_MS = 30;
}