#include <Arduino.h>

#include "config/HardwareConfig.h"

#include "hardware/LedManager.h"
#include "hardware/ButtonManager.h"

#include "communication/SerialProtocol.h"

LedManager led;

ButtonManager button;

SerialProtocol protocol(led);

void setup()
{
    led.begin();

    button.begin();

    protocol.begin();

    protocol.sendReady();
}

void loop()
{
    protocol.update();

    button.update();

    if (button.justPressed())
    {
        protocol.sendFeedRequest();
    }
}