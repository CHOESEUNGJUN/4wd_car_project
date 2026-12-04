#!/usr/bin/env python3
# SPDX-License-Identifier: MIT · Copyright (c) 2026 4wd-car Team 2 "Gulno" (굴러라 노란바퀴) · see LICENSE, NOTICE.md
"""Logic16 실측 캡처(.sr) -> 보고서 그림 3종 + 코일 전류 예측 표. 설명 : docs/REPORT_20261205.md

사용: python3 docs/measure/measure_figures.py docs/measure/pwm112_977.sr
출력: docs/img/measure/measure_{waveform,duty,coil}{,.en}.png, docs/measure/<이름>_coil_model.csv

코일 전류는 '실측 PWM 파형'을 docs/matlab/pwm_power_simulink.m 과 같은 RL 모델에 넣은 예측이다 (측정 아님).
  켜짐 +V, 꺼짐 -V (L298N 다이오드), 0 아래로 안 감. L di/dt = u - R i. 바퀴가 서 있을 때 (역기전력 0).
"""
import csv, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from sr_duty import EXPECTED, VALS, analyze, changes, read_sr

V, R, L = 7.2, 5.0, 1.5e-3           # pwm_power_simulink.m 과 같은 예시값
TAU, IMAX = L / R, V / R
LOW, HIGH = range(0, 5), range(5, 10)  # CH0~4 = 122.5Hz 삼각파, CH5~9 = 976.6Hz 톱니파
PIN = [11, 12, 5, 2, 3, 6, 7, 8, 46, 45]
C_LOW, C_HIGH = "#1f6fd1", "#e0a100"   # PWM.md 그림과 같게 : 파랑 122.5Hz, 노랑 976.6Hz
OUT_IMG = Path(__file__).resolve().parent.parent / "img" / "measure"

TXT = {
    "ko": dict(
        font="AppleGothic", low="122.5Hz 삼각파 (버전 E)", high="976.6Hz 톱니파 (버전 C)",
        wave_t="실측 파형 : Arduino Mega → Saleae Logic16, 16MHz 샘플링",
        t_ms="시간 (ms)", val="analogWrite 값",
        duty_a="(a) 평균 듀티 : 실측 막대, 이론 점", duty="듀티 (%)", theory="이론",
        duty_b="(b) 실측 - 이론 (%p), 점선 = 샘플 1개 해상도 (±)", err="오차 (%p)",
        duty_c="(c) 한 번 켜지는 시간 (실측)", on="켜진 시간 (ms)",
        coil_t="실측 파형을 RL 모델에 넣은 코일 전류 예측 (7.2V · 5Ω · 1.5mH, 바퀴 정지)",
        coil_row="값 {v} : 평균 {a:.2f} A vs {b:.2f} A, 순간 {c:.0f}% vs {d:.0f}%", amp="전류 (A)"),
    "en": dict(
        font="DejaVu Sans", low="122.5 Hz triangle (version E)", high="976.6 Hz sawtooth (version C)",
        wave_t="Measured: Arduino Mega → Saleae Logic16, 16 MHz sampling",
        t_ms="time (ms)", val="analogWrite value",
        duty_a="(a) Mean duty: measured bars, theory dots", duty="duty (%)", theory="theory",
        duty_b="(b) measured − theory (%p), dashed = ±1-sample resolution", err="error (%p)",
        duty_c="(c) on-time per pulse (measured)", on="on-time (ms)",
        coil_t="Coil current predicted from the measured waveform (RL 7.2 V · 5 Ω · 1.5 mH, wheel stopped)",
        coil_row="value {v}: mean {a:.2f} A vs {b:.2f} A, peak {c:.0f}% vs {d:.0f}%", amp="current (A)"),
}


def edges(chg, ch):
    """채널 ch 의 (샘플 번호, 새 값) 목록. 첫 항목은 캡처 시작 상태."""
    bit, out, prev = 1 << ch, [], None
    for i, s in chg:
        v = bool(s & bit)
        if v != prev:
            out.append((i, v))
            prev = v
    return out


