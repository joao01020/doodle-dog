#include "communication/SerialProtocol.h"

#include "config/HardwareConfig.h"

#include <cstring>

SerialProtocol::SerialProtocol(
    LedManager &led)
    : led_(led),
      bufferIndex_(0),
      overflow_(false)
{
    buffer_[0] = '\0';
}

void SerialProtocol::begin()
{
    Serial.begin(
        HardwareConfig::SERIAL_BAUD_RATE);

    bufferIndex_ = 0;
    overflow_ = false;
}

void SerialProtocol::update()
{
    while (Serial.available() > 0)
    {
        const char character =
            static_cast<char>(Serial.read());

        if (character == '\r')
        {
            continue;
        }

        if (character == '\n')
        {
            if (
                !overflow_ && bufferIndex_ > 0)
            {
                buffer_[bufferIndex_] = '\0';

                processCommand(buffer_);
            }

            bufferIndex_ = 0;
            overflow_ = false;

            continue;
        }

        if (overflow_)
        {
            continue;
        }

        if (bufferIndex_ < BUFFER_SIZE - 1)
        {
            buffer_[bufferIndex_++] = character;
        }
        else
        {
            overflow_ = true;
        }
    }
}

void SerialProtocol::processCommand(
    const char *command)
{
    if (strcmp(command, "LED_ON") == 0)
    {
        led_.turnOn();

        Serial.println("OK:LED_ON");
    }
    else if (strcmp(command, "LED_OFF") == 0)
    {
        led_.turnOff();

        Serial.println("OK:LED_OFF");
    }
    else if (strcmp(command, "PING") == 0)
    {
        Serial.println("PONG");
    }
    else if (strcmp(command, "STATUS") == 0)
    {
        Serial.println(
            led_.isOn()
                ? "STATUS:LED_ON"
                : "STATUS:LED_OFF");
    }
    else
    {
        Serial.println("ERROR:UNKNOWN_COMMAND");
    }
}

void SerialProtocol::sendReady()
{
    Serial.println("READY");
}

void SerialProtocol::sendFeedRequest()
{
    Serial.println("FEED");
}