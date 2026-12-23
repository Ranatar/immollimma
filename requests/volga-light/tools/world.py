#!/usr/bin/env python3
"""Мир — нойз: ветер, скрип снега, поющий лёд, стекло. python3 world.py папка → wind, snow, ice, glass .wav

Близорукость слышна тоже: мир приглушён сверху, пока луч не заглянет в лицо (88,9–92,2 с) — тогда всё ясно.
«Масса покоя» (98,4–105,6 с): мир останавливается, и вместе с ним его звук."""
import sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, lfilter

SR, LEN = 48000, 124.0
N = int(SR * LEN)
t = np.arange(N) / SR
rng = np.random.default_rng(480)
out = sys.argv[1]


def ss(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def win(a, b, c, d, x=t):
    return ss(a, b, x) * (1 - ss(c, d, x))


def key(*k):
    x, y = zip(*k)
    return np.interp(t, x, y)


def slow(rate, seed):
    r = np.random.default_rng(seed)
    k = r.random(int(LEN * rate) + 4)
    i = np.minimum((t * rate).astype(int), len(k) - 2)
    f = t * rate - i
    f = f * f * (3 - 2 * f)
    return k[i] * (1 - f) + k[i + 1] * f


def band(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)


def low(x, f, o=2):
    return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)


def unit(x):
    return x / (np.sqrt((x ** 2).mean()) + 1e-12)


def swept(x, freq, q):
    """резонанс с блуждающей частотой (фильтр состояний, блоками по 64 отсчёта)"""
    y = np.zeros_like(x)
    lo = bd = 0.0
    B = 64
    from math import sin, pi
    for i in range(0, len(x), B):
        f = 2 * sin(pi * min(freq[i], SR / 7) / SR)
        d = 1.0 / q
        # двухполюсный резонатор в форме lfilter с сохранением состояния
        a = np.array([1.0, -(2 - f * d - f * f), 1 - f * d])
        zi = np.array([lo, bd])
        y[i:i + B], z = lfilter([f * d, -f * d], a, x[i:i + B], zi=zi)
        lo, bd = z
    return y


still = 1 - win(98.25, 98.5, 105.45, 105.75)          # мир замер
clear = win(88.9, 89.8, 91.3, 92.3)                   # луч заглянул в лицо
near = key((0, 1), (10.4, 1), (10.5, .8), (21.5, .7), (21.7, .28), (29.9, .28), (30.1, 1), (41, .8), (46, .5), (58.4, .45), (58.6, .22),
           (64, .22), (64.3, .3), (70, .3), (70.4, .55), (78, .6), (78.2, 1.05), (84.5, .9), (98, .75), (105.6, .5), (113, .4), (120, 1), (124, 1))


def master(x, hi_blur=1800, hi_clear=9000):
    """близорукий слух: сверху приглушено, на миг ясно"""
    dull, sharp = low(x, hi_blur), low(x, hi_clear)
    return dull * (1 - clear) + sharp * clear


# ───────── ветер: не шипение, а гул и свист в щелях — узкие блуждающие резонансы
wind = np.zeros((N, 2))
for c in range(2):
    w = rng.standard_normal(N)
    pink = unit(lfilter([0.049922, -0.095993, 0.050612, -0.004408], [1, -2.494956, 2.017265, -0.522189], w))
    gust = 0.25 + 0.75 * (0.6 * slow(0.21, 5) + 0.4 * slow(0.55, 6 + c)) ** 1.6
    body = unit(band(pink, 60, 300)) * 0.55
    v = np.zeros(N)
    for j, (f0, q, g) in enumerate(((210, 9, .55), (340, 14, .55), (520, 20, .42), (790, 26, .20))):
        fr = f0 * 2 ** (0.75 * (slow(0.17 + 0.05 * j, 20 + j) - 0.5) + 0.35 * (gust - 0.5) + 0.02 * c)
        v += g * unit(swept(pink, fr, q)) * (0.2 + slow(0.35, 40 + 3 * j + c)) ** 1.5
    wind[:, c] = master((body * 0.5 + v) * gust) * near * still