def coil(ed, n, rate, dt=0.5e-6):
    """RL 코일 전류를 엣지 사이마다 정확한 지수식으로 계산. (시간 s, 전류 A) 반환."""
    ts, cs, i0 = [], [], 0.0
    bounds = [e[0] for e in ed] + [n]
    for (start, on), stop in zip(ed, bounds[1:]):
        d = (stop - start) / rate
        t = np.arange(0, d, dt)
        tgt = IMAX if on else -IMAX
        i = tgt + (i0 - tgt) * np.exp(-t / TAU)
        if not on:
            i = np.maximum(i, 0.0)          # 다이오드 : 0 아래로 안 감
        ts.append(start / rate + t)
        cs.append(i)
        e = tgt + (i0 - tgt) * np.exp(-d / TAU)
        i0 = max(e, 0.0) if not on else e
    return np.concatenate(ts), np.concatenate(cs)


def mean_peak(t, i, ed, rate, skip=5e-3):
    """첫 skip 초(시작 과도)를 버리고, 상승 엣지 사이 정수 주기에서 평균·최대."""
    rises = [s / rate for s, v in ed[1:] if v and s / rate >= skip]
    m = (t >= rises[0]) & (t < rises[-1])
    return np.trapezoid(i[m], t[m]) / (rises[-1] - rises[0]), i[m].max()


