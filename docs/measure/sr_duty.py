#!/usr/bin/env python3
# SPDX-License-Identifier: MIT · Copyright (c) 2026 4wd-car Team 2 "Gulno" (굴러라 노란바퀴) · see LICENSE, NOTICE.md
"""PulseView .sr 파일 -> 채널별 PWM 듀티 표 (엑셀용 CSV 2개).

사용: python3 sr_duty.py capture.sr
출력: capture_summary.csv (채널별 평균/표준편차/이론값), capture_periods.csv (주기마다 한 행)
"""
import configparser, csv, statistics, sys, zipfile
from array import array
from pathlib import Path

# arduino/mega_pwm_demo/mega_pwm_demo.ino 기준 이론 듀티(%). 삼각파 = 값/255, 톱니파 = (값+1)/256
VALS = [30, 60, 90, 120, 130]
EXPECTED = {i: v / 255 * 100 for i, v in enumerate(VALS)}
EXPECTED.update({i + 5: (v + 1) / 256 * 100 for i, v in enumerate(VALS)})
LABEL = {i: f"122.5Hz 삼각파 값{v}" for i, v in enumerate(VALS)}
LABEL.update({i + 5: f"976.6Hz 톱니파 값{v}" for i, v in enumerate(VALS)})

UNITS = {"ghz": 1e9, "mhz": 1e6, "khz": 1e3, "hz": 1}


def parse_rate(s):
    s = s.strip().lower().replace(" ", "")
    for u, k in UNITS.items():
        if s.endswith(u):
            return float(s[: -len(u)]) * k
    return float(s)


def read_sr(path):
    with zipfile.ZipFile(path) as z:
        meta = configparser.ConfigParser()
        meta.read_string(z.read("metadata").decode())
        dev = meta["device 1"]
        rate = parse_rate(dev["samplerate"])
        unit = int(dev["unitsize"])
        nch = int(dev["total probes"])
        cap = dev.get("capturefile", "logic-1")
        chunks = sorted((n for n in z.namelist() if n.startswith(cap + "-")),
                        key=lambda n: int(n.rsplit("-", 1)[1]))
        raw = b"".join(z.read(n) for n in chunks)
    code = {1: "B", 2: "H", 4: "I"}[unit]
    samples = array(code, raw)
    if sys.byteorder == "big":
        samples.byteswap()
    return rate, nch, samples


def changes(samples):
    """값이 바뀐 (샘플 번호, 값) 목록. 1M 샘플이라도 엣지는 수백 개뿐."""
    out, prev = [], None
    for i, s in enumerate(samples):
        if s != prev:
            out.append((i, s))
            prev = s
    return out


def periods(chg, ch):
    """채널 ch 의 (상승 위치, 켜진 샘플 수, 주기 샘플 수). 앞뒤 잘린 주기는 버림."""
    bit = 1 << ch
    rises, falls, prev = [], [], None
    for i, s in chg:
        v = bool(s & bit)
        if prev is not None and v != prev:
            (rises if v else falls).append(i)
        prev = v
    res = []
    for r0, r1 in zip(rises, rises[1:]):
        f = next((f for f in falls if r0 < f < r1), None)
        if f is not None:
            res.append((r0, f - r0, r1 - r0))
    return res


def analyze(path):
    rate, nch, samples = read_sr(path)
    chg = changes(samples)
    summary, rows = [], []
    for ch in range(nch):
        ps = periods(chg, ch)
        if not ps:
            continue
        duty = [h / p * 100 for _, h, p in ps]
        per_ms = [p / rate * 1e3 for _, _, p in ps]
        on_ms = [h / rate * 1e3 for _, h, _ in ps]
        exp = EXPECTED.get(ch)
        mean = statistics.fmean(duty)
        summary.append({
            "채널": f"CH{ch}", "설명": LABEL.get(ch, ""), "주기 수": len(ps),
            "평균 듀티(%)": round(mean, 5),
            "표준편차(%)": round(statistics.pstdev(duty), 5),
            "최소(%)": round(min(duty), 5), "최대(%)": round(max(duty), 5),
            "이론값(%)": round(exp, 5) if exp is not None else "",
            "오차(%p)": round(mean - exp, 5) if exp is not None else "",
            "평균 켜진 시간(ms)": round(statistics.fmean(on_ms), 5),
            "평균 주기(ms)": round(statistics.fmean(per_ms), 5),
            "주파수(Hz)": round(1e3 / statistics.fmean(per_ms), 3),
        })
        for k, (r, h, p) in enumerate(ps):
            rows.append({"채널": f"CH{ch}", "번호": k + 1,
                         "시작(ms)": round(r / rate * 1e3, 6),
                         "켜진 시간(ms)": round(h / rate * 1e3, 6),
                         "주기(ms)": round(p / rate * 1e3, 6),
                         "듀티(%)": round(h / p * 100, 5)})
    return rate, len(samples), summary, rows


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig : 엑셀 한글 깨짐 방지
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def demo():
    """자체 점검: 듀티 25%, 주기 8샘플 신호 (CH0) 를 정확히 재는지."""
    sig = [1, 1, 0, 0, 0, 0, 0, 0] * 5
    ps = periods(changes(sig), 0)
    # 0번 샘플의 상승은 캡처 시작이라 엣지로 안 셈 -> 완전한 주기 3개
    assert len(ps) == 3 and all(h == 2 and p == 8 for _, h, p in ps), ps
    assert parse_rate("16 MHz") == 16e6 and parse_rate("500 kHz") == 5e5
    print("demo ok")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        demo()
        sys.exit("사용: python3 sr_duty.py capture.sr")
    src = Path(sys.argv[1])
    rate, n, summary, rows = analyze(src)
    write_csv(src.with_name(src.stem + "_summary.csv"), summary)
    write_csv(src.with_name(src.stem + "_periods.csv"), rows)
    print(f"{src.name}: {rate/1e6:g} MHz, {n} 샘플 ({n/rate*1e3:.1f} ms)")
    for s in summary:
        print(f"{s['채널']:>4} {s['설명']:<20} n={s['주기 수']:>3}  평균 {s['평균 듀티(%)']:>9.5f}%  "
              f"표준편차 {s['표준편차(%)']:.5f}  이론 {s['이론값(%)']}  오차 {s['오차(%p)']}  {s['주파수(Hz)']} Hz")
