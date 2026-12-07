# 4wd-car Team 2 Gulno communication protocol v2.0

> 한국어 : [PROTOCOL.md](PROTOCOL.md)

The letters, lines, addresses and timing rules exchanged between the car (Arduino), the control apps (Android / iPhone·Mac / web), the ESP32-CAM and the browser.
**Change this document first and get the team's agreement before changing any app, sketch or firmware** (section 7).

> All values are taken from the code (as of 2026-12-07). Car = version E [`motor_control_low_frequency.ino`](arduino/motor_control_low_frequency/motor_control_low_frequency.ino) · version C [`team2_bt_pid.ino`](arduino/team2_bt_pid/team2_bt_pid.ino) · version D (camera build, branch `extra/esp32cam`). Apps = [`apps/`](apps/). ESP32-CAM = [`esp32cam_line.ino`](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino) (branch `extra/esp32cam`).

## Contents

1. [Overview](#1-overview): links A, B, C
2. [Link A: phone app ↔ car](#2-link-a-phone-app--car)
3. [Link B: ESP32-CAM ↔ car](#3-link-b-esp32-cam--car-version-d)
4. [Link C: browser ↔ ESP32-CAM](#4-link-c-browser--esp32-cam-wi-fi)
5. [Timing and safety](#5-timing-and-safety)
6. [Other outputs: USB serial, SD logging](#6-other-outputs)
7. [Changing it · agreement · change log](#7-changing-it--agreement--change-log)

---

## 1. Overview

```
 [Android app]    ─ Bluetooth Classic SPP ─┐
 [iPhone·Mac app] ─ BLE (FFE0/FFE1) ───────┼─▶ [HC-06 / HM-10] ─ UART 9600 8N1 ─▶ [Arduino UNO car]
 [Web (Chrome)]   ─ Web Bluetooth / Serial ┘        (D3 ← module TXD, D4 → module RXD)
                                    link A

 [ESP32-CAM] ─ Bluetooth Classic SPP (ESP connects first) ─▶ [HC-06] ─▶ [car, version D]   link B
      ▲
      └─ Wi-Fi HTTP + WebSocket ─ [browser (phone·laptop)]                                link C
```

| Link | Ends | Physical | What is exchanged |
|---|---|---|---|
| **A** | phone app ↔ car | Bluetooth → module → UART 9600 | phone → car: one-letter commands. car → phone: a status line every 0.2 s |
| **B** | ESP32-CAM ↔ car (version D) | Bluetooth Classic SPP (HC-06) | ESP → car: signal letters `x v n` + control letters received on link C + `h`. car → ESP: the same status line |
| **C** | browser ↔ ESP32-CAM | Wi-Fi (hotspot), HTTP + WebSocket `/ws` | browser → ESP: control letters and settings. ESP → browser: status JSON, HSV video |

- The HC-06 accepts **only one device** at a time. With the camera build, the ESP32-CAM connects to the car instead of the phone app, and a person drives from the browser (link C). The ESP forwards the control letters to the car unchanged.
- The car does not tell links A and B apart. Both use the same letter table (2-2) and the same status line (2-3).

---

## 2. Link A: phone app ↔ car

### 2-1. Connection

| Item | Value |
|---|---|
| Module | HC-06 (Classic SPP: Android, Mac) / HM-10 (BLE: iPhone, Mac, web) |
| UART | 9600 bps, 8 data bits, no parity, 1 stop bit (8N1) |
| Arduino pins | SoftwareSerial: RX = **D3** (module TXD), TX = **D4** (module RXD). Pins 0·1 are not used because they are shared with USB |
| SPP | UUID `00001101-0000-1000-8000-00805F9B34FB`, retried once over an insecure RFCOMM socket if it fails (Android) |
| HM-10 | service `FFE0`, characteristic `FFE1` (write + notify) |
| PIN | 1234 (0000 if that fails) |
| Characters | ASCII |

### 2-2. App → car: one-letter commands (no line ending)

| Letter | Meaning | Car action (left, right wheels), version E | Version C |
|---|---|---|---|
| `g` | forward | 80, 80 | 100, 100 |
| `b` | backward | −80, −80 | −100, −100 |
| `l` | turn left (curve) | 60, 110 | 80, 100 |
| `r` | turn right (curve) | 110, 60 | 100, 80 |
| `q` | spin left in place | −140, 140 | −130, 130 |
| `w` | spin right in place | 140, −140 | 130, −130 |
| `s` | stop | 0, 0 | 0, 0 |
| `a` | **to auto mode** | stop → 0.5 s safety delay → line following | same |
| `m` | **to manual mode** | stops at once, ready to drive | same |
| `h` | link signal (heartbeat) | no action. Used only for the link check in auto mode (section 5) | same |
| `x` `v` `n` | traffic signal (link B, section 3) | **version D only** | ignored |

- A wheel value below the minimum power (`MIN_PWM`: E 60, C 90) is raised to the minimum, and a kick (E 130 for 0.06 s) is added at the moment the wheel starts or reverses.
- Letters not in the table (`\r` `\n`, old settings commands like `#P60`) are **discarded** (`strchr("gblrsqwamh", c)`).
- Receiving `g b l r q w s` in auto mode = **a person takes over** → the car switches to manual at once and follows that command.

### 2-3. Car → app: status line (every 0.2 s)

```
<mode><action>,<distance cm>,<sensors LCR>,<stage>,<error>,<correction>\r\n
e.g. ag,23,010,LINE,0,2
```

| Field | Value |
|---|---|
| mode | `a` auto, `m` manual |
| action | `g` forward, `b` backward, `l` `r` left·right, `q` `w` spin left·right, `s` stop, `o` stopped for an obstacle |
| distance | distance ahead in cm. `999` = no reading |
| sensors | line sensors left, center, right; `1` = black line |
| stage | table below |
| error | PID error −3 \~ +3 (±3 = line lost) |
| correction | PID correction u (integer) |

| Stage | Meaning | Versions |
|---|---|---|
| `MAN` | manual driving | C·D·E |
| `HOLD` | safety delay when switching to auto (0.5 s) | C·D·E |
| `LINE` | line following (PID) | C·D·E |
| `CORNER` | corner turn (only an end sensor sees the line) | C·D·E |
| `NOLINE` | line lost, searching | C·D·E |
| `LOST` | line not found (stopped) | C·D·E |
| `CROSS` / `END` | crossing line passed / end of line (stopped) | C·D·E |
| `OBST` | waiting for an obstacle | C·D·E |
| `RED` | stopped at a red light | D |

- Apps must read the line **even when the trailing fields are missing** (to stay compatible with the course's sample sketch, which sends only the first two fields).
- The mode and action on the app screen change **only from this line**; the app never guesses them.
- The receiver collects up to `\n` as one line, drops `\r`, and discards anything over **64 characters** (against cut-off lines and noise).

### 2-4. When the app sends

| When | What is sent |
|---|---|
| Right after connecting | `m` (sets manual. The screen follows the `m` the car sends back) |
| A direction button is pressed | that letter once, then the same letter **every 200 ms** while held |
| A direction button is released | `s` **twice** (the car can miss a letter while it is sending its status line) |
| The app goes to the background | same as releasing the button (`s` twice) |
| Always while connected | `h` **every 600 ms** |
| Mode button → manual | `m` at once |
| Mode button → auto | **confirm dialog** "Switch to auto mode?" → `a` only after [Switch] is tapped |

### 2-5. App screen rules (all three apps)

| State | Banner | Control and mode buttons |
|---|---|---|
| Not connected | red "Not connected · remote control unavailable" | disabled |
| Connected but no status line for more than **5 s** | red "Car not responding · remote control unavailable" | disabled, a held button counts as released |
| Bluetooth disconnected | red "Bluetooth disconnected · remote control unavailable" | disabled |
| 0.5 s after confirming auto / stage `HOLD` | orange "Switching to auto · 0.5 s safety delay" | enabled |
| Normal | none | enabled |

### 2-6. One exchange (example)

```mermaid
sequenceDiagram
  participant P as Phone app
  participant C as Car (UNO)
  P->>C: m (right after connecting)
  C-->>P: ms,999,010,MAN,0,0 (every 0.2 s)
  Note over P: Auto button → confirm dialog → Switch
  P->>C: a
  C-->>P: as,23,010,HOLD,0,0 (0.5 s stop)
  C-->>P: ag,23,010,LINE,0,0
  loop every 0.6 s
    P->>C: h
  end
  Note over P: ▲ pressed (person takes over)
  P->>C: g
  C-->>P: mg,23,010,MAN,0,0 (manual at once)
  P->>C: g (repeated every 0.2 s)
  Note over P: released
  P->>C: s
  P->>C: s
```

---

## 3. Link B: ESP32-CAM ↔ car (version D)

### 3-1. Connection

| Item | Value |
|---|---|
| Method | Bluetooth Classic SPP. **The ESP32 is the master** (connects first), the car's HC-06 is the slave |
| ESP Bluetooth name | `GULNO-CAM` (BLE off) |
| Peer | the HC-06 address found and chosen on the web page (saved on the ESP, reconnected at power-on) |
| PIN | `1234` |
| Reconnect | retries **every 5 s** after a disconnect |
| Antenna | shared with Wi-Fi → **Wi-Fi preferred** (`ESP_COEX_PREFER_WIFI`) |
| Memory | if less than 62 KB of internal memory is free, Bluetooth is not started and the page shows a notice |

### 3-2. ESP → car

| Letter | Meaning | When sent | Car (version D) |
|---|---|---|---|
| `x` | red light stop / stop sign for 3 s | while signal recognition is on and Bluetooth is connected: **every 0.2 s**, and **at once** when the letter changes | in auto, stops and waits in place (stage `RED`). **Does not time out** |
| `v` | yellow, slow down | same | base speed BASE → `SLOW_BASE` (version E: 90 → 70). Corner power unchanged. Back to normal if no `v` for **1 s** |
| `n` | green / no signal = normal | same. Turning recognition off sends `n` three times and stops (releases a red stop) | normal driving |
| `h` | link signal | every 0.6 s while a browser page is open | same as link A |
| `g b l r q w s a m` | control | forwarded unchanged from the browser (4-3) | same as link A |

- `x v n` do not change the mode. In auto mode the car keeps following the line with its line sensors and only obeys the signal.
- When a person sends `a` / `m`, the car resets the signal to `n` (if red is still visible, the ESP sends `x` again within 0.2 s).
- Stop sign: when the ESP first sees one it sends `x` for **3 s**, then `n`, and ignores stop signs for **5 s** after moving off (so the car does not stop again while passing the same sign).
- The car also counts `x v n` as a link signal, so with recognition on, closing the page does not stop auto driving after 5 s.

### 3-3. Car → ESP

The car sends the **same status line** as on link A (2-3). The ESP reads up to `\n`, keeps the latest line (removing `"` and `\`, up to 64 characters), and passes it to the browser in the `car` field of the status JSON (4-4).

### 3-4. Signal confirmation (inside the ESP)

| Signal | Confirmed when | Why |
|---|---|---|
| red light | the same result on **2** frames in a row | stopping must be quick to be safe |
| green · yellow · none · stop sign | **3** frames in a row | to avoid moving off by mistake |

How it decides (HSV, shape of the red blob): [submission report 2-6](docs/SUBMIT_REPORT.md#2-6-흐름도--detectsignal-신호-판단) (Korean).

---

## 4. Link C: browser ↔ ESP32-CAM (Wi-Fi)

### 4-1. Wi-Fi

| Situation | Behavior |
|---|---|
| First start, or the saved hotspot is not found | starts the setup Wi-Fi `GULNO-CAM-SETUP-xxxx` (4 digits of the chip ID) → connect to it and save the hotspot name and password |
| Connected to the hotspot | turns the setup Wi-Fi off (to save memory). Address `http://gulno-cam.local` or `I,ip,...` on the USB serial |

### 4-2. HTTP routes

| Route | Method | What it does | Response |
|---|---|---|---|
| `/` | GET | web page (Wi-Fi setup page in setup mode) | HTML |
| `/cam` | GET | web page | HTML |
| `/save` | POST | saves the hotspot name and password (setup mode only) | HTML / 403 |
| `/set?mir=0\|1` | GET | mirror left-right (saved) | `ok` |
| `/set?flip=0\|1` | GET | flip upside down (saved) | `ok` |
| `/set?rot=0\|90\|180\|270` | GET | rotate the image (saved) | `ok` |
| `/set?hsv=0\|1` | GET | HSV view (video painted with the color classes the ESP sees) | `ok` |
| `/set?sig=0\|1` | GET | signal recognition on·off (saved). Off sends `n` three times to the car | `ok` |
| `/set?rec=0\|1` | GET | SD recording on·off (number +1 each time it starts) | `ok` |
| `/bt?scan=1` | GET | scans for nearby Bluetooth devices (about 5 s, the car link drops meanwhile) | 204 |
| `/bt?a=<address>&n=<name>` | GET | connects to that device and saves it | 204 |
| `/bt?on=1` / `/bt?on=0` | GET | connect to / disconnect from the saved device | 204 |
| `/btlist` | GET | list of devices found | JSON `[{"n":"HC-06","a":"98:d3:..","r":-60}]` (name, address, signal strength) |
| `/stream` | GET | color video (MJPEG, `multipart/x-mixed-replace; boundary=f`). Up to **2** at once, 503 beyond that | continuous JPEG |
| `/ws` | WebSocket | control, status, HSV video (below) | |

### 4-3. WebSocket `/ws`: browser → ESP (text, one letter)

| Letter | Meaning |
|---|---|
| `h` | once right after connecting. The ESP registers this page (up to 2 pages; when full, the oldest slot is reused) |
| `k` | acknowledges one HSV frame. The next frame is sent only after it arrives (resent if none for more than 1 s) |
| `g b l r q w s a m` | control letters → forwarded unchanged to the car when Bluetooth is connected (link B). The browser repeats a held button every 200 ms |

- Anything that is not a single letter, any other letter, and anything in setup mode is discarded.

### 4-4. WebSocket `/ws`: ESP → browser

**① Status JSON (text)**: **every 0.2 s**, and at once when the signal changes.

```json
{"ip":"172.20.10.3","apn":"","apk":"","sf":94,"sw":0,"stop":0,"hsv":1,"rot":0,"mir":1,"flip":0,
 "sigm":1,"sig":1,"rc":2100,"gc":3,"yc":0,"smin":160,"fps":20.4,"bt":1,"btw":1,"scan":0,"btfail":0,
 "btn":"HC-06","car":"as,23,010,RED,0,0","sd":1,"rec":0,"recn":13,"recf":0}
```

| Field | Meaning |
|---|---|
| `ip` | ESP address |
| `apn` `apk` | setup Wi-Fi name and password (only while it is on) |
| `sig` | confirmed signal: `0` none, `1` red, `2` green, `3` yellow, `4` stop sign |
| `sigm` | signal recognition on |
| `rc` `gc` `yc` | red, green, yellow pixel counts in this frame (out of 160×120 = 19200) |
| `smin` | minimum pixel count to count as a signal (160) |
| `sf` `sw` | red blob fill %, white % in the middle (stop sign check) |
| `stop` | ms left to stay stopped for a stop sign |
| `fps` | frames judged per second |
| `hsv` `rot` `mir` `flip` | display settings |
| `bt` `btw` `scan` `btfail` `btn` | Bluetooth to the car: connected, trying to connect, scanning, could not start (low memory), device name |
| `car` | latest status line from the car (2-3) |
| `sd` `rec` `recn` `recf` | SD card present, recording, recording number, frames recorded |

**② HSV video (binary)**: one per camera frame while the HSV view is on and a page is open (waits for the browser's `k`).

```
[width 160][height 120][run][run]...      run, 1 byte = (color class << 5) | (length − 1)
```

| Bits | Value |
|---|---|
| top 3 bits: color class | `0` none (gray), `1` red, `2` green, `3` yellow, `4` white |
| bottom 5 bits: length − 1 | number of consecutive pixels of the same color, 1 \~ 32 |

- From the top left, left to right; a run continues across row ends. The ESP does not need to JPEG-compress it, so it is lighter than the color video.
- A frame whose runs exceed 5000 bytes (`RLE_MAX`, a very blotchy picture) is not sent.

### 4-5. Sending rules (ESP)

- Only `loop()` sends on the WebSocket (if two tasks wrote to the same connection at once, the data would be corrupted).
- **Non-blocking**: if a frame cannot be sent in full, the rest is kept per page and sent later. A page with a pending remainder gets no new frame. A page that makes no progress at all for **3 s** is dropped (the page reconnects by itself after 1 s).
- `TCP_NODELAY`: small frames are not held back to be batched (without it, every frame is delayed by 0.2 s).

---

## 5. Timing and safety

| Rule | Value | Who | Code |
|---|---|---|---|
| App repeat | 200 ms | apps, browser | |
| Link signal `h` | 600 ms | apps, ESP (page open) | |
| Status line | 200 ms | car | |
| Status JSON | 200 ms or on signal change | ESP | |
| Signal letters `x v n` | 200 ms or on change | ESP | |
| **Manual no-command stop** | no driving letter for 450 ms counts as `s` | car | `LINK_MS` |
| **Auto switch safety delay** | on `a`, always stop for 500 ms before moving off | car | `SWITCH_HOLD_MS` |
| **Manual switch** | `m`, or a control letter in auto → stop and switch **at once** | car | |
| **Auto link-loss stop** | no letter from the table (including `h`, `x v n`) for more than 5000 ms → stop and switch to manual | car | `AUTO_LINK_MS` |
| Yellow hold | back to normal if no `v` for 1000 ms | car (D) | `SIG_HOLD_MS` |
| **Remote control unavailable** | no status line for more than 5000 ms | all three apps | `LINK_TIMEOUT_MS` (Android) |
| Serial "link O/X" display | O if the last letter came within 1500 ms | car | `LINK_SHOW_MS` |
| ESP Bluetooth reconnect | every 5000 ms | ESP | |
| ESP memory guard | internal memory below 8 KB for 5 s → restarts itself | ESP | `HEAP_MIN` |

- **The car stops when Bluetooth drops**: after 0.45 s in manual, 5 s in auto. Stopping in auto switches to manual, so after reconnecting, auto must be selected again (with the confirm dialog) to move off.
- `h` is used only for the link check in auto mode. It is not used for the 0.45 s manual check (so that if the `s` on release is lost, `h` does not keep the car driving).
- **With a serial terminal app that does not send `h`, auto mode stops after 5 s.**
- An obstacle within 10 cm ahead in manual: only `g l r` are blocked; `b q w s` are allowed (so the car can back away).
- A red light `x` does not time out (the car stays stopped even if the ESP turns off). A person can release it with `a` / `m`.

---

## 6. Other outputs

### 6-1. Car USB serial (115200, for debugging)

One line every 0.2 s:

```
링크=O MAN  단계=MAN act=g cmd=g 라인=010 오차=0 보정=0 모터L=150 R=150 거리=230mm 장애물=X
```

(Korean labels: link, stage, line, error, correction, motor, distance, obstacle.) Received commands are printed separately as `수신: g` ("received"). The apps and the ESP do not use this output.

### 6-2. ESP32-CAM USB serial (9600)

| Line | Meaning |
|---|---|
| `I,ip,<address>,gulno-cam.local` | hotspot address (every 10 s) |
| `I,setup,<name>,<password>` / `I,fail,<hotspot>,<reason>` | setup mode / hotspot connection failed |
| `I,sd,0\|1` | SD card present |
| `I,wifi,ps,..,rssi,..,ch,..` | Wi-Fi power saving, strength, channel |
| `I,time,grab_ms,..,proc_ms,..,loop_ms,..` / `I,step_us,sig,..,copy,..,jpeg,..` | timing |
| `I,restart,low_heap` | restarting for low memory |
| `E,camera` | camera start failed (check the ribbon cable) |

### 6-3. SD logging (ESP32-CAM)

| File | Contents |
|---|---|
| `rec_NNNN.mjpeg` | video (the colors the ESP sees with the HSV view on, real color with it off) |
| `log_NNNN.csv` | one line every 0.1 s, UTF-8 |

```
ms,frame,fps,heap,sig_mode,sig,red,green,yellow,fill,white,stop_ms,bt,car
```

`frame` = video frames saved so far (to line up with the video), `sig` uses the same numbers as 4-4, `car` = the car's status line. Drive logs: [`drive_logs/`](https://github.com/CHOESEUNGJUN/4wd_car_project/tree/extra/esp32cam/docs/drive_logs/).

---

## 7. Changing it · agreement · change log

1. Edit this document first and bump the version. Record it in the change log below.
2. Get the team's agreement.
3. Change the car sketches (C, D, E), all three apps and the ESP32 firmware **together**. Never change only one side.
4. Add fields to the status line and JSON **only at the end** (so older apps can still read them).

**To agree on**

- [ ] Command letter tables (2-2, 3-2, 4-3)
- [ ] Status line format and stage names (2-3)
- [ ] Timing values (section 5)
- [ ] Switching to manual is immediate; switching to auto uses a confirm dialog + 500 ms
- [ ] When Bluetooth drops, the car stops in both manual and auto; auto stops and switches to manual

| Name | Role | Agreed | Date |
|---|---|---|---|
|  | car sketches |  |  |
|  | Android app |  |  |
|  | iPhone·Mac app |  |  |
|  | web |  |  |
|  | ESP32-CAM |  |  |

| Version | Date | Changes |
|---|---|---|
| v1.0 | 2026-11-04 | first version. 500 ms delay + confirm dialog only for switching to auto, immediate switch to manual, remote-control-unavailable banner |
| v1.1 | 2026-11-04 | stop on link loss in auto mode too (`AUTO_LINK_MS` 1500 ms, switches to manual after stopping) |
| v1.2 | 2026-11-18 | document matched to the car code: `LINK_MS` 450 ms, `AUTO_LINK_MS` 5000 ms |
| **v2.0** | 2026-12-07 | rewritten from the current code. **Added link B (ESP32-CAM ↔ car) and link C (browser ↔ ESP32-CAM)**: HTTP routes, WebSocket letters, status JSON, HSV video format, ESP serial, SD logging. Remote-control-unavailable check 1000 → **5000 ms** (the actual value in all three apps). Manual wheel values updated to versions E·C. Removed the obsolete version A·B stages (`DEAD` `SWAY` `CAL` `AV1~8`) and added `RED`. Removed the settings commands `#P` `#I` `#D` `#B` `#?` that the car no longer accepts (the current car discards them) |
