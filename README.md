# Doodle Dog

An experimental interactive character that connects the digital world with
physical hardware.

Doodle Dog is a minimalist, procedurally animated 2D dog that lives on your
computer screen, interacts with its environment, expresses emotions, and
communicates with real electronic devices.

<p align="center">
  <strong>English</strong> |
  <a href="README.pt-BR.md">Português (Brasil)</a>
</p>

## Overview

The project explores the relationship between animation, software, electronics,
and interactive storytelling.

Instead of being just a conventional animation, Doodle Dog can interact with
physical hardware through an ESP32, creating a connection between virtual
actions and real-world events.

## Character Showcase

<p align="center">
  <img src="docs/images/dog-preview.png" alt="Doodle Dog exploring" width="48%">
  <img src="docs/images/dog-barking.png" alt="Doodle Dog barking" width="48%">
</p>

<p align="center">
  Exploring the environment and expressing emotions.
</p>

## Features

### Character

- Procedural 2D animation.
- Minimalist hand-drawn visual style.
- Walking and dynamic body movements.
- Curiosity, anger, impatience, and happiness.
- Virtual button interaction.
- Animated barking and facial expressions.
- Eating, resting, and sleeping animations.

### Interactive Environment

- Animated virtual cursor.
- Interactive food bowl.
- Animated food bag.
- Food particle simulation.
- Complete feeding sequence.
- Automatic bowl removal.

### Hardware Integration

- ESP32-S3 support.
- Bidirectional USB serial communication.
- Physical LED synchronized with virtual interactions.
- Physical button to trigger feeding.
- Hardware button debouncing.
- Automatic serial reconnection.
- Standalone operation without connected hardware.

### Sound Design

- Dedicated sound management system.
- Walking sound effects.
- Synchronized barking audio.
- Virtual button sound effects.
- Food pouring and eating sounds.
- Sleeping and snoring effects.
- Individual volume control.
- Dedicated audio channel to prevent overlapping barks.

## How It Works

The dog explores its environment and discovers a virtual button.

When the dog presses the button, a command is sent to the ESP32, activating a
physical LED.

If no food is provided, the dog becomes impatient, repeatedly presses the
button, and starts barking.

When a physical button connected to the ESP32 is pressed, the feeding sequence
begins.

A virtual cursor brings a bowl and pours food into it. The dog eats, becomes
happy, and eventually falls asleep.

## Architecture

```text
+---------------------------+
|        Doodle Dog         |
|      Python / Pygame      |
|                           |
|  Character State Machine  |
|  Animation System         |
|  Interactive Environment  |
|  Sound Manager            |
+-------------+-------------+
              |
       USB Serial Protocol
              |
+-------------+-------------+
|         ESP32-S3          |
|       C++ / Arduino       |
|                           |
|  LED Controller           |
|  Button Controller        |
|  Serial Protocol          |
+-------------+-------------+
              |
      Physical Hardware
```

## Technologies

| Technology        | Purpose                         |
| ----------------- | ------------------------------- |
| Python            | Application development         |
| Pygame            | Rendering, animation, and audio |
| PySerial          | USB serial communication        |
| C++               | Embedded firmware               |
| Arduino Framework | Hardware abstraction            |
| PlatformIO        | Firmware development            |
| ESP32-S3          | Physical interaction            |

## Project Structure

```text
doodle-dog/
├── assets/
│   ├── sprites/
│   └── sounds/
├── src/
│   ├── animation/
│   ├── audio/
│   ├── character/
│   ├── communication/
│   ├── environment/
│   └── main.py
├── firmware/
│   ├── include/
│   │   ├── communication/
│   │   ├── config/
│   │   └── hardware/
│   ├── src/
│   │   ├── communication/
│   │   ├── hardware/
│   │   └── main.cpp
│   └── platformio.ini
├── tests/
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### Requirements

- Python 3
- Pygame
- PySerial
- Git

For physical hardware integration:

- PlatformIO
- ESP32-S3 Super Mini
- LED
- 330-ohm resistor
- Push button
- USB data cable
- Jumper wires
- Breadboard

### Clone the Repository

```bash
git clone https://github.com/joao01020/doodle-dog.git

cd doodle-dog
```

### Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate the environment on Linux or macOS:

```bash
source .venv/bin/activate
```

On Windows:

```powershell
.venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Application

```bash
python src/main.py
```

The application can run without an ESP32 connected.

## Controls

| Control         | Action                         |
| --------------- | ------------------------------ |
| F               | Trigger feeding when available |
| R               | Restart the animation          |
| ESC             | Close the application          |
| Physical button | Trigger feeding when available |

## Hardware Setup

The current hardware configuration uses an ESP32-S3 Super Mini.

