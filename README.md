# ESP32-S3 wireless lighting & fault detection

**Embedded C · ESP-IDF · FreeRTOS · Wi-Fi / UDP · Python**  
[**Watch six hardware demos**](https://www.youtube.com/watch?v=4b6NON8ZEXY) · [Firmware](firmware) · [Wiring](docs/wiring.pdf) · [繁體中文](README.zh-TW.md)

I built a three-board system that switches an LED over Wi-Fi and checks the light with an independent sensor. A Python console ties the command, GPIO action and sensor reading together by ID.

> **Two deliveries, one GPIO write.** I suppressed the first acknowledgement for command 334. The gateway retried, and the lamp replied without switching again. The [serial trace](docs/a-334.png) shows the write counter holding at **139** on retry. [See the C logic](firmware/A_Lamp_Keys/main/lamp.c#L44-L61).

[![Three ESP32-S3 boards, light sensor, LCD and Python console on the test bench. Click to watch the demo.](docs/bench.jpg)](https://www.youtube.com/watch?v=4b6NON8ZEXY)

## Was the light off, or was the reading missing?

| Hardware test | What the console reported |
| --- | --- |
| Cover the sensor and request ON | **MISMATCH** · ADC 1341 fell below the 1470 threshold. The sensor reported darkness. |
| Withhold the sensor reply | **RESULT_TIMEOUT** · The [sensor measured 1669](docs/b-319.png) but the [console showed no value](docs/gui-319.png). |
| Withhold only the first lamp reply | **OK** · The retry recovered the acknowledgement. The sensor confirmed OFF with ADC 1260. |

[All eight commands](data/commands.csv) · [Six experiments and protocol diagram](docs/hardware.md) · [Bench photos and logs](docs/BENCH.md)

## Inside the firmware

- **[Gateway](firmware/C_Gateway/main/gateway.c)** runs the UDP state machine, checks heartbeats and retries each stage at most once.
- **[Lamp](firmware/A_Lamp_Keys/main/lamp.c)** checks the session, command ID and target before driving GPIO18.
- **[Sensor](firmware/B_Sensor_Keys/main/main.c)** uses FreeRTOS tasks to average ten ADC readings and update an SPI display.
- **[Python console](gui/lighting_gui.py)** controls the gateway over UART and records command history for debugging.

Run `python tools/test_host.py` to check the controllers without boards, including 15 simulated commands and nine deadline cases. [Test setup](docs/TESTING.md) · [Flash the boards](docs/hardware.md#run-on-hardware)

---

Embedded Systems Design, National Central University, Taiwan. This edition builds on the [team project](https://github.com/Hungbao1121/esp32s3-lighting-lab/tree/d6e79639714bd8c4ef2aa71bfe0ae9afaf92a71f) with bilingual guides, recorded data and repeatable tests. Missing replies were injected deliberately.
