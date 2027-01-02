# Wireless lighting with three ESP32-S3 boards

[Watch the demo](https://www.youtube.com/watch?v=4b6NON8ZEXY) · [Wiring diagram](docs/wiring.pdf) · [繁體中文](README.zh-TW.md)

If I unplugged the LED and clicked the ON button in the app, the board could still set its GPIO pin high and send back a success message. How would I know whether the light actually came on?

That's why we put a light sensor next to the LED. In this project for my embedded systems class at NCU, we used three ESP32-S3 boards and wrote the firmware in C using ESP-IDF and FreeRTOS. One board talks to a [Python app](gui/lighting_gui.py) over UART. It sends commands over Wi-Fi to the [lamp](firmware/A_Lamp_Keys/main/lamp.c) and gets a separate reading from the [sensor](firmware/B_Sensor_Keys/main/main.c).

[![Our setup with the LED and light sensor inside a cardboard box, next to the laptop running the Python app](docs/bench.jpg)](https://www.youtube.com/watch?v=4b6NON8ZEXY)

## The LED was on, but the sensor reported OFF

During setup I got ADC readings of 1707 and 1717 with the light on. Our threshold was 1753, so both readings counted as dark.

The highest reading with the light off was 1232. I took the midpoint between that and 1707, set the threshold to 1470 and flashed the sensor board again. This time it read 1690 for ON and 1218 for OFF.

If you spot 1753 in the old GUI, that's the reference line we had on screen at the time. The actual decision happens in [sense.c](firmware/B_Sensor_Keys/main/sense.c). I kept the [calibration notes](docs/BENCH.md#校正光敏電阻) because even moving the sensor can change the readings.

## What if the reply gets lost?

In the last demo we held down BOOT on the lamp board to skip its first reply. The [gateway](firmware/C_Gateway/main/gateway.c) waited about a second and sent the same UDP command again.

```text
[A] APPLY  last_id=334 GPIO18=OFF writes=139 rx_ms=7308367
[A] RESEND last_id=334 GPIO18=OFF writes=139 rx_ms=7309377
```

Look at `writes` in the [serial log](docs/a-334.png). It stays at 139. The lamp [recognizes the same command](firmware/A_Lamp_Keys/main/lamp.c#L44-L61) in the current session and sends the acknowledgement again without touching GPIO18.

## Trying it out

- If you have three boards, [build and flash the firmware](docs/hardware.md#run-on-hardware). The [six demo clips](docs/hardware.md#six-hardware-experiments) show what to expect.
- To try it on a laptop, run `python tools/test_host.py` from the project root. The [host tests](docs/TESTING.md) simulate retries and timeouts and check the GUI against [eight recorded commands](data/commands.csv).

This repo grew out of our [team project](https://github.com/Hungbao1121/esp32s3-lighting-lab/tree/d6e79639714bd8c4ef2aa71bfe0ae9afaf92a71f). The video shows the original setup. I've run the host tests here but haven't reflashed the boards with the new local Wi-Fi configuration.