def fig_waveform(chg, rate, tx, lang, t0=2.0, t1=20.0):
    fig, ax = plt.subplots(figsize=(11, 6.2))
    for row, ch in enumerate(range(10)):
        ed = edges(chg, ch)
        x = [s / rate * 1e3 for s, _ in ed] + [t1]
        y = [int(v) for _, v in ed] + [int(ed[-1][1])]
        base = 9 - row
        c = C_LOW if ch in LOW else C_HIGH
        ax.step(x, np.array(y) * 0.7 + base * 1.2, where="post", color=c, lw=1.2)
        ax.text(t0 - 0.15, base * 1.2 + 0.3, f"CH{ch}  pin {PIN[ch]}  {VALS[ch % 5]}",
                ha="right", va="center", fontsize=9)
    ax.set_xlim(t0, t1)
    ax.set_yticks([])
    for s in ("left", "right", "top"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel(tx["t_ms"])
    ax.set_title(tx["wave_t"], fontsize=11)
    ax.plot([], [], color=C_LOW, label=tx["low"])
    ax.plot([], [], color=C_HIGH, label=tx["high"])
    ax.legend(loc="upper right", bbox_to_anchor=(1, -0.08), ncol=2, frameon=False, fontsize=9)
    return fig


def fig_duty(summary, rate, tx):
    by = {int(s["채널"][2:]): s for s in summary}
    x = np.arange(5)
    w = 0.38
    fig, axs = plt.subplots(1, 3, figsize=(13, 4))
    for grp, off, c, lab in ((LOW, -w / 2, C_LOW, tx["low"]), (HIGH, w / 2, C_HIGH, tx["high"])):
        duty = [by[ch]["평균 듀티(%)"] for ch in grp]
        th = [EXPECTED[ch] for ch in grp]
        err = [by[ch]["오차(%p)"] for ch in grp]
        on = [by[ch]["평균 켜진 시간(ms)"] for ch in grp]
        axs[0].bar(x + off, duty, w, color=c, label=lab)
        axs[0].scatter(x + off, th, color="k", s=12, zorder=3, label=tx["theory"] if off > 0 else None)
        axs[1].bar(x + off, err, w, color=c)
        res = 1 / (by[grp[0]]["평균 주기(ms)"] * 1e-3 * rate) * 100   # 샘플 1개 = 주기의 몇 %
        for y in (-res, res):
            axs[1].axhline(y, color=c, lw=0.8, ls="--")
        axs[2].bar(x + off, on, w, color=c)
        for xi, o in zip(x + off, on):
            axs[2].text(xi, o, f"{o:.3f}", ha="center", va="bottom", fontsize=7)
    for ax, t, yl in zip(axs, ("duty_a", "duty_b", "duty_c"), ("duty", "err", "on")):
        ax.set_xticks(x, VALS)
        ax.set_xlabel(tx["val"])
        ax.set_ylabel(tx[yl])
        ax.set_title(tx[t], fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
    axs[1].axhline(0, color="k", lw=0.6)
    axs[0].legend(fontsize=8, frameon=False)
    fig.tight_layout()
    return fig


def fig_coil(cur, tx, t0=5.0, t1=22.0):
    fig, axs = plt.subplots(5, 1, figsize=(11, 9), sharex=True)
    for k, ax in enumerate(axs):
        lo, hi = cur[k], cur[k + 5]
        for (t, i, *_), c in ((hi, C_HIGH), (lo, C_LOW)):
            m = (t * 1e3 >= t0) & (t * 1e3 <= t1)
            ax.plot(t[m] * 1e3, i[m], color=c, lw=1)
        ax.set_ylim(0, IMAX * 1.08)
        ax.set_ylabel(tx["amp"], fontsize=8)
        ax.set_title(tx["coil_row"].format(v=VALS[k], a=hi[2], b=lo[2], c=hi[3] / IMAX * 100,
                                           d=lo[3] / IMAX * 100), fontsize=9, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
    axs[-1].set_xlabel(tx["t_ms"])
    fig.suptitle(tx["coil_t"], fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.legend(handles=[plt.Line2D([], [], color=C_HIGH, label=tx["high"]),
                        plt.Line2D([], [], color=C_LOW, label=tx["low"])],
               loc="upper center", bbox_to_anchor=(0.5, 0.965), ncol=2, frameon=False, fontsize=9)
    return fig


def main(src):
    src = Path(src)
    rate, nch, samples = read_sr(src)
    chg = changes(samples)
    _, _, summary, _ = analyze(src)

    cur = {}
    for ch in range(10):
        ed = edges(chg, ch)
        t, i = coil(ed, len(samples), rate)
        cur[ch] = (t, i, *mean_peak(t, i, ed, rate))

    rows = []
    for k, v in enumerate(VALS):
        hi, lo = cur[k + 5], cur[k]
        rows.append({"analogWrite": v,
                     "976.6Hz 평균(A)": round(hi[2], 3), "976.6Hz 순간(A)": round(hi[3], 3),
                     "976.6Hz 순간(%)": round(hi[3] / IMAX * 100, 1),
                     "122.5Hz 평균(A)": round(lo[2], 3), "122.5Hz 순간(A)": round(lo[3], 3),
                     "122.5Hz 순간(%)": round(lo[3] / IMAX * 100, 1),
                     "평균 비 (122.5/976.6)": round(lo[2] / hi[2], 2)})
    out = src.with_name(src.stem + "_coil_model.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)

    OUT_IMG.mkdir(parents=True, exist_ok=True)
    for lang, tx in TXT.items():
        plt.rcParams.update({"font.family": tx["font"], "axes.unicode_minus": False})
        sfx = "" if lang == "ko" else ".en"
        for name, fig in (("waveform", fig_waveform(chg, rate, tx, lang)),
                          ("duty", fig_duty(summary, rate, tx)),
                          ("coil", fig_coil(cur, tx))):
            fig.savefig(OUT_IMG / f"measure_{name}{sfx}.png", dpi=150, bbox_inches="tight")
            plt.close(fig)
    print("saved", OUT_IMG)


def demo():
    """자체 점검 : 계속 켜짐이면 V/R 로 수렴, 지수식이 오일러 적분(L di/dt = u - R i, i >= 0)과 같은지."""
    rate, n = 1e6, 20000
    t, i = coil([(0, True)], n, rate)
    assert abs(i[-1] - IMAX) < 1e-6
    ed = [(0, False)] + [(k * 1000 + o, o == 0) for k in range(1, 20) for o in (0, 300)]  # 1kHz, 30%
    t, i = coil(ed, n, rate)
    a, p = mean_peak(t, i, ed, rate, skip=2e-3)
    dt, x, xs = 1e-8, 0.0, []
    on = np.zeros(n, bool)
    for s, v in ed:
        on[s:] = v
    for k in range(n):                       # 1µs 칸마다 100 걸음
        u = V if on[k] else -V
        for _ in range(100):
            x = max(x + (u - R * x) / L * dt, 0.0)
        xs.append(x)
    xs = np.array(xs)
    m = slice(2000, 19000)                   # 2ms ~ 19ms (정수 주기)
    assert abs(xs[m].mean() - a) < 0.01 * a and abs(xs[m].max() - p) < 0.01 * p, (a, xs[m].mean(), p, xs[m].max())
    print("demo ok", round(a, 4), round(p, 4))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        demo()
        sys.exit("사용: python3 docs/measure/measure_figures.py docs/measure/<캡처>.sr")
    main(sys.argv[1])
