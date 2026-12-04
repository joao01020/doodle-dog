#include "hardware/ButtonManager.h"

ButtonManager::ButtonManager()
    : stableState_(HIGH),
      lastReading_(HIGH),
      justPressed_(false),
      justReleased_(false),
      lastDebounceTime_(0)
{
}

void ButtonManager::begin()
{
    pinMode(
        BUTTON_PIN,
        INPUT_PULLUP);

    stableState_ = digitalRead(BUTTON_PIN);

    lastReading_ = stableState_;

    lastDebounceTime_ = millis();
}

void ButtonManager::update()
{
    justPressed_ = false;
    justReleased_ = false;

    const bool reading =
        digitalRead(BUTTON_PIN);

    const uint32_t now = millis();

    if (reading != lastReading_)
    {
        lastDebounceTime_ = now;

        lastReading_ = reading;
    }

    if (
        now - lastDebounceTime_ >= DEBOUNCE_MS)
    {
        if (reading != stableState_)
        {
            stableState_ = reading;

            if (stableState_ == LOW)
            {
                justPressed_ = true;
            }
            else
            {
                justReleased_ = true;
            }
        }
    }
}

bool ButtonManager::isPressed() const
{
    return stableState_ == LOW;
}

bool ButtonManager::justPressed() const
{
    return justPressed_;
}

bool ButtonManager::justReleased() const
{
    return justReleased_;
}