# 4wd-car 최종 제출 보고서 (초안) : 2팀 굴노 (굴러라 노란바퀴)

> **초안** : `【채울 것】` 표시는 코드·로그로 알 수 없어 팀이 직접 채워야 하는 곳이다. 나머지는 저장소의 문서·코드·주행 기록에서 옮겼고, 출처를 링크로 달았다.
> 숫자 옆 근거 : **실측**(보드·트랙·측정기로 잼) / **시험**(PC 가짜 사진·빌드) / **모델**(계산·MATLAB·Simulink).
> 기본 차 코드 : **버전 E** [`motor_control_low_frequency.ino`](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino) (아래 줄 번호는 이 파일 기준).

<p align="center">
<img src="img/car_front.jpg" width="23%" alt="앞">
<img src="img/car_side.jpg" width="23%" alt="옆">
<img src="img/car_rear.jpg" width="23%" alt="뒤">
<img src="img/car_bt.jpg" width="23%" alt="HC-06 블루투스">
<br><sub>완성 차량 (2026-11-18) : 앞 · 옆 · 뒤 · HC-06 블루투스</sub>
</p>

## 제출 항목 ↔ 이 문서

| 제출 항목 (배점) | 장 |
|---|---|
| 요구사항 달성 및 시연 (1) | [1장](#1-요구사항-달성-및-시연) |
| 설계와 구현 설명 : 구성도·흐름도·코드 일치 (2) | [2장](#2-설계와-구현) (차 2-1\~2-4, ESP32-CAM 2-5\~2-7, 안드로이드 앱 2-8) |
| 테스트 및 분석 : 반복 수행, 실패 사례 분석 (3) | [3장](#3-테스트-및-분석) |
| 트러블슈팅 3건 이상 : 가설-확인-원인-해결, 전후 확인 (2) | [4장](#4-트러블슈팅-5건) |
| 계획 대비 관리 : 변경 사항, 위험 요소의 실제 결과·대응 (4) | [5장](#5-계획-대비-관리) |
| 완성도 증빙 (4) | [6장](#6-완성도-증빙) |
| 개인 담당업무 (2) | [7장](#7-개인-담당업무) |

---

## 1. 요구사항 달성 및 시연

| # | 요구사항 | 구현 (함수) | 결과 | 근거 |
|---|---|---|---|---|
| 1 | 모바일 앱으로 전·후진, 좌·우 조종 | 앱 3종 (안드로이드·아이폰·웹) + `driveManual()` | 달성 | 실측 (트랙) |
| 2 | 자동 / 수동 모드 전환 | `a` / `m` → `setMode()`, 자동 전환 때 0.5초 안전 정지 | 달성 | 실측 |
| 3 | 자동 모드 라인 주행 (PID 로 주행 안정성 개선) | `pidLine()` | 달성 : 트랙 통과 (C 11-09·11-16, E 11-16·11-23·**12-09 퍼즐 매트 미로 급곡선**, D 11-18). C 는 퍼즐 매트 이음새에 걸려 멈춤 → E 사용 | 실측 |
| 4 | 블루투스 명령을 파싱해 동작 | `serviceBT()` : 한 글자 명령 `g b l r q w s a m h` | 달성 | 실측 |
| 5 | 현재 모드 상태 유지, 제어 로직 분기 | `enum Mode` + `loop()` | 달성 | 코드 |
| 6 | 블루투스 명령 후 반응 300ms 이내 | `delay()` 없는 `loop()`, 블루투스를 가장 먼저 읽음 | 달성 : 명령 → 바퀴 약 15ms (코드 계산), 신호 → 차 반응 0.10\~0.54초 (주행 로그, ESP 확정 포함) | 코드 · 실측 |
| 추가 1 | 초음파로 장애물 판단 | `updateObstacle()` : 10cm 안이면 자동은 정지, 수동은 전진만 막음 | 달성 (log_0011 8cm 정지 → 치우면 재출발) | 실측 |
| 추가 2 | ESP32-CAM 으로 신호등·표지판 판단, 차량 제어 | ESP32 펌웨어 (HSV) + 차의 `x v n` | 달성 : 빨간불 정지, 노랑 서행, 초록불 출발, 정지 표지판 3초 | 실측 (11-18, 11-23) |
| 추가 3 | PWM 으로 DC 모터 구동 주파수 최적화 | Timer1 122.5Hz + 저주파에 맞춘 값 | 달성 : 트랙 통과, 출발 킥 255 → 130 | 실측 (11-16, 11-23, 12-05 신호 실측) |

요구사항마다 설명·코드·사진 : [`REQUIREMENTS.md`](REQUIREMENTS.md)

**시연 자료**

| 자료 | 내용 | 위치 |
|---|---|---|
| 주행 GIF (차가 찍은 장면) | 빨간불 정지 → 초록불 출발, 정지 표지판 3초, 노랑 서행, log_0011 전체 55.6초 | [11-16 보고서 0장·7장](REPORT_20261116.md#7-주행-시험-결과-2026-11-18-버전-d-sd-로그-실측) |
| SD 주행 기록 | log_0011 (55.6초), log_0012 (4분 26초), log_0013 (5분 15초) | [`drive_logs/`](https://github.com/CHOESEUNGJUN/4wd_car_project/tree/extra/esp32cam/docs/drive_logs/) |
| 화면 녹화 3개 (약 13분) | 웹 화면 HSV 영상 + 신호 테두리 색 | `진행 영상/` (저장소에는 안 올림) 【채울 것 : 제출용 링크】 |
| 트랙 주행 영상 (12-09, 버전 E) | ① 폰 앱 수동 조종 ② 미로 급곡선 탈출 → 바깥 루프 ③ 바깥 루프 흔들림 없이 (KP 40 / KD 28) | [README GIF 3개](../README.md) (빠르게 재생). 원본 3개 (62초·35초·5초) 는 `진행 영상/` (저장소에는 안 올림) |
| 실시간 시연 | | 【채울 것 : 시연 날짜·순서】 |

---

## 2. 설계와 구현

### 2-1. 시스템 구성도

```mermaid
flowchart TB
  APP["폰 앱 3종<br>안드로이드 (HC-06) · 아이폰·맥 (HM-10) · 웹"]
  CAM["ESP32-CAM (따로 5V)<br>신호등·표지판 HSV 판단"]
  BT["블루투스 모듈<br>HC-06 / HM-10"]
  UNO["Arduino UNO (버전 E)<br>loop() : 명령 → 장애물 → 자동 PID / 수동"]
  LS["라인센서 3개<br>A3 · A4 · A5"]
  US["초음파 HC-SR04<br>TRIG 13 · ECHO 12"]
  DRV["L298N 모터 드라이버"]
  M["TT 모터 4개"]
  BAT["충전지 6개 7.2V"]

  APP <-->|"명령 한 글자 g b l r q w s a m h ↓<br>↑ 상태 줄 0.2초마다"| BT
  CAM -->|"신호 x v n<br>0.2초마다"| BT
  BT <-->|"UART 9600bps<br>D3 · D4"| UNO
  LS --> UNO
  US --> UNO
  UNO -->|"PWM 122.5Hz : ENA 9 · ENB 10<br>방향 : IN 8 · 5 · 6 · 11"| DRV
  BAT --> DRV
  DRV --> M
```

| 블록 | 하는 일 | 설계 근거 |
|---|---|---|
| 앱 → 차 | 한 글자 명령, 누르는 동안 0.2초마다 반복, 0.6초마다 `h` (연결 신호) | 글자 1개 = 약 1ms (9600bps), 놓쳐도 다음 반복이 덮음. 규약 : [`PROTOCOL.md`](../PROTOCOL.md) |
| 차 → 앱 | 0.2초마다 상태 한 줄 (`ag,23,010,LINE` : 모드·동작·속도·센서·단계) | 앱 화면에 차 상태 표시 |
| 블루투스 ↔ UNO | SoftwareSerial D3·D4 | 0·1번 핀은 USB 업로드와 겹침 |
| 모터 | Timer1 삼각파, 분주 256 → 122.5Hz, 속도 핀 9·10 | 저속 힘 (4장 T1). Timer0(5·6번)은 `millis()` 시계라 못 바꿈 |
| ESP32-CAM | 신호만 보고 라인은 안 봄. 따로 5V | 라인은 라인센서 + PID 가 20ms 마다 더 빠름 (5-2 변경 2) |

배선 전체 : [README 2장](../README.md#2-배선) · 통신 자세히 : [11-16 보고서 6-1](REPORT_20261116.md#6-1-아두이노--스마트폰-통신-블루투스--uart)

### 2-2. 흐름도 : `loop()` (매 바퀴, `delay()` 없음)

```mermaid
flowchart TD
  S([loop 시작]) --> B["serviceBT() : 명령 읽기<br>a→자동, m→수동, 자동 중 조종 글자→수동<br>자동 중 5초 신호 없음→정지·수동"]
  B --> P{"60ms 지났나?"}
  P -- 예 --> O["updateObstacle() : 초음파 10cm"]
  P -- 아니오 --> H
  O --> H{"자동 전환 후<br>0.5초 안인가?"}
  H -- 예 --> HS[정지 HOLD] --> E([끝])
  H -- 아니오 --> M{"mode == AUTO ?"}
  M -- 예 --> OB{"장애물?"}
  OB -- 예 --> OS[정지 OBST<br>PID·타이머 비움] --> E
  OB -- 아니오 --> PID["pidLine()"] --> E
  M -- 아니오 --> L{"0.45초 명령 없음?"}
  L -- 예 --> ST[cmd = s 정지] --> DM
  L -- 아니오 --> BL{"장애물 + 전진 명령?"}
  BL -- 예 --> DS[정지] --> E
  BL -- 아니오 --> DM["driveManual(cmd)"] --> E
```

### 2-3. 흐름도 : `pidLine()` (20ms 마다)

```mermaid
flowchart TD
  S([pidLine]) --> T{"20ms 지났나?"}
  T -- 아니오 --> R([return])
  T -- 예 --> RD[센서 L C R 읽기]
  RD --> X{"1 1 1 ?"}
  X -- 예 --> XE{"0.5초 넘게?"}
  XE -- 예 --> END[정지 END] --> R
  XE -- 아니오 --> E0["e = 0 (교차선 직진)"]
  X -- 아니오 --> N{"0 0 0 ?"}
  N -- 예 --> LS{"놓친 시간"}
  LS -- "0.5초 안" --> LP["e = 마지막 쪽 × 3, PID 로 보정"]
  LS -- "그다음" --> LC["마지막 쪽 → 반대쪽 크게 돌며 찾기"]
  LS -- "다 지남" --> LO[정지 LOST] --> R
  N -- 아니오 --> LE["e = lineError() : −2 ~ +2"]
  E0 & LP & LE --> C{"오차 ±2 이상?<br>(끝 센서만)"}
  LC --> CO
  C -- 예 --> CO["코너 : 바깥 150 / 안쪽 −100<br>I·D 비움"] --> R
  C -- 아니오 --> U["u = KP·e + KI·∫e + D<br>왼 = BASE + u, 오른 = BASE − u"]
  U --> SH["driveManualLR() : 최소 힘 60, 출발 킥 130·0.06초"] --> R
```

### 2-4. 구성도·흐름도 ↔ 코드 대응

| 그림의 칸 | 코드 | 줄 (버전 E) | 설정값 |
|---|---|---|---|
| 명령 읽기 | `serviceBT()` | [268](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino#L268) | 상태 줄 200ms, `AUTO_LINK_MS` 5000 |
| 모드 전환·안전 정지 | `setMode()` | [321](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino#L321) | `SWITCH_HOLD_MS` 500 |
| 한 바퀴 분기 | `loop()` | [147](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino#L147) | `LINK_MS` 450 |
| 초음파 | `updateObstacle()` | [251](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino#L251) | `AVOID_MM` 100 |
| 센서 → 오차 | `lineError()` | [175](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino#L175) | |
| PID·코너·선 놓침 | `pidLine()` | [186](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino#L186) | KP 40, KI 0, KD 28, BASE 90, 코너 150 / −100 |
| 수동 조종 | `driveManual()` | [332](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino#L332) | 전진 80 |
| 최소 힘·킥 | `shapePwm()`, `driveManualLR()` | [352](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino#L352) | `MIN_PWM` 60, `KICK_PWM` 130, `KICK_MS` 60 |
| PWM 122.5Hz | `setup()` 의 Timer1 설정 | [117](../arduino/motor_control_low_frequency/motor_control_low_frequency.ino#L117) | 삼각파, 분주 256 |

버전 C·D·D 저주파와 비교한 줄 번호표 : [`CODE.md`](CODE.md) · PID 설계 : [`PID.md`](PID.md), [README 4장](../README.md#4-핵심-기술--pid-라인-추종)

### 2-5. 흐름도 : ESP32-CAM `loop()` (사진 한 장마다, 약 48ms)

펌웨어 : [`esp32cam_line.ino`](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino) (브랜치 `extra/esp32cam`). ①→②→③ 순서로 읽는다.

![ESP32-CAM loop() 흐름도 : ① 사진 받기·판단·화면 → ② 연결 신호·정지 표지판·보낼 글자 → ③ 차에 보내기·안전장치](img/esp_loop.png)

<sub>A, B 는 다음 칸으로 이어지는 연결 표시. 그림 원본 : [`diagrams/esp_loop.dot`](diagrams/esp_loop.dot) (Graphviz)</sub>

`loop()` 와 따로 도는 작업 :

| 작업 | 하는 일 |
|---|---|
| `btTask` | 남은 메모리 확인 → 블루투스 시작 → 와이파이 우선 → 끊기면 5초마다 다시 연결 |
| 웹 서버 | 웹 화면·설정, 웹소켓으로 받은 조종 글자 → 차 |
| `recTask` | 기록할 때만 SD 에 영상 + 로그 |

### 2-6. 흐름도 : `detectSignal()` (신호 판단)

<p align="center"><img src="img/esp_detect.png" width="70%" alt="detectSignal() 흐름도 : ① 색 세기·빨강 덩어리 모양 → ② 신호 고르기·확정"></p>

<sub>그림 원본 : [`diagrams/esp_detect.dot`](diagrams/esp_detect.dot) (Graphviz)</sub>

- 빨간불만 **2장**으로 확정 : 서는 쪽은 빨라야 안전. 초록·노랑·없음은 **3장** : 잘못 출발하지 않게.
- 색 판단 이유 (RGB → HSV) : 4장 T5. 표지판 가르기 실측 (표지판 채움 46\~73%·흰색 7\~29%, 빨간불 채움 91\~99%·흰색 0%) : [11-16 보고서 3장](REPORT_20261116.md#3-인지-속도와-색-판단).

### 2-7. ESP32 흐름도 ↔ 코드 대응

| 그림의 칸 | 코드 | 줄 | 설정값 |
|---|---|---|---|
| 켤 때 : 색 종류표 → 카메라 → 와이파이 → 웹 서버 → SD 확인 → 블루투스 작업 | `setup()` | [715](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L715) | |
| 색 종류표 만들기 (HSV) | `colorClass()`, `buildColorLut()` | [69](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L69) | 4096 칸 |
| 사진 받기 | `loop()` 의 `esp_camera_fb_get()` | [868](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L868) | `CW` 160, `CH` 120 |
| 색 세기 | `detectSignal()` | [776](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L776) · 칸 조회 [796](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L796) | |
| 빨강 덩어리 네모·채움·흰색 | 〃 | [827](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L827) | `SIG_MIN` 160, 점 3칸, 자르기 3% |
| 후보·확정 | 〃 | [858](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L858) | `SIGN_FILL_MAX` 80, `SIGN_WHITE_MIN` 4, 빨강 2장 / 나머지 3장 |
| 화면에 상태 | `pushStatus()` | [895](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L895) | 200ms 또는 신호 바뀔 때 |
| 차에 h | `btSend('h')` | [898](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L898) | 600ms |
| 정지 표지판 3초 | `loop()` | [905](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L905) | `STOP_WAIT_MS` 3000, `STOP_IGNORE_MS` 5000 |
| 보낼 글자 x v n | `loop()` | [907](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L907) · 보내기 [910](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L910) | 200ms 또는 글자 바뀔 때 |
| 메모리 안전장치 | `loop()` | [919](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L919) | `HEAP_MIN` 8000, 5초 |
| 블루투스 연결 | `btTask()` | [411](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L411) | 와이파이 우선, 재연결 5초 |
| SD 기록 | `recTask()` | [219](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/extra/esp32cam/esp32/esp32cam_line/esp32cam_line.ino#L219) | |

파트별 설명 전체 : [`REQUIREMENTS.md` 부록](REQUIREMENTS.md#부록-esp32-cam-펌웨어-코드-해설)

### 2-8. 흐름도 : 안드로이드 앱 (HC-06)

앱 : [`MainActivity.kt`](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt) (줄 번호는 main 브랜치 기준). 네 칸은 따로 움직인다 : ① 연결은 한 번, ② 는 버튼을 누를 때마다, ③ 은 0.2초마다, ④ 는 차에서 글자가 올 때마다.

![안드로이드 앱 흐름도 : ① 기기 찾기·연결, ② 버튼 누를 때, ③ 0.2초마다, ④ 차 상태 받기](img/app_android.png)

<sub>그림 원본 : [`diagrams/app_android.dot`](diagrams/app_android.dot) (Graphviz). 주고받는 글자 규약 : [`PROTOCOL.md`](../PROTOCOL.md)</sub>

- 차의 안전장치와 짝 : 누르는 동안 0.2초마다 같은 글자를 다시 보내므로, 차는 0.45초 명령이 없으면 스스로 선다 (버튼을 떼는 `s` 를 놓쳐도). 자동 모드에서는 0.6초마다 오는 `h` 가 5초 끊기면 선다.
- 앱도 차의 상태 줄이 5초 안 오면 "원격 제어 불가" 로 버튼을 막는다 (연결은 됐지만 차가 꺼진 경우).

| 그림의 칸 | 코드 | 줄 | 설정값 |
|---|---|---|---|
| 앱 시작, 0.2초 반복 시작 | `onCreate()` | [104](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L104) |  |
| 기기 찾기 (권한·블루투스 확인, 주변 기기) | `scan()` | [237](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L237) | 약 12초 |
| 목록 (HC- ★ 맨 위, 신호 센 순) | `showList()` | [263](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L263) |  |
| SPP 연결, 연결 직후 m | `connect()` | [290](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L290) | UUID 00001101 (SPP), 첫 m [308](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L308) |
| 방향 버튼 누름 | `key()` | [206](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L206) |  |
| 버튼 뗌 · 앱이 뒤로 감 → s 두 번 | `release()`, `onPause()` | [223](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L223) |  |
| 모드 버튼 (자동은 확인 창) | `modeBtn` | [124](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L124) | 안전 지연 표시 500ms |
| 0.2초마다 : 같은 글자 다시, 0.6초마다 h | `repeat` | [74](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L74) | 200ms, h 는 3번째마다 |
| 원격 제어 가능 판단 (배너·버튼) | `updateLink()` | [188](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L188) | `LINK_TIMEOUT_MS` 5000 |
| 한 글자 받기 | `onByte()` | [327](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L327) | 64자 넘으면 비움 |
| 상태 줄 해석·화면 표시 | `onLine()` | [343](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L343) | "ag,23,010,LINE,오차,보정" |
| 글자 보내기 | `send()` | [231](https://github.com/CHOESEUNGJUN/4wd_car_project/blob/main/apps/android/app/src/main/java/kr/ac/minicar/team2/MainActivity.kt#L231) |  |

---

## 3. 테스트 및 분석

### 3-1. 테스트 계획과 결과

> 【채울 것】 처음에 세운 테스트 계획이 있으면 "통과 기준" 칸을 그것으로 바꾼다. 아래는 실제로 한 시험을 기준으로 다시 정리한 것.

| ID | 시험 | 방법 | 통과 기준 | 반복 | 결과 | 근거 |
|---|---|---|---|---|---|---|
| S1 | 트랙 라인 주행 | 2팀 코스 (퍼즐 판 약 80cm, 테이프 1.9cm) 자동 주행 | 출발 → U 턴 → 안쪽 고리 → 합류 → 바깥 고리 완주 | 【채울 것 : N회 중 M회】 | 통과 (C 11-09·11-16, E 11-16·11-23·12-09, D 11-18) | 실측 |
| S2 | 모드 전환 | 수동 ↔ 자동, 자동 중 조종 글자 | 0.5초 정지 후 출발, 조종 글자에 바로 수동 | 【채울 것】 | 통과 | 실측 |
| S3 | 장애물 | 주행 중 앞에 물체 | 10cm 안 정지, 치우면 재출발 | log_0011 1회 + 【채울 것】 | 통과 (8cm 정지) | 실측 |
| S4 | 연결 끊김 | 수동 중 버튼 떼기, 자동 중 앱 끄기 | 수동 0.45초, 자동 5초 안에 정지 | 【채울 것】 | 통과 | 실측 |
| S5 | 반응 시간 300ms | 코드 경로 계산 + 주행 로그 | 명령 → 바퀴 300ms 이내 | 코드 전체 경로 | 약 15ms | 코드 |
| S6 | 빨간불 정지 | ESP32-CAM, 트랙 옆 신호 | 정지, 다른 신호까지 서 있음 | **11회** (log_0012 7 + log_0013 4) | 11/11, 반응 0.18\~0.54초 | 실측 |
| S7 | 초록불 출발 | 〃 | 출발 | **6회** (4 + 2) | 6/6, 0.11\~0.33초 | 실측 |
| S8 | 정지 표지판 | 〃 | 3초 정지 후 스스로 출발 | **5회** (log_0012) | 5/5, 0.10\~0.22초 | 실측 |
| S9 | 노랑 서행 | 노란 바퀴를 신호 대신 | 서지 않고 서행 | **15회** (log_0013) | 15/15 계속 주행 (서행 속도는 로그에 없음) | 실측 |
| S10 | 장시간 안정성 | 블루투스 + 와이파이 + 카메라 같이 | 재시작 없음 | 3회 (55.6초, 4분 26초, 5분 15초) | 재시작 0, 남은 메모리 10.9\~25.3KB | 실측 |
| S11 | PWM 신호 | Logic16 으로 Mega 10핀 동시 측정 | 듀티가 이론과 일치 | 122.5Hz 7주기, 976.6Hz 60주기 × 10채널 | ±0.0004%p, 켜진 시간 7.7\~7.9배 | 실측 ([12-05](REPORT_20261205.md)) |
| S12 | 색 판단 | PC 가짜 사진 17가지 (어두운·바랜 색) | 모두 맞힘 | 17가지 | HSV 17/17 (RGB 12/17) | 시험 |
| S14 | 급곡선·90도 코너 (12-09) | 퍼즐 매트 트랙 가운데 미로, 버전 E | 꺾지 않고 직진하지 않음 | 영상 3개 | 수정 전 직진해 벗어남 → 수정 후 미로 탈출 → 바깥 루프 | 실측 (영상) |
| S15 | 버전 C 퍼즐 매트 주행 | 고주파 976.6Hz 로 같은 트랙 | 이음새 요철을 넘어 주행 | 반복 | **실패** : 이음새에 걸려 멈춤, PID 가 동작할 수 없음 → 저주파 E 사용 | 실측 |
| S13 | 빨간불 / 표지판 가르기 | PC 가짜 사진 27가지 (`sh esp32/test/run.sh`) | 모두 통과 | 27가지 | 27/27 | 시험 |

### 3-2. 분석

- **라인 주행** : 센서 3개가 0/1 뿐이고 간격(4.9cm)이 테이프(1.9cm)보다 넓어서, 선이 센서 사이에 들어가면 `000` 이 된다. "PID 로 0.5초 보정 → 마지막 쪽 → 반대쪽" 순서로 찾게 해 트랙은 통과했지만, 구조적 한계는 남아 있다. 12-09 에는 급곡선·90도 코너에서 놓친 경우 (옆 센서나 모두 검정 다음) 0.5초 보정을 건너뛰고 바로 꺾게 해 미로를 빠져나왔다 (시뮬 : 간격 1.5cm 면 2바퀴에 선 놓침 2번, 4.9cm 면 수백 번).
- **반응 시간** : 명령 → 바퀴는 약 15ms 로 기준의 1/20. 신호 반응 0.1\~0.5초에는 ESP 확정(빨강 2장, 나머지 3장), 블루투스, 상태 줄 간격(0.2초)이 모두 들어 있다.
- **저주파 PWM** : 같은 값에서 듀티는 같고 한 번 켜지는 시간이 약 8배 길어(실측, 값 90 : 0.36ms 대 2.88ms), 코일 전류가 끝까지 차서(모델) 낮은 값으로도 출발한다.

### 3-3. 실패 사례 분석

| 실패 | 언제 | 원인 | 처리 |
|---|---|---|---|
| 모든 꺾기를 220 / −220 으로 → 선을 놓치면 한 바퀴씩 돎 | 11-09 | 미끄럼은 줄였지만 회전이 너무 셈 | 되돌림 |
| 안쪽 바퀴를 1/3 힘으로 뒤로 → 효과 없음 | 11-09 | 최소 힘 규칙(90) 때문에 1/3 이 실제로 −90 | 되돌림 |
| 시뮬에서 맞춘 값이 실제와 안 맞음 | 11-08\~09 | 바닥 마찰계수·센서 거리를 실측하지 않음 (마찰 0.5 와 0.2 에서 결과 정반대) | 값은 실차에서 정함 |
| 고주파 값을 저주파에 그대로 → 직선 흔들림 | 11-16 | 같은 값에서 힘이 1.5\~2.6배 (모델) | BASE 120 → 90, KP 51 → 30 |
| 빨간불 ↔ 정지 표지판이 잠깐 오감 | 11-18 log_0012 712\~713초 | 비스듬히 보면 흰색 비율이 4\~7% 경계 | 둘 다 "정지" 라 안전. 남은 한계 |
| 트랙 주변 초록 물건을 초록불로 봄 | 11-18 log_0012 685\~736초 | 색만 보고 모양은 안 봄 | 주행 영향 없음. 빨간불 대기 중이면 출발할 위험 → 한계로 기록 |
| 급곡선·90도 코너에서 직진해 벗어남 | 12-09 퍼즐 매트 미로 | 선을 놓치면 먼저 0.5초 앞으로 가며 보정 (완만한 곡선용), 모두 검정은 교차선으로 보고 직진 | 옆 센서나 모두 검정 다음에 놓치면 바로 꺾음 (`lostAtCorner`). 미로 탈출 (영상) |
| 버전 C 가 퍼즐 매트 이음새에서 멈춤 | 12-09 | 고주파 PWM 은 저속 힘이 부족해 요철을 못 넘음. 차가 서 있으면 센서 값이 안 바뀌어 PID 가 소용없음 | 저주파 E 사용 (T1). C 는 교안 배선용으로만 남김 |
| 블루투스 연결 중 웹 영상 1\~3초 멈춤 | 11-18 | 안테나 하나를 블루투스·와이파이가 나눠 씀 | 와이파이 우선으로 줄임. 남은 한계 |

---

## 4. 트러블슈팅 5건

> 【확인할 것】 "가설" 칸은 당시 기록에서 다시 쓴 것. 실제로 처음 의심한 것과 다르면 고친다. "확인" 이후는 기록된 사실만 적었다.

### T1. 작은 PWM 에서 차가 출발을 못 함 (모터)

| 단계 | 내용 |
|---|---|
| 현상 | 서 있는 차가 작은 값으로 출발을 못 하고, 킥 255 로 밀어야 툭 튀어나감. 저속에서 "이잉" 소리만 남 |
| 가설 | ① 모터·감속기 힘 부족 ② PWM 주파수(976.6Hz)에서 한 번 켜지는 시간이 너무 짧음 |
| 확인 | Simulink RL 모델 : 값 90 에서 976.6Hz 는 순간 전류 70%, 122.5Hz 는 100% (모델). 12-05 Logic16 : 같은 값에서 켜진 시간 0.36ms 대 2.88ms, 듀티는 같음 (실측) |
| 원인 | ② UNO 기본 PWM(Timer0, 976.6Hz)은 켜진 시간이 코일 전류가 차는 시간보다 짧아 매번 끝까지 차기 전에 끊김 |
| 해결 | Timer1 삼각파·분주 256 → 122.5Hz, 속도 핀 5·6 → 9·10 (배선 4개 맞바꿈). 값을 저주파에 맞춤 (BASE 90, KP 30, `MIN_PWM` 60) |
| 전후 | 출발 킥 **255·0.12초 → 130·0.06초**, 최소 힘 90 → 60, "이잉" 소리 사라짐, 트랙 통과 (11-16·11-23 실측) |

### T2. 코너에서 선을 놓치면 한쪽으로만 돌다 멈춤 (라인 추종)

| 단계 | 내용 |
|---|---|
| 현상 | 코너를 돈 뒤 센서가 `000` 이 되면 마지막으로 본 쪽으로 1.5초 돌고 멈춤 |
| 가설 | ① PID 값이 커서 지나침 ② 선이 센서 사이 틈에 들어가 어느 쪽인지 모름 |
| 확인 | 센서 간격 실측 4.9cm, 테이프 1.9cm → 틈이 테이프보다 넓음. 시뮬레이션에서 간격만 바꿔 보니 1.5cm 면 2바퀴에 놓침 2번, 4.9cm 면 수백 번 |
| 원인 | ② 코너에서 넘치면 선이 반대쪽 틈에 있는데, 예전 코드는 마지막 쪽으로만 찾음 |
| 해결 | 놓치자마자 돌지 않고 PID 로 0.5초 보정 → 마지막 쪽 0.5초 → 반대쪽 1초 → 정지 (`LOST_PID_MS`, `BACK_SEARCH_MS`). **12-09 추가** : 급곡선·90도 코너 (옆 센서나 모두 검정 다음) 에서 놓치면 0.5초 보정 없이 바로 꺾음 (`lostAtCorner`) |
| 전후 | 시뮬 2바퀴 **약 85초 → 35\~39초** (모델), 실제 트랙 완주 (11-09 실측). 12-09 퍼즐 매트 미로 급곡선에서 직진 → 탈출 (영상) |

### T3. ESP32-CAM 이 블루투스를 켜면 멈추거나 재시작 (메모리)

| 단계 | 내용 |
|---|---|
| 현상 | 카메라 + 와이파이 + 블루투스를 같이 켜면 화면이 끊기거나 재시작 |
| 가설 | ① 메모리가 새는 것(누수) ② 블루투스가 고정으로 쓰는 메모리가 큼 |
| 확인 | 남은 내부 메모리를 재 보니 시간이 지나도 줄지 않고(누수 아님), 블루투스를 켜면 약 60KB 를 써서 9\~20KB 만 남음 |
| 원인 | ② 미리 만든 Arduino 라이브러리는 블루투스·와이파이 메모리를 내부 RAM 에 둠 |
| 해결 | PlatformIO 로 라이브러리 다시 빌드 (블루투스·와이파이 메모리를 PSRAM 으로, 블루투스 오디오·GATT 빼기), 비트 표를 외부 메모리로 |
| 전후 | HC-06 연결 상태 남은 메모리 **9\~20KB → 33\~36KB**, 4분 26초·5분 15초 주행에서 재시작 0회 (실측) |

### T4. 신호를 보고 차가 반응하기까지 약 2초 (인지 속도)

| 단계 | 내용 |
|---|---|
| 현상 | 빨간불을 보여 줘도 약 2초 뒤에 멈춤 |
| 가설 | ① 블루투스 지연 ② ESP 한 바퀴(사진 받기 + 계산)가 느림 |
| 확인 | ESP 한 바퀴 166ms (초당 6장). 블루투스 글자 1개는 약 1ms. 단계별로 줄이며 측정 : 버퍼 2장 64ms, 마스크 비트 처리로 계산 35\~45 → 8\~9ms |
| 원인 | ② 큰 사진, 라인 인식 계산, 버퍼에 밀린 사진 |
| 해결 | 라인 인식 삭제 (신호만 봄), 160×120, 버퍼 2장, 빨강 2장 연속이면 확정 |
| 전후 | 한 바퀴 **166ms → 약 48ms**, 신호 반응 **약 2초 → 0.1\~0.15초** (ESP 안), 차 반응까지 0.10\~0.54초 (실측 log_0012·0013) |

### T5. 어둡거나 바랜 색을 놓침 (색 판단)

| 단계 | 내용 |
|---|---|
| 현상 | 어둡거나 바랜 빨강·초록을 신호로 못 봄 |
| 가설 | RGB 값 비교가 밝기 변화에 약함 |
| 확인 | PC 가짜 사진 17가지 (어두운·바랜 색) 시험 : RGB 비교는 12가지만 맞음 |
| 원인 | RGB 는 밝기가 바뀌면 세 값이 같이 바뀌어 기준선이 어긋남 |
| 해결 | **HSV** (색상·채도·밝기 분리) + 켤 때 4096 칸 색 종류표를 만들어 표만 봄 |
| 전후 | 가짜 사진 **12/17 → 17/17** (시험), 신호 세기 계산 9\~13ms → 약 7ms (실측), 트랙 신호 22/22 반응 (S6\~S8) |

나머지 16건 (서보 떨림, Timer1 덮어쓰기, 웹소켓 깨짐 등) : [11-16 보고서 7-1](REPORT_20261116.md#7-1-문제와-해결)

---

## 5. 계획 대비 관리

### 5-1. 일정 : 계획 vs 실제

| 기간 | 계획 | 실제 (커밋 기록) |
|---|---|---|
| 11-02 \~ 04 | 【채울 것】 | 블루투스 수동/자동 + 앱 3종 + 진단 스케치, 버전 A·B → 버전 C (PID, 코너 바깥·안쪽 힘 따로) |
| 11-08 \~ 09 | 【채울 것】 | 시뮬레이션·디버그 앱 CSV, **버전 C 실제 트랙 통과** (태그 `c-pid-done-20261109`, 릴리스 v1.0) |
| 11-11 \~ 13 | 【채울 것】 | 버전 D (C + ESP32-CAM) 시작, 저주파 시험판 |
| 11-16 | 【채울 것】 | **버전 C·E 트랙 통과**, HSV 색 판단, SD 기록 (릴리스 1.0.1) |
| 11-18 | 【채울 것】 | ESP 메모리 해결, **버전 D 트랙 시험 통과** (릴리스 ESP32 V1.0) |
| 11-19 \~ 25 | 【채울 것】 | PWM 원리·MATLAB·Simulink, 저주파 값 맞춤 (11-23), 노랑 시험, 문서 정리 (릴리스 1.1.0 최종) |
| 12-05 | 【채울 것】 | Logic16 PWM 실측 보고 |
| 12-07 | 【채울 것】 | 제출용 보고서 초안, ESP32·안드로이드 흐름도, 통신 프로토콜 v2.0 |
| 12-09 | 【채울 것】 | 퍼즐 매트 트랙 : **급곡선 수정**, PID 값 KP 40 / KD 28, 주행 영상 3개 (README GIF). 버전 C 는 이음새에 걸려 멈춤 확인 ([12-09 보고](REPORT_20261209.md)) |

### 5-2. 변경 사항

| # | 처음 | 바꾼 것 | 이유 | 결과 |
|---|---|---|---|---|
| 1 | 버전 A (직접 짠 주행) · B (공개 검은 선 코드) | 버전 C (PID) 하나로 | 0/1 센서로 매끄럽게 따라가려면 피드백 제어 필요 | 트랙 통과, A·B 삭제 |
| 2 | 카메라로 라인 인식·조향 (버전 D 처음 계획) | 카메라는 **신호등·표지판만** | 차가 빨라 카메라(초당 약 20장 + 무선 지연)로는 늦음. 라인센서 + PID 는 20ms 마다 | 반응 2초 → 0.1\~0.15초 (T4) |
| 3 | 고주파 PWM (976.6Hz, 버전 C) | 저주파 122.5Hz (버전 E), 핀 4개 맞바꿈 | 저속 출발·힘 (T1) | 킥 255 → 130, 더 부드러움 |
| 4 | 시뮬레이션으로 값 맞추기 | 실차에서 값 맞추기 | 마찰계수·센서 거리 미실측으로 시뮬이 실제와 안 맞음 | 값은 실차 기준 |
| 5 | Arduino IDE 로 ESP32 올리기 | PlatformIO 빌드 + 완성 `.bin` 배포 | 블루투스 메모리 설정을 쓰려면 라이브러리 재빌드 필요 (T3) | 재시작 0 |
| 6 | 색 판단 RGB | HSV + 색 종류표 | 어둡거나 바랜 색에 약함 (T5) | 17/17 |
| 7 | 저주파 PID 값 KP 30 / KD 25 (11-23) | KP 40 / KD 28 (12-09) | 퍼즐 매트 트랙에서 다시 맞춤 | 좌우 흔들림 없이 직선 (영상) |

### 5-3. 위험 요소 : 예상 → 실제 → 대응

| 위험 | 예상 | 실제 결과 | 대응 |
|---|---|---|---|
| 블루투스 끊김 | 끊기면 차가 계속 달림 | 버튼 `s` 를 놓쳐 가끔 안 멈춤 | 앱이 `s` 두 번, 수동 0.45초·자동 5초 무신호면 정지 (S4) |
| 센서 간격 4.9cm | 선을 놓침 | 코너 뒤 `000` 자주 발생 | 찾기 순서 변경 (T2). 센서 고정이라 구조적 한계는 남음 |
| 배터리 전압 | 충전 상태에 따라 회전량이 바뀜 | 새 배터리에서 코너를 너무 크게 돎 | 코너 220 → 180 → (저주파) 150, 대회 직전 충전 상태 맞춤 |
| Timer 변경 부작용 | `millis()`·블루투스·초음파가 틀어짐 | Timer0 을 바꾸면 시간이 4\~8배 틀어짐. 서보 라이브러리가 Timer1 인터럽트를 켜 PWM 을 덮음 | Timer0 은 그대로, Timer1 만 바꿈. `TIMSK1 = 0` |
| ESP32 메모리 | 기능을 다 켜면 부족 | 블루투스로 9\~20KB 만 남아 재시작 | PSRAM 으로 옮김 (T3) |
| 블루투스·와이파이 안테나 공유 | 영상·상태 지연 | 와이파이 약 5초 밀림, 영상 1\~3초 멈춤 | 와이파이 우선 → 약 0.25초. 영상 멈춤은 남은 한계 |
| 수업 지정 구성 (블루투스, 카메라 따로 전원) | 무선이라 지연·메모리 손해 | 위 두 문제가 여기서 생김 | 구성은 지키고 그 안에서 줄임. 직접 설계라면 UART 유선 + 공통 전원 ([11-16 8-1](REPORT_20261116.md#8-1-설계-메모)) |
| 안드로이드 앱 | 폰마다 동작이 다를 수 있음 | 실제 폰 시험 전 | 【채울 것 : 시험 결과】 |

---

## 6. 완성도 증빙

| 확인 | 위치 | 상태 |
|---|---|---|
| 요구사항 1\~6 + 추가 3 구현과 확인 | 1장, [`REQUIREMENTS.md`](REQUIREMENTS.md) | 9/9 달성 |
| 구성도·흐름도·코드 줄 대응 | 2장 (구성도 1, 흐름도 5 : 차 2, ESP32 2, 안드로이드 앱 1), [`CODE.md`](CODE.md) | 완료 |
| 반복 시험과 실패 분석 | 3장 | 트랙 반복 횟수 【채울 것】 |
| 트러블슈팅 3건 이상 | 4장 (5건) + 11-16 보고서 7-1 (21건) | 완료 |
| 계획 대비·위험 | 5장 | 계획 칸 【채울 것】 |
| 동작 | 주행 로그 3개, GIF, 화면 녹화 3개, 12-09 트랙 주행 영상 3개 ([README GIF 3개](../README.md)) | 완료 (원본 영상은 저장소 밖) |
| 코드 배포 | 릴리스 [v1.0](https://github.com/CHOESEUNGJUN/4wd_car_project/releases/tag/v1.0) (C) · [1.0.1](https://github.com/CHOESEUNGJUN/4wd_car_project/releases/tag/4wd-car-low-frequency-pwm-pid-control-car-v1.0.1) (E) · [1.1.0](https://github.com/CHOESEUNGJUN/4wd_car_project/releases/tag/4wd-car-low-frequency-pwm-pid-control-car-v1.1.0) · [**1.2.0 최신**](https://github.com/CHOESEUNGJUN/4wd_car_project/releases/tag/4wd-car-low-frequency-pwm-pid-control-car-v1.2.0) (12-09) · [ESP32 V1.0](https://github.com/CHOESEUNGJUN/4wd_car_project/releases/tag/4wd-car-esp32-car-control-v1.0) | 완료 |
| 문서 | README (한·영), PID, PWM, CODE, PROTOCOL, 보고서 11-09 · 11-16 · 12-05 | 완료 |

---

## 7. 개인 담당업무

> 【채울 것】 이름과 담당. 아래 업무 목록에서 나눠 적으면 된다.

| 이름 | 역할 | 담당 업무 | 결과물 |
|---|---|---|---|
| 【이름】 | 【팀장 등】 | 【】 | 【】 |
| 【이름】 | | 【】 | 【】 |
| 【이름】 | | 【】 | 【】 |
| 【이름】 | | 【】 | 【】 |

이 프로젝트의 업무 목록 (나눠 적을 때 참고) :

- 차 조립·배선 (L298N, 라인센서, 초음파·서보, 블루투스, 저주파 핀 맞바꿈)
- 차 코드 : PID 라인 추종 (버전 C), 저주파 PWM (버전 E), 안전장치
- 앱 : 안드로이드 (HC-06), 아이폰·맥 (HM-10), 웹
- 트랙 주행 시험·값 맞추기, 배터리 관리
- ESP32-CAM : 신호등·표지판 HSV 판단, 메모리·속도 개선, 웹 화면, SD 기록
- 분석 : 시뮬레이션, MATLAB·Simulink, Logic16 PWM 실측
- 문서 : README, 보고서, 요구사항표, 발표 자료
