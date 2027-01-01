# ESP32-S3 Wireless Lighting & Fault Detection

Three ESP32-S3 boards control a light over Wi-Fi and check whether it actually turned on. A Python console shows which step failed when the LED, the sensor and the gateway disagree.

**[Watch all six demos](https://www.youtube.com/watch?v=4b6NON8ZEXY)** · [繁體中文](README.zh-TW.md) · [Wiring diagram](docs/wiring.pdf) · [Run the tests](#run-the-tests)

[![ESP32-S3 test bench with the LED, light sensor, SPI display and Python console](docs/bench.jpg)](https://www.youtube.com/watch?v=4b6NON8ZEXY)

## One command, three observations

A successful GPIO call only tells us that the output was set. In this project, a separate board measures the light. Each command carries an ID so the operator can compare the three serial logs.

```mermaid
sequenceDiagram
    participant PC as Python GUI
    participant C as Gateway C
    participant A as LED A
    participant B as Sensor B
    PC->>C: REQ over UART
    C->>B: PREP
    B-->>C: READY
    C->>A: SET
    A-->>C: DONE
    C->>B: VERIFY
    B-->>C: RESULT with ADC reading
    C-->>PC: STATE
    C-->>B: STATE
```

| Component | Implementation | Source |
| --- | --- | --- |
| Gateway C | Wi-Fi SoftAP, UDP, heartbeats, deadlines and one retry per request stage | [State machine](firmware/C_Gateway/main/gateway.c) |
| LED A | GPIO18 output, command validation and duplicate suppression within a session | [Command handler](firmware/A_Lamp_Keys/main/lamp.c) |
| Sensor B | Ten 12-bit ADC readings per measurement, threshold comparison and ILI9341 display over SPI | [Sampling tasks](firmware/B_Sensor_Keys/main/main.c) · [Sensor logic](firmware/B_Sensor_Keys/main/sense.c) |
| PC | Tkinter and pySerial for UART control, optional monitoring of A and B, and CSV logs | [Console](gui/lighting_gui.py) · [Protocol](gui/protocol.py) |

## What happens when an acknowledgement goes missing?

In **[Demo 06](https://github.com/Hungbao1121/esp32s3-lighting-lab/releases/download/v1.0.0/demo-06.mp4)**, board A switches the LED off and deliberately skips the first `DONE`. The gateway sends the same `SET` again. A recognizes the session, command ID and target, then resends the acknowledgement. The GPIO write counter stays at **139**.

```text
[A] APPLY  last_id=334 GPIO18=OFF writes=139 rx_ms=7308367
[A] RESEND last_id=334 GPIO18=OFF writes=139 rx_ms=7309377
```

[Original monitor capture](docs/a-334.png) · [Retry and timeout tests](tests/test_deadlines.c)

In **[Demo 05](https://github.com/Hungbao1121/esp32s3-lighting-lab/releases/download/v1.0.0/demo-05.mp4)**, the light was on and the sensor read **1669**. Board B suppressed its measurement reply. The gateway reported `RESULT_TIMEOUT` after 2198 ms and kept the ADC field empty. The sensor log explains the missing value.

[![The LED is on, but the gateway times out on command 319](docs/demo-05.jpg)](https://www.youtube.com/watch?v=4b6NON8ZEXY)

[Gateway screen](docs/gui-319.png) · [LED log](docs/a-319.png) · [Sensor log](docs/b-319.png)

## Six hardware experiments

| Video (MP4) | Test condition | Recorded outcome |
| --- | --- | --- |
| [01](https://github.com/Hungbao1121/esp32s3-lighting-lab/releases/download/v1.0.0/demo-01.mp4) | Normal on / off | ADC 1685 and 1453, both `OK` |
| [02](https://github.com/Hungbao1121/esp32s3-lighting-lab/releases/download/v1.0.0/demo-02.mp4) | Cover the sensor and turn on the LED | A valid reading of 1341 gives `MISMATCH` |
| [03](https://github.com/Hungbao1121/esp32s3-lighting-lab/releases/download/v1.0.0/demo-03.mp4) | Withhold `READY` | `READY_TIMEOUT`, no `SET` sent |
| [04](https://github.com/Hungbao1121/esp32s3-lighting-lab/releases/download/v1.0.0/demo-04.mp4) | Withhold both `DONE` replies | LED on, `DONE_TIMEOUT` |
| [05](https://github.com/Hungbao1121/esp32s3-lighting-lab/releases/download/v1.0.0/demo-05.mp4) | Withhold `RESULT` | Local reading available, gateway value unknown |
| [06](https://github.com/Hungbao1121/esp32s3-lighting-lab/releases/download/v1.0.0/demo-06.mp4) | Withhold only the first `DONE` | Retry succeeds with one GPIO write |

[Eight recorded commands](data/commands.csv) · [Bench notes and calibration](docs/BENCH.md) · [Demo procedure](docs/DEMOS.md)

The BOOT buttons trigger deliberate application-level reply suppression. These experiments do not estimate radio packet loss. Elapsed times cover an entire GUI command.

## Run the tests

Use Python 3.10+ with Tkinter and a native GCC toolchain with C17 support. The tests run offline without boards or network credentials.

```sh
python tools/test_host.py
```

The tests cover the three controllers, 15 simulated commands and nine deadline checks. The Python suite also reconstructs the final gateway messages from the [eight bench records](data/commands.csv) and checks how the console handles a sensor disconnect. [See how the tests work](docs/TESTING.md).

## Run on hardware

The lab used three ESP32-S3 boards with ESP-IDF v6.1.1 and FreeRTOS. See the [wiring diagram](docs/wiring.pdf) and [Windows setup guide in Chinese](docs/SETUP.md) for the pinout and PowerShell commands.

1. Connect the LED to A and the photoresistor divider to B. If you omit the SPI display, set `USE_ILI9341` to `0` in [settings.h](firmware/B_Sensor_Keys/main/settings.h).
2. From the repository root, run `python tools/configure.py` once. Keep the three matching Wi-Fi headers private. Use the same settings for all three boards.
3. In an ESP-IDF shell, enter each project under [firmware](firmware), starting with C. Run `idf.py set-target esp32s3` on first setup, then `idf.py build` and `idf.py -p PORT flash`. Replace `PORT` with that board's serial port.
4. In a separate Python environment at the repository root, run `python -m pip install -r gui/requirements.txt` and `python gui/lighting_gui.py`. Close other serial monitors using the same ports. Select C, click **連線** (Connect) and wait for A and B to come online. Try **開燈** (On) and **關燈** (Off) before the fault tests.

## Project background

I built and tested the three-board system as part of a team project for Embedded Systems Design at National Central University, Taiwan. This edition uses the [shared project source](https://github.com/Hungbao1121/esp32s3-lighting-lab/tree/d6e79639714bd8c4ef2aa71bfe0ae9afaf92a71f) and adds bilingual documentation, recorded command data and repeatable boundary tests. The videos show the original hardware demonstration. The published source generates local Wi-Fi settings for a fresh checkout.
