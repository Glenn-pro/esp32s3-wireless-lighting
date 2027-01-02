# 用三塊 ESP32-S3 做無線燈控

[看實機影片](https://www.youtube.com/watch?v=4b6NON8ZEXY) · [接線圖](docs/wiring.pdf) · [English](README.md)

在電腦上按「開燈」，板子把 GPIO 拉高，再回傳執行成功。可是就算我把 LED 拔掉，電腦收到的回覆還是一樣。那我要怎麼知道燈真的有亮？

所以我們在 LED 旁邊放了一顆光敏電阻，另外用一塊板子量亮度。這是我在中央大學修嵌入式系統設計時做的期末專題。三塊板子都用 ESP-IDF 和 FreeRTOS，韌體用 C 寫。

我在電腦上用 Python 寫了個[控制介面](gui/lighting_gui.py)，透過 UART 把指令送到 [C 板](firmware/C_Gateway/main/gateway.c)。C 板再用 Wi-Fi 跟另外兩塊板子通訊。[A 板](firmware/A_Lamp_Keys/main/lamp.c)負責開關燈，[B 板](firmware/B_Sensor_Keys/main/main.c)負責量亮度。

[![實機接線，紙箱裡放的是 LED 和光敏電阻，右邊是 Python 控制台](docs/bench.jpg)](https://www.youtube.com/watch?v=4b6NON8ZEXY)

## 明明燈就亮了，怎麼還是顯示關燈？

一開始測的時候，開燈量到的 ADC 是 1707、1717，程式裡的門檻卻設在 1753。難怪兩次都被判成暗的。

我把關燈時量到的最高值 1232，跟開燈時的最低值 1707 取中間值，四捨五入後把門檻改成 1470，重新編譯、燒錄 B 板。再測一次，開燈 1690、關燈 1218，這次就都判對了。

如果你在舊畫面上看到 1753，那是當時 GUI 的參考線。真正判斷亮暗的地方在 B 板的 [sense.c](firmware/B_Sensor_Keys/main/sense.c)。換個位置，環境光就可能不一樣，所以我也把[當時怎麼校正](docs/BENCH.md#校正光敏電阻)記了下來。

## 指令送了兩次，怎麼知道 GPIO 只寫了一次？

影片最後一段，我們按住 A 板的 BOOT，讓它關燈後故意不回第一次確認。C 板等了大約一秒，透過 UDP 把同一筆指令再送一次。

```text
[A] APPLY  last_id=334 GPIO18=OFF writes=139 rx_ms=7308367
[A] RESEND last_id=334 GPIO18=OFF writes=139 rx_ms=7309377
```

[序列埠紀錄](docs/a-334.png)裡的 `writes` 是 GPIO 的累計寫入次數。這次關燈後是 139，重送後還是 139。A 板[比對連線代號、指令編號和燈態](firmware/A_Lamp_Keys/main/lamp.c#L44-L61)，認出是剛處理過的指令，就只補回確認。

## 想自己跑看看

- 手邊有板子的話，可以照著[接線與燒錄步驟](docs/SETUP.md)做，再看[六段實機影片](docs/DEMOS.md)裡怎麼操作。
- 沒有板子也可以在專案根目錄跑 `python tools/test_host.py`。[電腦端測試](docs/TESTING.md#中文說明)會模擬重送和逾時，也會拿[八筆實測資料](data/commands.csv)核對 GUI 顯示的結果。

這份程式從[小組的期末專題](https://github.com/Hungbao1121/esp32s3-lighting-lab/tree/d6e79639714bd8c4ef2aa71bfe0ae9afaf92a71f)整理而來。影片是當時的實機展示。公開版改成在本機產生 Wi-Fi 設定後，我跑過電腦端測試，還沒用這份設定重新燒錄三塊板子。
