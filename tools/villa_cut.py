#!/usr/bin/env python3
"""Нарезка рендера на файлы для Villa Aureliana (Ranatar/html-generated, visual/mansion/src/music).

    python3 tools/villa_cut.py requests/villa-motifs [--out ПАПКА] [--target -22] [--tail 2.5] [--mono] [--kbps 96]

Берёт out/audio.wav и разрезы из out/events.json (meta.cuts: [имя, начало, конец звука]); если разрезов нет —
весь файл одним куском под именем папки без «villa-». Каждый кусок: начало чуть раньше, хвост зала с затуханием,
громкость к целевой (интегральная LUFS), MP3. Целевые громкости по именам — TARGETS (мотивы тише шагов).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf

TARGETS = {"motif-": -23.0, "-head": -27.0, "house-chord": -25.0, "colonel": -28.0, "dream-": -26.0,
           "record-": -20.0, "finale": -21.0}


def target_for(name, default):
    t = default
    for k, v in TARGETS.items():
        if k in name:
            t = v
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("request")
    ap.add_argument("--out", default=os.environ.get("VILLA_MUSIC", os.path.expanduser("~/ranatar/html-generated/visual/mansion/src/music")))
    ap.add_argument("--target", type=float, default=-22.0)
    ap.add_argument("--tail", type=float, default=2.6)
    ap.add_argument("--mono", action="store_true")
    ap.add_argument("--kbps", type=int, default=96)
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out = os.path.join(a.request, "out")
    y, sr = sf.read(os.path.join(out, "audio.wav"), always_2d=True)
    meta = json.load(open(os.path.join(out, "events.json")))["meta"]
    cuts = meta.get("cuts") or [[a.name or os.path.basename(a.request.rstrip("/")).replace("villa-", ""), 0,
                                 len(y) / sr]]
    os.makedirs(a.out, exist_ok=True)
    meter = pyln.Meter(sr)
    rep = []
    for name, t0, t1 in cuts:
        i0 = max(0, int((t0 - 0.03) * sr))
        i1 = min(len(y), int((t1 + a.tail) * sr))
        z = y[i0:i1].copy()
        fade = int(min(a.tail, 1.2) * sr)
        z[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
        z[:int(0.01 * sr)] *= np.linspace(0, 1, int(0.01 * sr))[:, None]
        if a.mono:
            z = z.mean(axis=1, keepdims=True)
        tg = target_for(name, a.target)
        try:
            lv = meter.integrated_loudness(z if z.shape[0] > sr * 0.5 else np.pad(z, ((0, sr), (0, 0))))
        except ValueError:
            lv = -70.0
        g = 10 ** ((tg - lv) / 20) if lv > -70 else 1.0
        z = z * g
        pk = np.abs(z).max()
        if pk > 0.95:
            z *= 0.95 / pk
        wav = f"/tmp/villa_cut_{name}.wav"
        sf.write(wav, z.astype(np.float32), sr)
        mp3 = os.path.join(a.out, name + ".mp3")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-ar", "44100", "-b:a", f"{a.kbps}k",
                        "-codec:a", "libmp3lame", mp3], check=True)
        rep.append((name, round(len(z) / sr, 2), round(lv, 1), tg, round(os.path.getsize(mp3) / 1024)))
    for r in rep:
        print("{:22s} {:6.2f} с  было {:6.1f} LUFS → {:5.1f}  {:4d} КБ".format(*r))


if __name__ == "__main__":
    sys.exit(main())