### Pin Configuration

| Component   | GPIO    | Configuration    |
| ----------- | ------- | ---------------- |
| LED         | GPIO 2  | Digital output   |
| Push button | GPIO 11 | Internal pull-up |

### Wiring

```text
ESP32-S3

GPIO 2 ---- 330Ω ---- LED ---- GND

GPIO 11 ---- Push Button ---- GND
```

The LED is active HIGH.

The push button is active LOW and uses the internal pull-up resistor.

### Upload the Firmware

Navigate to the firmware directory:

```bash
cd firmware
```

Build the firmware:

```bash
pio run
```

Upload it to the ESP32:

```bash
pio run --target upload
```

Connect the ESP32 to the computer and run the Python application.

The default serial configuration is:

```text
Port: /dev/ttyACM0
Baud rate: 115200
```

The serial port may need to be adjusted depending on your operating system and
hardware.

Close any active serial monitor before running the application.

## Serial Communication Protocol

Doodle Dog uses a simple newline-delimited serial communication protocol.

### Application to ESP32

| Command | Description                |
| ------- | -------------------------- |
| LED_ON  | Turn on the physical LED   |
| LED_OFF | Turn off the physical LED  |
| PING    | Check device communication |
| STATUS  | Request LED status         |

### ESP32 to Application

| Message               | Description                     |
| --------------------- | ------------------------------- |
| READY                 | Device initialization completed |
| FEED                  | Physical button pressed         |
| OK:LED_ON             | LED activation acknowledged     |
| OK:LED_OFF            | LED deactivation acknowledged   |
| PONG                  | Response to PING                |
| STATUS:LED_ON         | LED is currently on             |
| STATUS:LED_OFF        | LED is currently off            |
| ERROR:UNKNOWN_COMMAND | Invalid command received        |

## Character State Machine

The character behavior is controlled by a state machine.

```mermaid
stateDiagram-v2
    [*] --> WALKING
    WALKING --> CURIOUS
    CURIOUS --> CLIMBING
    CLIMBING --> PRESSING
    PRESSING --> WAITING
    WAITING --> PRESSING
    WAITING --> IMPATIENT
    IMPATIENT --> ANGRY
    ANGRY --> IMPATIENT

    PRESSING --> WATCHING
    WAITING --> WATCHING
    ANGRY --> WATCHING
    IMPATIENT --> WATCHING

    WATCHING --> DESCENDING
    DESCENDING --> APPROACHING_BOWL
    APPROACHING_BOWL --> EATING
    EATING --> HAPPY
    HAPPY --> WALKING_TO_REST
    WALKING_TO_REST --> LYING_DOWN
    LYING_DOWN --> SLEEPING
```

## Sound System

The audio system synchronizes sound effects with character states and
environmental events.

Sound effects are stored in:

```text
assets/sounds/
```

The sound manager supports:

- Audio preloading.
- Individual volume configuration.
- Continuous sound playback.
- Event-driven sound effects.
- Barking animation synchronization.
- Dedicated barking audio channel.
- Graceful operation when audio is unavailable.

## Project Philosophy

Doodle Dog is built around three principles:

- **Simplicity:** expressive characters without complex graphics.
- **Interactivity:** meaningful connections between software and hardware.
- **Creativity:** exploring new ways to tell stories through programming and
  electronics.

The goal is to create a small digital character capable of interacting with the
physical world through increasingly creative experiments.

## Roadmap

- [x] Procedural character animation
- [x] Character state machine
- [x] Virtual button interaction
- [x] Feeding system
- [x] ESP32-S3 integration
- [x] Bidirectional serial communication
- [x] Sound management system
- [x] Synchronized barking animation
- [ ] Improved character expressions
- [ ] Servo motor integration
- [ ] Physical food dispenser experiment
- [ ] Additional interactive objects
- [ ] Expanded character behaviors
- [ ] Automated testing
- [ ] Cross-platform improvements
- [ ] Additional interactive episodes

## Project Status

Doodle Dog is currently experimental and under active development.

New features, behaviors, hardware integrations, and interactive experiences will
be introduced progressively.

## Contributing

Contributions, suggestions, bug reports, and experimental ideas are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Commit your changes.
5. Open a pull request.

You can also open an issue to discuss new ideas or improvements.

## Audio Credits

Third-party sound effects are subject to their respective licenses.

Audio sources and attribution must be documented where required.

## Author

Created by [João Vitor](https://github.com/joao01020).

An independent experiment in programming, electronics, animation, and
interactive storytelling.

---

A little digital dog exploring the physical world.

## License

The source code is licensed under the [MIT License](LICENSE).

Third-party audio assets are subject to their respective licenses.
