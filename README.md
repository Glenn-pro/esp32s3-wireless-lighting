# ESP32-S3 wireless lighting

Three ESP32-S3 boards control an LED over Wi-Fi and verify its output with a light sensor. I wrote the firmware in C using ESP-IDF and FreeRTOS.

[Watch the hardware demo](https://www.youtube.com/watch?v=4b6NON8ZEXY) · [Wiring diagram](docs/wiring.pdf) · [Build and flash](docs/hardware.md#run-on-hardware)

## Firmware

- **[Gateway](firmware/C_Gateway/main/gateway.c)** receives commands from a [Python console](gui/lighting_gui.py) over UART and handles UDP retries and timeouts over Wi-Fi.
- **[LED controller](firmware/A_Lamp_Keys/main/lamp.c#L44-L61)** checks the session and command ID before writing to GPIO18.
- **[Sensor](firmware/B_Sensor_Keys/main/main.c)** averages ten ADC readings and updates an SPI display.

## Hardware tests

| Test | What happened |
| --- | --- |
| Suppress the first acknowledgement | The lamp received the command twice and [wrote to GPIO only once](docs/a-334.png). |
| Cover the sensor and switch the LED on | The sensor reported darkness. The console flagged `MISMATCH`. |
| Suppress the sensor reply | The [sensor read 1669](docs/b-319.png). The [console](docs/gui-319.png) reported a timeout and left the reading blank. |

[All six demos](docs/hardware.md#six-hardware-experiments) · [Recorded commands](data/commands.csv)

[![ESP32-S3 boards, LED, light sensor and Python console on the test bench](docs/bench.jpg)](https://www.youtube.com/watch?v=4b6NON8ZEXY)

### Sensor calibration

The sensor reported OFF even with the LED on. Both readings (1707 and 1717) fell below the original threshold of 1753. I lowered the [threshold](firmware/B_Sensor_Keys/main/settings.h) to 1470, midway between the two ranges. After reflashing, the board correctly classified 1690 as ON and 1218 as OFF.

### Local tests

Run `python tools/test_host.py` for the [host tests](docs/TESTING.md).

The videos show our [original team project](https://github.com/Hungbao1121/esp32s3-lighting-lab/tree/d6e79639714bd8c4ef2aa71bfe0ae9afaf92a71f) at National Central University. The new local Wi-Fi configuration hasn't been tested on the boards.
