#pragma once

#include <Arduino.h>

#include "config/HardwareConfig.h"

class ButtonManager
{
public:
    ButtonManager();

    void begin();

    void update();

    bool isPressed() const;

    bool justPressed() const;
    bool justReleased() const;

private:
    static constexpr uint8_t BUTTON_PIN =
        HardwareConfig::BUTTON_PIN;

    static constexpr uint32_t DEBOUNCE_MS =
        HardwareConfig::BUTTON_DEBOUNCE_MS;

    bool stableState_;
    bool lastReading_;

    bool justPressed_;
    bool justReleased_;

    uint32_t lastDebounceTime_;
};