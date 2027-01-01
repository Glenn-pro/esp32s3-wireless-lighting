# ESP32-S3 三板無線照明與故障診斷

在電腦按下開燈，程式可以知道 GPIO 已經寫入，但要怎麼確認燈真的亮了？這套系統用另一塊板子量光，並在控制台保留每個階段的回覆。發生異常時，可以用同一個命令編號對照三塊板子的紀錄。

**[觀看六段實機展示](https://www.youtube.com/watch?v=4b6NON8ZEXY)** · [English](README.md) · [接線圖](docs/wiring.pdf) · [安裝與燒錄](docs/SETUP.md) · [測試方法](docs/TESTING.md)

[![實機桌面、LED、感測電路、TFT 與電腦控制台](docs/bench.jpg)](https://www.youtube.com/watch?v=4b6NON8ZEXY)

## 從電腦送出一筆命令

電腦透過 USB UART 連接 C 板。C 建立 Wi-Fi SoftAP，A 和 B 連入後透過 UDP 交換命令與心跳。三塊板子都使用 C、ESP-IDF 和 FreeRTOS。

| 元件 | 功能 | 程式入口 |
| --- | --- | --- |
| 電腦控制台 | Python、Tkinter、pySerial。送出命令、監看各板資訊、保存 CSV | [GUI](gui/lighting_gui.py) · [序列協定](gui/protocol.py) |
| C 閘道 | 確認節點在線，依序等待準備、執行與量測回覆，處理逾時和重送 | [gateway.c](firmware/C_Gateway/main/gateway.c) |
| A 照明 | 控制 GPIO18，依連線代號、命令 ID 與目標辨識重送 | [lamp.c](firmware/A_Lamp_Keys/main/lamp.c) |
| B 感測 | 經 GPIO4 取得 12 位元 ADC 讀值，判斷燈態，透過 SPI 更新 ILI9341 螢幕 | [main.c](firmware/B_Sensor_Keys/main/main.c) · [sense.c](firmware/B_Sensor_Keys/main/sense.c) |

```mermaid
sequenceDiagram
    participant PC as 電腦
    participant C as C 閘道
    participant A as A 照明
    participant B as B 感測
    PC->>C: REQ 開燈
    C->>B: PREP 準備量測
    B-->>C: READY
    C->>A: SET 設定輸出
    A-->>C: DONE
    C->>B: VERIFY 驗證燈態
    B-->>C: RESULT 燈態與 ADC
    C-->>PC: STATE 顯示結果
    C-->>B: STATE 核對遠端確認
```

## 兩個值得對照的實驗

### #334　相同命令送了兩次，GPIO 寫了幾次？

按住 A 的 BOOT 再關燈，讓 A 略過第一次 `DONE`。C 約一秒後重送相同的 `SET`。A 辨識出重複要求，只補回執行確認。[原始畫面](docs/a-334.png)裡兩次的累計寫入次數都停在 139。

```text
[A] APPLY  last_id=334 GPIO18=OFF writes=139 rx_ms=7308367
[A] RESEND last_id=334 GPIO18=OFF writes=139 rx_ms=7309377
```

這個機制依賴同一連線內保存的命令狀態。板子重開或更換連線時，必須重新核對連線代號。

### #319　燈亮了，控制台卻沒有 ADC 讀值

[![實機展示，左下為感測端的本地量測，右上為閘道端逾時](docs/demo-05.jpg)](https://www.youtube.com/watch?v=4b6NON8ZEXY)

| 從哪裡看 | 紀錄 | 能確認的事 |
| --- | --- | --- |
| [A 板序列埠](docs/a-319.png) | GPIO18 已設為 ON | 控制板執行了這筆命令 |
| [B 板序列埠](docs/b-319.png) | ADC 1669，出現 DROP RESULT | B 判亮，測試程式刻意略過量測回覆 |
| [C 板回報的 GUI 畫面](docs/gui-319.png) | 2198 ms 後出現 RESULT_TIMEOUT | C 沒有收到有效量測，讀值維持未知 |

只看控制台，無法區分 B 沒收到請求、沒有送出回覆，或回覆在途中遺失。這次能找到原因，是因為 B 的紀錄也保留了同一個 ID。

## 感測門檻怎麼決定？

B 板透過 FreeRTOS 佇列派發量測工作。等待約 200 ms 後，每隔約 10 ms 讀一次 ADC，共取十筆有效值做整數平均。若讀取失敗，系統另外回報感測錯誤。

原門檻 1753 高於校正時的兩筆開燈讀值。取關燈最高值 1232 和開燈最低值 1707 的中點，四捨五入為 **1470**。展示時的關燈讀值 1453 距離門檻只有 17，換場地就需要重新確認環境光與感測器位置。

![開關燈校正數據及新舊門檻](docs/calibration.png)

## 六段展示與驗證

[下載六段實機影片與查看操作步驟](docs/DEMOS.md) · [八筆命令 CSV](data/commands.csv) · [通訊細節](docs/PROTOCOL.md)

影片涵蓋正常開關、遮光、缺少 READY、缺少 DONE、缺少 RESULT，以及重傳成功。測試利用按鍵刻意略過特定回覆，不能拿來推估真實無線掉包率。CSV 的耗時包含 GUI 發送到結案的整段流程。

在有 Python 3.10 以上、Tkinter 及支援 C17 的 GCC 環境，於專案根目錄執行下列指令即可測試，不需要開發板。

```sh
python tools/test_host.py
```

這套[測試](docs/TESTING.md)涵蓋 15 筆三板模擬命令和九個逾時邊界案例，也會用八筆實測紀錄重建閘道的最終回覆，核對控制台顯示的結果，並檢查感測端斷線後是否清除舊讀值。實機部分請依[接線與燒錄步驟](docs/SETUP.md)操作。

## 專案背景

這是我在中央大學嵌入式系統設計課程中，與組員一同完成的期末專題。我參與從三板韌體、電腦控制台到實機整合與驗證的完整流程。這個版本以[小組共用程式](https://github.com/Hungbao1121/esp32s3-lighting-lab/tree/d6e79639714bd8c4ef2aa71bfe0ae9afaf92a71f)為基礎，補上中英文導覽、實驗數據及可重跑的邊界測試。影片記錄當時的實機展示，公開版改為在本機產生 Wi-Fi 設定。
