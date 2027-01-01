# Reproducing the controller tests

[English overview](../README.md) · [中文首頁](../README.zh-TW.md) · [實機重現](SETUP.md)

From the project root, run the following with Python 3.10+ (including Tkinter) and GCC with C17 support. A serial connection, ESP-IDF and the generated Wi-Fi headers are unnecessary for this command.

```sh
python tools/test_host.py
```

The [runner](../tools/test_host.py) discovers 22 Python tests and builds five C executables in a temporary directory. The final line should be `All host logic tests passed.`

| Scope | Inputs and checks |
| --- | --- |
| [GUI protocol](../gui/test_protocol.py) and [status](../gui/test_status.py) | Serial framing, command IDs, ADC range and threshold, Wi-Fi loss, stale USB data and recovery |
| [Recorded outcomes](../data/commands.csv) | Reconstruct the final gateway message for each of eight commands and check the GUI history against the recorded values |
| [A](../firmware/A_Lamp_Keys/tests/test.c), [B](../firmware/B_Sensor_Keys/tests/test.c), [C](../firmware/C_Gateway/tests/test.c) | Per-board command checks with host substitutes for hardware |
| [Integration](../tests/test.c) | 15 simulated commands with GPIO write counts, ADC sample counts, retry behavior and terminal states |
| [Deadlines](../tests/test_deadlines.c) | An isolated gateway instance per row and time offset below |

## Does a reply at the exact deadline count?

The gateway checks for expiration before it processes an otherwise valid reply. Each row keeps both peers online, changes only the time of the target reply and compares the resulting state with the expected one.

| Reply | Deadline (ms) | 1 ms early | Exactly due | 1 ms late |
| --- | ---: | --- | --- | --- |
| READY | 4200 | WAIT_DONE | READY_TIMEOUT | READY_TIMEOUT |
| DONE | 4250 | WAIT_RESULT | DONE_TIMEOUT | DONE_TIMEOUT |
| RESULT | 4300 | OK, ADC 2480 | RESULT_TIMEOUT | RESULT_TIMEOUT |

When READY times out, C has not submitted a SET. A late RESULT must leave the ADC field unknown. These additional assertions protect against a correct status string hiding an incorrect side effect.

The test uses a simulated monotonic clock with equal receive and processing times. It does not model Wi-Fi latency, task scheduling or a real ADC. The [bench CSV](../data/commands.csv) contains the eight actual command observations from the course report. The ADC column reflects the gateway's view. For example, #319 has NA even though the [local sensor trace](b-319.png) shows 1669.

## 中文說明

在專案根目錄執行上方指令，可一次跑完 22 項 Python 測試、三份單板 C 測試、15 筆模擬命令及九個逾時邊界案例。每個邊界案例都重新建立閘道狀態，保持 A 和 B 在線，並將回覆放在該階段期限前 1 ms、到期當刻、到期後 1 ms。

Python 測試用八筆實測摘要重建各筆最後一則 `STATE`，核對控制台記下的結果、燈態、ADC 與耗時。另以模擬的 B 板訊息測試 Wi-Fi 中斷、USB 旁聽逾時、量測未完成及讀值超出範圍。即使恢復收到心跳，也要等新的有效量測，才能重新顯示本地讀值。

三個提早送達的回覆都能推進流程，其餘六個都會逾時。測試也會核對 READY 逾時時未送 SET，以及 RESULT 逾時時閘道未採用讀值。實機八筆資料另見 [CSV](../data/commands.csv)，時間從電腦送出命令算到結案，與單一階段的兩秒期限不同。
