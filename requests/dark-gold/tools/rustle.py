#!/usr/bin/env python3
"""Шорох: волосы, ткань, перья, осыпание на паркет, воздух комнаты. Огибающие — по движению на экране
(частоты волн и времена взяты из dark-gold.html). python3 rustle.py rustle.wav"""
import sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR, LEN = 48000, 86.0
N = int(SR * LEN)
t = np.arange(N) / SR
rng = np.random.default_rng(1222)


def ss(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def win(a, b, c, d):
    return ss(a, b, t) * (1 - ss(c, d, t))


def band(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)


def slow(rate, depth=1.0):
    k = np.arange(int(LEN * rate) + 3)
    return np.interp(t * rate, k, rng.random(len(k))) * depth


def strands(rate, lo, hi):
    """трение волокон: редкие микросрывы вместо ровного шипения"""
    x = np.zeros(N)
    n = rng.poisson(rate * LEN)
    x[rng.integers(0, N, n)] = rng.standard_normal(n) * rng.random(n) ** 2
    return band(x, lo, hi)


def unit(x):
    return x / (np.sqrt((x[np.abs(x) > 0] ** 2).mean()) + 1e-12)


out = np.zeros((N, 2))
for c in range(2):
    ph = 0.7 * c
    hiss = unit(band(rng.standard_normal(N), 1400, 5200))
    soft = unit(band(rng.standard_normal(N), 380, 1300))
    fib = unit(2.5 * np.tanh(unit(strands(2600, 1800, 9000)) / 2.5))   # без одиночных щелчков
    # волосы: две медленные волны той же частоты, что на экране (0,55 и 0,93 рад/с)
    late = np.where(t > 72, t - 86, t)
    ag = np.where(t < 72, 0.56 + 0.44 * ss(5.5, 10.5, t), 0.56)
    wave = 0.5 + 0.5 * np.sin(0.55 * late + 0.4 + ph) * (1 - 0.45 * ag) + 0.45 * ag * np.sin(0.93 * late * 2 + 1.1 - ph)
    wave = np.clip(wave, 0.04, None) ** 1.7
    hair = (win(0.2, 3.5, 12.5, 18.2) + 0.85 * win(72.0, 77, 84.9, 86.0)) * ag ** 0.8 * wave
    out[:, c] += hair * (0.030 * hiss + 0.050 * soft + 0.034 * fib)
    # сбор в косу: одно длинное поглаживание
    out[:, c] += win(12.2, 14.2, 15.2, 18.0) * (0.020 * soft + 0.020 * fib)
    # ткань жакета, вздох плеч, поведение плечами
    cloth = win(22.8, 23.6, 24.9, 25.8) * 0.8 + win(25.7, 26.5, 26.8, 27.8) * 0.6 + win(31.0, 31.7, 32.0, 32.9) + win(32.3, 32.8, 33.1, 34.0) * 0.6 + win(33.4, 33.8, 34.0, 34.7) * 0.4
    out[:, c] += cloth * (0.034 * soft + 0.012 * hiss) * (0.6 + slow(9, 0.8))
    # перья: мелкий трепет, гаснущий по мере приглаживания
    flut = np.clip(np.sin(2 * np.pi * (13 + 5 * slow(3)) * t + ph * 3), 0, 1) ** 3
    out[:, c] += win(27.5, 30.2, 31.8, 34.2) * (0.030 * fib + 0.020 * hiss) * (0.25 + flut) * (0.3 + slow(5, 1.0))
    # осыпание: перья летят на пол
    out[:, c] += win(35.0, 36.6, 37.4, 39.8) * (0.050 * fib + 0.026 * hiss + 0.022 * soft) * (0.4 + slow(14, 0.9))
    # лента
    out[:, c] += win(42.6, 44.6, 45.2, 46.0) * 0.016 * hiss * (0.4 + slow(6, 0.8))
    # воздух комнаты — всю длину, чтобы тишина не была цифровой
    air = unit(band(rng.standard_normal(N), 90, 420, 1))
    out[:, c] += (0.0045 + 0.004 * win(36, 41, 60, 68)) * air * win(0.0, 3.0, 84.5, 86.0) * (0.7 + slow(0.4, 0.6))
out *= 0.03579 / np.sqrt((out[9 * SR:15 * SR] ** 2).mean())
out = np.tanh(out / 0.6) * 0.6
sf.write(sys.argv[1], out.astype(np.float32), SR, subtype="PCM_24")