wind *= 0.05 * (1 - ss(122.3, 123.9, t))[:, None] * ss(0, 1.6, t)[:, None]


def put(buf, y, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    y = y[: max(0, N - i)]
    a = (pan + 1) * np.pi / 4
    buf[i:i + len(y), 0] += y * gain * np.cos(a)
    buf[i:i + len(y), 1] += y * gain * np.sin(a)


def creak(dur, hard, seed):
    """сухой снег на морозе: зёрна лопаются одно за другим, частота срывов ползёт — отсюда скрип, а не шорох"""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    x = np.zeros(n + SR // 5)
    u, rate0 = 0.0, r.uniform(190, 260)
    while u < dur:
        k = u / dur
        env = np.sin(np.pi * min(1, k * 1.15)) ** 0.7 * (1 - 0.35 * k)
        x[int(u * SR)] += env * r.uniform(0.45, 1.0) * r.choice([-1, 1], p=[0.25, 0.75])
        u += (1 / (rate0 * (1 + 0.85 * np.sin(np.pi * k) + 0.15 * r.standard_normal()))) * (1 + 0.22 * abs(r.standard_normal()))
    y = np.zeros_like(x)
    for f, bw, g in ((620, 160, .8), (1180, 190, 1.0), (1950, 320, .75), (3100, 700, .35)):
        f *= r.uniform(0.92, 1.08)
        R = np.exp(-np.pi * bw / SR)
        y += g * unit(lfilter([1 - R], [1, -2 * R * np.cos(2 * np.pi * f / SR), R * R], x))
    crumble = np.zeros_like(x)
    m = r.integers(0, n, int(60 * dur * 10))
    crumble[m] = r.standard_normal(len(m)) * r.random(len(m)) ** 3
    thump = np.sin(2 * np.pi * 74 * np.arange(len(x)) / SR) * np.exp(-np.arange(len(x)) / SR / 0.035) * hard
    y = 0.75 * unit(y) + 0.35 * unit(band(crumble, 900, 5200)) * (np.arange(len(x)) < n)
    y *= np.minimum(1, np.arange(len(x)) / (0.012 * SR)) * np.exp(-np.maximum(0, np.arange(len(x)) / SR - dur) / 0.02)
    return y * 0.1 + thump * 0.25


# ───────── снег: каждая варежка и каждое колено — по кадрам
snow = np.zeros((N, 2))
T = 2.6
for s, off in ((1, 0.0), (-1, 0.5)):
    for k in range(0, 12):
        hit = (k + off + 0.40) * T
        if 10.5 < hit < 21.4:
            put(snow, creak(rng.uniform(.26, .36), 1.0, int(k * 7 + s + 90)), hit - 0.06, 0.95, 0.34 * s)
            put(snow, creak(rng.uniform(.16, .24), 0.7, int(k * 7 + s + 300)), hit + 0.62, 0.55, -0.22 * s)
# он переминается: забрасывает, упирается; пиджак под рукой; рассказчик придвинулся
for at, d, g, p in ((3.0, .3, .22, 0), (4.35, .35, .4, .05), (5.7, .5, .5, .1), (6.6, .35, .35, 0), (7.9, .4, .4, .1), (9.4, .4, .35, 0),
                    (12.2, .3, .16, 0), (15.1, .35, .18, 0), (18.7, .35, .22, 0), (70.9, .45, .55, .4), (71.7, .2, .3, .5), (78.6, .4, .3, 0),
                    (105.9, .3, .25, 0), (113.0, .3, .3, 0), (115.4, .28, .5, -.2), (116.3, .28, .46, .2), (117.25, .3, .40, -.2), (118.25, .3, .34, .2), (119.3, .3, .27, -.2), (120.4, .3, .20, .2)):
    put(snow, creak(d, 0.7, int(at * 100)), at, g, p)


# ───────── лёд: трещит глухо, стонет низко. Свиста «пиу» нет нарочно: физически он верен (высокие частоты во льду бегут быстрее),
# но ровно так же — ударом по натянутому тросу — сделан звук бластера, и слышен именно бластер.
def crack(seed, far=0.5):
    """трещина бежит: несколько глухих щелчков подряд, всё реже и тише"""
    r = np.random.default_rng(seed)
    y = np.zeros(int(SR * 1.6))
    u, g = 0.0, 1.0
    for _ in range(int(r.integers(4, 8))):
        n = int(SR * 0.16)
        q = np.arange(n) / SR
        tick = band(r.standard_normal(n), 180, 1500 - 800 * far) * np.exp(-q / r.uniform(.010, .028)) * np.minimum(1, q / .0015)
        tick = tick / (np.abs(tick).max() + 1e-9) + 0.5 * np.sin(2 * np.pi * r.uniform(85, 140) * q) * np.exp(-q / .035)
        a = int(u * SR)
        y[a:a + n] += tick[: len(y) - a] * g
        u += r.uniform(.04, .11) * (1 + 1.6 * u)
        g *= r.uniform(.55, .85)
    return y


def groan(seed, dur, f0, rise):
    """стон: лёд трётся о лёд, низкий тон медленно ползёт и срывается"""
    r = np.random.default_rng(seed)
    n = int(SR * dur)
    x = np.arange(n) / n
    k = np.interp(x, np.linspace(0, 1, 9), r.random(9) - .5)
    ph = 2 * np.pi * np.cumsum(f0 * 2 ** ((rise * x + .5 * k) / 12)) / SR
    rough = 0.65 + 0.35 * unit(low(r.standard_normal(n), 14))
    y = sum(np.sin(m * ph + r.uniform(0, 6)) * w for m, w in ((1, 1), (2, .45), (3, .22), (4.03, .10), (5.02, .05)))
    y = y * np.clip(rough, 0, 1.6) + 0.35 * unit(band(r.standard_normal(n), f0 * 1.5, f0 * 5))
    return low(y, 750) * np.sin(np.pi * x) ** 1.4 * 0.35


def boom(seed, f=52):
    r = np.random.default_rng(seed)
    q = np.arange(int(SR * 2.6)) / SR
    return (np.sin(2 * np.pi * (f * q + 9 * np.exp(-q * 9))) * np.exp(-q * 1.9) * np.minimum(1, q / .008)
            + 0.3 * low(r.standard_normal(len(q)), 160) * np.exp(-q * 5)) * 0.8 * np.minimum(1, (2.6 - q) / .5)


ice = np.zeros((N, 2))
for at, g, p, b in ((1.7, .40, -.7, .4), (8.4, .45, -.4, .7), (17.6, .30, -.8, 0), (30.7, .35, -.7, .7), (70.7, .25, -.7, 0), (78.2, .50, -.5, .8),
                    (86.3, .30, -.6, 0), (89.4, .50, .4, 0), (91.0, .40, -.5, 0), (98.3, .55, 0, .4), (114.9, .32, -.5, .5), (120.6, .35, .3, .5)):
    y = crack(int(at * 10), 0.1 if 88.9 < at < 92.3 else 0.6)
    put(ice, y, at, g * 0.8, p)
    put(ice, low(y, 500), at + 0.23, g * 0.22, -p)      # отзвук того берега
    if b:
        put(ice, boom(int(at * 13)), at, b * 0.5, p * 0.4)
for at, d, f, up, g, p in ((6.2, 3.4, 98, -3, .5, .6), (12.6, 3.0, 82, 2, .4, -.6), (33.0, 3.6, 92, 3, .4, .6), (80.6, 3.2, 104, -4, .5, .6), (117.0, 3.6, 88, -3, .5, -.6)):
    put(ice, groan(int(at * 10), d, f, up), at, g, p)
ice *= (1 - win(98.9, 99.6, 105.3, 105.7))[:, None]


# ───────── стекло и верёвка
def shard(f, dur, seed):
    r = np.random.default_rng(seed)
    q = np.arange(int(dur * SR)) / SR
    y = sum(r.uniform(.3, 1) * np.sin(2 * np.pi * f * m * r.uniform(.99, 1.01) * q + r.uniform(0, 6)) * np.exp(-q * (9 + 7 * i) / dur * .55)
            for i, m in enumerate((1, 2.32, 4.25, 6.63)) if f * m < 15000)
    return y * np.minimum(1, q / .0007)


glass = np.zeros((N, 2))
bites = (65.3, 66.35, 67.4, 68.5, 106.1, 106.8, 107.5, 108.2)
for bi, b in enumerate(bites):
    big = 1.0 if bi < 4 else 0.6
    r = np.random.default_rng(700 + bi)
    crack = band(r.standard_normal(int(.05 * SR)), 900, 7000) * np.exp(-np.arange(int(.05 * SR)) / SR / .009)
    put(glass, crack, b, .32 * big)
    for j in range(5):                                # хруст: зубы доходят не сразу
        put(glass, crack * r.uniform(.3, .8), b + .035 + .045 * j + r.uniform(0, .02), .20 * big, r.uniform(-.2, .2))
    for j in range(16):
        a = b + abs(r.standard_normal()) * .10
        put(glass, shard(r.uniform(1900, 5200), r.uniform(.12, .4), int(r.integers(1e6))), a, .026 * big * r.random() ** .5, r.uniform(-.6, .6))
    for j in range(13):                               # осколки долетают до льда
        put(glass, shard(r.uniform(2600, 6800), r.uniform(.10, .30), int(r.integers(1e6))), b + r.uniform(.55, 1.7), .015 * big * r.random(), r.uniform(-.8, .8))
# верёвка: раскручивается над головой, летит, натягивается
q = 7.2 * t
wh = unit(swept(rng.standard_normal(N), 420 + 260 * (0.5 + 0.5 * np.sin(q)), 5)) * (0.5 + 0.5 * np.sin(q)) ** 3 * win(.8, 2.2, 4.1, 4.5)
cast = unit(swept(rng.standard_normal(N), key((0, 500), (4.35, 380), (5.0, 1300), (5.5, 700), (124, 500)), 5)) * win(4.35, 4.8, 5.0, 5.5)
for c in range(2):
    glass[:, c] += 0.016 * wh * (0.6 + 0.4 * np.sin(q + c * np.pi)) + 0.010 * cast
for at, f, g in ((5.45, 1244, .05), (5.9, 1109, .026), (6.8, 1244, .026), (8.2, 1109, .022), (9.3, 1244, .02)):
    put(glass, shard(f, 1.6, int(at * 50)), at, g, .15)
# ткань пиджака
cloth = band(rng.standard_normal(N), 500, 2100) * (0.4 + slow(11, 77))
env = .5 * win(22.0, 22.3, 22.6, 23.2) + .35 * win(28.6, 28.9, 29.0, 29.5) + .4 * win(63.7, 64.3, 64.4, 64.9) + .5 * win(108.6, 109, 109.2, 109.8) + .4 * win(110.3, 110.5, 110.6, 110.9) + .4 * win(111.5, 111.7, 111.8, 112.1) + .5 * win(112.6, 113, 113.4, 114)
snow += (unit(cloth) * env * .012)[:, None]

for name, x, g in (("wind", wind, 1), ("snow", snow, 1), ("ice", ice, 1), ("glass", glass, 1)):
    x = x * g
    print(name, "пик", round(float(np.abs(x).max()), 3))
    sf.write(f"{out}/{name}.wav", x.astype(np.float32), SR, subtype="FLOAT")
