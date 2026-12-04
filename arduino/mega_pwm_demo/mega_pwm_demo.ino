// SPDX-License-Identifier: MIT · Copyright (c) 2026 4wd-car Team 2 "Gulno" (굴러라 노란바퀴) · see LICENSE, NOTICE.md
// Arduino Mega : 기본 976.6Hz vs 저주파 122.5Hz, analogWrite 30/60/90/120/130 동시 출력 (docs/PWM.md 재현)
//
// 저주파 122.5Hz = UNO Timer1 우리 차 : 삼각파 8비트, 분주 256 -> 16MHz / 256 / 510   (Timer1, Timer3)
// 기본   976.6Hz = UNO Timer0 교안   : 톱니파 8비트, 분주 64  -> 16MHz / 64  / 256   (Timer4, Timer5)
// 모든 타이머를 같은 순간에 출발시킨다.
//
// 프로브 연결 (GND 공통 필수)
//   값    저주파 122.5Hz (8.16ms)          기본 976.6Hz (1.024ms)
//   30    CH0 <- 11번 11.765% 0.96ms      CH5 <-  6번 12.109% 0.124ms
//   60    CH1 <- 12번 23.529% 1.92ms      CH6 <-  7번 23.828% 0.244ms
//   90    CH2 <-  5번 35.294% 2.88ms      CH7 <-  8번 35.547% 0.364ms
//   120   CH3 <-  2번 47.059% 3.84ms      CH8 <- 46번 47.266% 0.484ms
//   130   CH4 <-  3번 50.980% 4.16ms      CH9 <- 45번 51.172% 0.524ms
// (삼각파 듀티 = 값/255, 톱니파 듀티 = (값+1)/256)

const uint8_t VALS[] = {30, 60, 90, 120, 130};
const uint8_t LOW_PINS[]  = {11, 12, 5, 2, 3};    // Timer1 A,B + Timer3 A,B,C
const uint8_t HIGH_PINS[] = {6, 7, 8, 46, 45};    // Timer4 A,B,C + Timer5 A,B

void setup() {
  GTCCR = _BV(TSM) | _BV(PSRSYNC);   // 타이머 정지 (분주기 리셋 유지)

  TCCR1A = _BV(WGM10); TCCR1B = _BV(CS12);                          // 삼각파, 분주 256
  TCCR3A = _BV(WGM30); TCCR3B = _BV(CS32);
  TCCR4A = _BV(WGM40); TCCR4B = _BV(WGM42) | _BV(CS41) | _BV(CS40); // 8비트 톱니파, 분주 64
  TCCR5A = _BV(WGM50); TCCR5B = _BV(WGM52) | _BV(CS51) | _BV(CS50);

  for (uint8_t i = 0; i < 5; i++) {
    analogWrite(LOW_PINS[i], VALS[i]);
    analogWrite(HIGH_PINS[i], VALS[i]);
  }

  TCNT1 = 0; TCNT3 = 0; TCNT4 = 0; TCNT5 = 0;
  GTCCR = 0;                         // 동시에 출발
}

void loop() {}
