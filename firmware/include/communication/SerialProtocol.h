#pragma once

#include <Arduino.h>

#include "hardware/LedManager.h"

class SerialProtocol
{
public:
    explicit SerialProtocol(
        LedManager &led);

    void begin();

    void update();

    void sendReady();

    void sendFeedRequest();

private:
    static constexpr size_t BUFFER_SIZE = 64;

    LedManager &led_;

    char buffer_[BUFFER_SIZE];

    size_t bufferIndex_;

    bool overflow_;

    void processCommand(
        const char *command);
};