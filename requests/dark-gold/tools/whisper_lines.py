#!/usr/bin/env python3
"""Строки стихотворения шёпотом: голос Piper → разложение WORLD → голосовой тон убран, вместо него дыхание.
python3 whisper_lines.py голос.onnx папка   (голос: github.com/k2-fsa/sherpa-onnx, релиз tts-models,
vits-piper-ru_RU-irina-medium; pip install piper-tts pyworld)"""
import os
import sys

import numpy as np
import pyworld as pw
import soundfile as sf
from piper import PiperVoice, SynthesisConfig
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, resample_poly, sosfilt

LINES = {"gold": "Тёмное золото", "stir": "мысленное волнение", "ribbon": "усмиряется лентой", "lace": "кружевом на волосах",
         "jacket": "Можно надеть жакет", "feathers": "пригладить перья", "betray": "но меня выдаёт", "steps": "принимая шаги, паркет",
         "hand": "почерк больного зверя", "trace": "мой настоящий след", "believe": "Верь ему", "no": "мне же, нет", "me": "Мне же", "not": "Нет"}
SR = 44100


def whisper(x, sr, seed, formant=1.06):
    x = x.astype(np.float64)
    f0, t = pw.harvest(x, sr, f0_floor=90, f0_ceil=420)
    f0 = pw.stonemask(x, f0, t, sr)
    sp = pw.cheaptrick(x, f0, t, sr)
    voiced = gaussian_filter1d((f0 > 0).astype(float), 2)[:, None]
    n = sp.shape[1]
    f = np.arange(n) * sr / 2 / (n - 1)
    src = np.clip(np.arange(n) / formant, 0, n - 1)                     # связки разомкнуты: форманты выше
    warped = np.array([np.interp(src, np.arange(n), np.log(r + 1e-16)) for r in sp])
    # спектр источника: у голоса спад около 12 дБ на октаву, у дыхания он почти ровный, низа нет
    tilt = 6.0 * np.log2(np.clip(f, 250, 2600) / 1000) - 16 / (1 + (f / 300) ** 4) - 3 - 5 * np.clip(np.log2(np.maximum(f, 1) / 3500), 0, 2)
    # свистящие приглушены: иначе вместо шёпота слышно шипение
    hiss = (-13 / (1 + (3800 / np.maximum(f, 1)) ** 6) - 3) * np.log(10) / 10
    amp = (np.log(sp + 1e-16) + hiss) * (1 - voiced) + (warped + tilt * np.log(10) / 10) * voiced
    # подравнять слоги: шёпот динамически площе речи
    e = np.log(np.exp(amp).sum(1) + 1e-12)
    e = gaussian_filter1d(e, 6)
    amp -= 0.30 * np.maximum(e - np.percentile(e, 35), 0)[:, None]
    np.random.seed(seed)
    y = pw.synthesize(np.zeros_like(f0), np.exp(amp), np.ones_like(sp), sr)
    return y


def main(model, out):
    os.makedirs(out, exist_ok=True)
    v = PiperVoice.load(model)
    for i, (name, text) in enumerate(LINES.items()):
        for take, (length, form) in enumerate(((1.25, 1.06), (1.45, 1.12), (1.10, 0.97))):
            ch = list(v.synthesize(text + ".", SynthesisConfig(length_scale=length, noise_scale=0.6, noise_w_scale=0.8)))
            x = np.concatenate([c.audio_float_array for c in ch])
            sr = ch[0].sample_rate
            y = resample_poly(whisper(x, sr, 100 * i + take, form), SR, sr)
            y = sosfilt(butter(2, 170, "high", fs=SR, output="sos"), y)
            a = np.abs(y) > 0.01 * np.abs(y).max()
            y = y[max(0, a.argmax() - 400):len(y) - a[::-1].argmax() + 2000]
            y *= 0.08 / np.sqrt((y ** 2).mean())
            sf.write(f"{out}/{name}{take}.wav", y.astype(np.float32), SR, subtype="FLOAT")


if __name__ == "__main__":
    main(*sys.argv[1:3])
