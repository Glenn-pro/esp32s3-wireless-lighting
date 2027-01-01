# ESP32-S3 無線照明與故障診斷

**嵌入式 C · ESP-IDF · FreeRTOS · Wi-Fi / UDP · Python**  
[**觀看六段實機展示**](https://www.youtube.com/watch?v=4b6NON8ZEXY) · [韌體原始碼](firmware) · [接線圖](docs/wiring.pdf) · [English](README.md)

我用三塊 ESP32-S3 分別負責無線通訊、LED 控制和光照量測。按下開燈後，獨立的感測板會確認燈是否真的亮了。Python 控制台用同一個命令編號串起三塊板子的紀錄，方便定位故障。

> **同一筆指令收到兩次，GPIO 只寫入一次。** 我讓燈控板刻意略過第 334 筆指令的第一次回覆。閘道重送後，燈控板辨識出重複指令，只補回確認。[序列埠紀錄](docs/a-334.png)顯示累計寫入次數維持在 **139**。[查看 C 程式的判斷條件](firmware/A_Lamp_Keys/main/lamp.c#L44-L61)

[![三塊 ESP32-S3、光敏電阻、LCD 和 Python 控制台，點圖觀看實機展示](docs/bench.jpg)](https://www.youtube.com/watch?v=4b6NON8ZEXY)

## 燈沒亮，還是量測結果沒送到？

| 實機測試 | 控制台如何判斷 |
| --- | --- |
| 遮住感測器再開燈 | **MISMATCH** · 收到 ADC 1341，低於門檻 1470，判定亮度與指令不符。 |
| 讓感測板略過量測回覆 | **RESULT_TIMEOUT** · [感測板量到 1669](docs/b-319.png)，[控制台保留空值](docs/gui-319.png)，避免誤判為關燈。 |
| 只略過燈控板第一次回覆 | **OK** · 重送後收到確認，感測板量到 ADC 1260，確認燈已關閉。 |

[八筆實測數據](data/commands.csv) · [六段影片與操作步驟](docs/DEMOS.md) · [通訊時序與感測校正](docs/hardware.zh-TW.md)

## 從程式碼看系統設計

- **[閘道板](firmware/C_Gateway/main/gateway.c)**　用狀態機管理 UDP 通訊、心跳和逾時，每個階段最多重送一次。
- **[燈控板](firmware/A_Lamp_Keys/main/lamp.c)**　比對連線代號、指令編號和目標燈態，決定是否寫入 GPIO18。
- **[感測板](firmware/B_Sensor_Keys/main/main.c)**　用 FreeRTOS 任務處理量測，平均十筆 ADC 讀值，透過 SPI 更新螢幕。
- **[Python 控制台](gui/lighting_gui.py)**　透過 UART 送出指令，保存歷史紀錄供除錯。

在電腦上執行 `python tools/test_host.py`，可重跑 15 筆模擬指令與 9 個逾時邊界案例。[測試環境](docs/TESTING.md#中文說明) · [安裝與燒錄](docs/SETUP.md)

---

中央大學嵌入式系統設計期末專題。這個版本以[小組共用程式](https://github.com/Hungbao1121/esp32s3-lighting-lab/tree/d6e79639714bd8c4ef2aa71bfe0ae9afaf92a71f)為基礎，補上雙語導覽、實測資料與自動化測試。實驗透過按鍵模擬回覆遺失。
