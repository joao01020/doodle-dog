#include "hardware/LedManager.h"

LedManager::LedManager()
    : enabled_(false)
{
}

void LedManager::begin()
{
    pinMode(LED_PIN, OUTPUT);

    turnOff();
}

void LedManager::turnOn()
{
    setState(true);
}

void LedManager::turnOff()
{
    setState(false);
}

void LedManager::toggle()
{
    setState(!enabled_);
}

void LedManager::setState(bool enabled)
{
    enabled_ = enabled;

    digitalWrite(
        LED_PIN,
        enabled_ ? HIGH : LOW);
}

bool LedManager::isOn() const
{
    return enabled_;
}