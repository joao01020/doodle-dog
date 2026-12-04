#pragma once

#include <Arduino.h>

#include "config/HardwareConfig.h"

class LedManager
{
public:
    LedManager();

    void begin();

    void turnOn();
    void turnOff();
    void toggle();

    void setState(bool enabled);

    bool isOn() const;

private:
    static constexpr uint8_t LED_PIN =
        HardwareConfig::LED_PIN;

    bool enabled_;
};