#!/usr/bin/env python3
"""Мир муравья: python3 world.py папка → world.wav (общий ход событий — по кадрам фильма «Двойня фотонов»)."""
import sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR, LEN = 48000, 108.0
N = int(SR * LEN)
t = np.arange(N) / SR
rng = np.random.default_rng(11)


def ss(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def win(a, b, c, d):
    return ss(a, b, t) * (1 - ss(c, d, t))


def band(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)


def low(x, f, o=2):
    return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)


def unit(x):
    return x / (np.sqrt((x ** 2).mean()) + 1e-12)


def put(y, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    y = y[: max(0, N - i)]
    a = (pan + 1) * np.pi / 4
    out[i:i + len(y), 0] += y * gain * np.cos(a)
    out[i:i + len(y), 1] += y * gain * np.sin(a)


def q(d):
    return np.arange(int(d * SR)) / SR


def thud(f, d, drop=1.5):                          # мягкий удар: низкий тон, чуть проседает
    x = q(d * 6)
    return np.sin(2 * np.pi * f * (x + drop * .02 * (1 - np.exp(-x / .02)))) * np.exp(-x / d) * np.minimum(1, x / .004)


def drop(f, d=.09):                                # капля: пузырёк, тон чуть вверх
    x = q(.6)
    ph = 2 * np.pi * np.cumsum(f * (1 + .35 * (1 - np.exp(-x / .05)))) / SR
    return np.sin(ph) * np.exp(-x / d) * np.minimum(1, x / .003)


def creak(d, f, seed):                             # ветка или пробка: срывы трения, без шипения
    r = np.random.default_rng(seed)
    x = np.zeros(int((d + .1) * SR))
    u = 0.0
    while u < d:
        k = u / d
        x[int(u * SR)] = np.sin(np.pi * k) ** .6 * r.uniform(.5, 1)
        u += (1 / (r.uniform(34, 44) * (1 + 1.3 * np.sin(np.pi * k)))) * r.uniform(.8, 1.25)
    y = sum(g * unit(band(x, f * m * .93, f * m * 1.07)) for m, g in ((1, 1), (1.83, .6), (2.9, .25)))
    return y * .028


out = np.zeros((N, 2))
still = 1 - win(70.3, 70.9, 75.2, 75.7)            # молитва — в полной тишине
sight = 1 - ss(82.2, 88.6, t)

# живая изгородь: побеги сходятся
for i, (at, d, f, g, p) in enumerate(((1.0, .5, 420, .3, -.5), (2.5, .9, 330, .6, .5), (3.4, 1.1, 260, .8, -.6), (4.3, .8, 380, .7, .3), (5.1, 1.2, 240, .9, -.1), (6.1, .6, 300, .6, .6), (8.0, .5, 280, .25, -.4), (12.9, .5, 250, .2, .5))):
    put(creak(d, f, i), at, g, p)
# сердце: двойной удар с тем же периодом, что свет на экране
for k in range(int(8.6 * 1.12), int(15.7 * 1.12) + 1):
    at = k / 1.12
    if 8.3 < at < 15.5:
        g = min(1, (at - 7.6) / 1.5)
        put(thud(52, .10), at, .19 * g)
        put(thud(61, .07), at + .27 / 1.12, .11 * g)
for i in range(15):                                # новая клетка
    put(drop(210 + 34 * (i * 5 % 7), .06), 8.95 + i * .40, .055, np.cos(i * 2.4 + .5) * .7)

# цех: четыре катушки гудят, каждая встаёт в свою секунду; чужая — последней
for k, (f, stop, p) in enumerate(((73.4, 25.6, -.7), (87.3, 22.6, -.25), (98.0, 23.6, .25), (110.0, 24.6, .7))):
    sp = np.where(t < stop, 1.0, np.exp(-(t - stop) / .7))
    ph = 2 * np.pi * np.cumsum(f * sp) / SR
    rot = .72 + .28 * np.sin(2 * np.pi * np.cumsum(.334 * 6 * sp) / SR + k)
    y = sum(np.sin(m * ph + m) * g for m, g in ((1, 1), (2, .55), (3, .32), (5, .14), (7, .06))) * rot
    y = y * win(15.6, 16.1, stop + 1.6, stop + 2.6) * sp ** .4 * .015
    a = (p + 1) * np.pi / 4
    out[:, 0] += y * np.cos(a)
    out[:, 1] += y * np.sin(a)
    put(thud(48 + 5 * k, .08), stop + 1.9, .15, p)

# косматая камера: глухо, как в шерсти; капли
fur = unit(low(rng.standard_normal(N), 170, 3)) * (.6 + .4 * np.sin(2 * np.pi * t / 5.2)) * win(29.2, 31, 46.6, 47.6) * .011
out += fur[:, None]
for i in range(4):
    b = 36.8 + i * 1.75
    put(drop((294, 349, 440, 523)[i], .16), b + 1.75, .13, .1 + .15 * i)
    x = drop((294, 349, 440, 523)[i] * 2, .12)[::-1]   # выпита: та же капля задом наперёд
    put(x, 45.0 + i * .4 - .6, .07, -.3)

# коридор: ровный казённый гул, растягивается вместе со светом
red = 1 / (1 + 1.5 * ss(75.4, 82.6, t) ** 2)
ph = 2 * np.pi * np.cumsum(100 * red) / SR
hum = sum(np.sin(m * ph) * g for m, g in ((.5, .7), (1, 1), (2, .35), (3, .22), (4, .1)))
hum = hum * win(47.4, 48.2, 87.0, 88.8) * still * sight * (1 + .8 * ss(75.4, 82, t)) * .0085
out += hum[:, None]
put(creak(.9, 520, 50), 65.4, .55, .3)             # пробка скрипит под лапкой
put(creak(.6, 610, 51), 66.8, .45, .35)
for i in range(5):
    put(thud(150, .018), 64.6 + i * .13, .10, .7 - .08 * i)

# фасетки гаснут одна за другой: сухие щелчки, всё гуще и реже
for i in range(150):
    u = rng.beta(2.0, 1.8)
    x = q(.05)
    f = rng.uniform(700, 1500)
    put(np.sin(2 * np.pi * f * x) * np.exp(-x / .005), 82.5 + 6.0 * u, .055 * rng.uniform(.3, 1), rng.uniform(-1, 1) * (.2 + .8 * u))
sf.write(sys.argv[1] + "/world.wav", out.astype(np.float32), SR, subtype="FLOAT")
print("пик", np.abs(out).max().round(3))
