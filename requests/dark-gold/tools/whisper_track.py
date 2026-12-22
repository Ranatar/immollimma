#!/usr/bin/env python3
"""Шёпот — голос «ему»: python3 whisper_track.py папка_строк выход.wav

Тень шепчет само стихотворение. В волосах — много голосов сразу, вразнобой, слов почти не разобрать, волны те же,
что на экране. Лента собирает их в один и унимает. В ткани и перьях остаются вдохи и слоги, на паркет слоги
осыпаются. Под шагами шёпот подступает, и один раз, когда тень ушла в пол, говорит ясно: «мой настоящий след»."""
import glob
import os
import sys

import numpy as np
import soundfile as sf

SR, LEN = 44100, 86.0
N = int(SR * LEN)
rng = np.random.default_rng(1222)
src = {os.path.basename(f)[:-4]: sf.read(f)[0] for f in sorted(glob.glob(sys.argv[1] + "/*.wav"))}
out = np.zeros((N, 2))


def ss(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def put(y, t, gain, p0=0.0, p1=None, fade=0.03):
    """строка в своём месте, с движением по панораме p0 → p1"""
    y = y.copy()
    k = max(8, min(len(y) // 2, int(fade * SR)))
    y[:k] *= np.linspace(0, 1, k) ** 1.5
    y[-k:] *= np.linspace(1, 0, k) ** 1.5
    s = int(t * SR)
    if s < 0:
        y, s = y[-s:], 0
    y = y[:max(0, N - s)]
    p = np.linspace(p0, p0 if p1 is None else p1, len(y))
    out[s:s + len(y), 0] += y * gain * np.cos((p + 1) * np.pi / 4)
    out[s:s + len(y), 1] += y * gain * np.sin((p + 1) * np.pi / 4)


def line(name, take=None):
    return src[f"{name}{rng.integers(3) if take is None else take}"]


def syllable(lo=0.07, hi=0.2):
    y = src[rng.choice(list(src))]
    n = int(rng.uniform(lo, hi) * SR)
    i = rng.integers(0, max(1, len(y) - n))
    return y[i:i + n]


def crowd(t0, t1, voices, words, gain, back=0.35):
    """несколько голосов, каждый шепчет своё без остановки"""
    for v in range(voices):
        t = t0 + rng.uniform(0, 1.6) + 0.5 * v
        while t < t1:
            y = line(rng.choice(words))
            if rng.random() < back:
                y = y[::-1]
            p = rng.uniform(-0.95, 0.95)
            put(y, t, gain(t + len(y) / SR / 2) * rng.uniform(0.55, 1.1), p, np.clip(p + rng.uniform(-0.6, 0.6), -1, 1), 0.12)
            t += len(y) / SR + rng.uniform(-0.25, 0.5)


def wave(t):
    """волны волос, как на экране: 0,55 и 0,93 рад/с"""
    x = t - 86 if t > 72 else t
    ag = 0.45 + 0.55 * float(ss(5.5, 10.5, t)) * (t < 72)
    return ag * (0.35 + 0.65 * max(0.0, 0.5 + 0.35 * np.sin(0.55 * x + 0.4) + 0.3 * ag * np.sin(1.86 * x + 1.1)))


# волосы
hair = ["gold", "stir", "gold", "stir", "hand", "trace"]
put(line("gold", 1), 0.9, 0.50, -0.25, 0.1, 0.08)                            # первое слово — его, раньше титра
crowd(2.3, 11.6, 2, hair, lambda t: 0.72 * wave(t), 0.12)
crowd(5.8, 11.9, 2, hair, lambda t: 0.66 * wave(t) * float(ss(5.5, 9.5, t)), 0.2)
# лента: голоса сходятся к середине и попадают в одно слово
for k in range(5):
    d = [-0.62, 0.45, -0.28, 0.16, 0.0][k]
    put(line("stir", k % 3), 12.0 + 0.30 * k, 0.36 - 0.03 * k, d * 1.4, d * 0.5, 0.1)
    put(line("ribbon", (0, 2, 0, 2, 0)[k]), 14.35 + d * 0.35, 0.20 if k < 4 else 0.34, d, 0.0, 0.06)
# ткань: вдохи — строки задом наперёд
for t, name, g, p in ((22.9, "jacket", 0.26, -0.5), (25.7, "betray", 0.20, 0.3), (31.0, "feathers", 0.30, -0.6), (32.3, "feathers", 0.22, 0.6),
                      (33.4, "ribbon", 0.16, 0.0)):
    put(line(name)[::-1], t, g, p, -p, 0.3)
# перья: слоги взъерошены, потом приглажены
t = 27.6
while t < 34.0:
    ru = float(ss(27.5, 29.5, t) * (1 - ss(31.6, 34.0, t)))
    put(syllable(0.05, 0.13), t, 0.30 * ru, rng.uniform(-1, 1), None, 0.02)
    t += rng.uniform(0.06, 0.2) + 0.25 * (1 - ru)
# осыпание
t = 35.2
while t < 40.0:
    x = (t - 35.2) / 4.8
    put(syllable(0.05, 0.16), t, 0.55 * float(ss(0, 0.2, x) * (1 - ss(0.5, 1, x))) + 0.05, rng.uniform(-0.9, 0.9), None, 0.015)
    t += rng.uniform(0.04, 0.12) * (1 + 2.5 * abs(x - 0.35))
# паркет: шёпот подступает вместе с тенью
crowd(45.6, 55.2, 2, ["steps", "hand", "betray", "hand"], lambda t: 0.36 * float(ss(45, 51, t)) * (1 - 0.8 * float(ss(53.5, 55.5, t))), 0.25)
put(line("trace", 1), 56.45, 1.0, 0.0, 0.0)                               # единственная ясная строка
put(line("trace", 0), 56.62, 0.16, -0.8, -0.6)
put(line("trace", 2), 56.75, 0.14, 0.8, 0.6)
crowd(58.8, 63.5, 1, ["trace", "hand"], lambda t: 0.26 * (1 - float(ss(60, 63.5, t))), 0.5)
# напев теряет ноты — в дырах слышно, кто остался
for t, name, g, p in ((67.9, "hand", 0.22, -0.4), (70.0, "betray", 0.28, 0.35), (72.0, "trace", 0.24, -0.15)):
    put(line(name), t, g, p, 0.0, 0.1)
# петля
crowd(74.0, 80.6, 2, hair, lambda t: 0.72 * wave(t) * float(ss(72.5, 76, t)), 0.12)
put(line("gold", 0), 83.0, 0.34, 0.3, -0.25, 0.1)

sf.write(sys.argv[2], out.astype(np.float32), SR, subtype="FLOAT")
