#!/usr/bin/env python3
"""Уровни стемов по окнам, дБ RMS: python3 levels.py out/stems [шаг_с]"""
import glob, os, sys
import numpy as np, soundfile as sf
st = float(sys.argv[2]) if len(sys.argv) > 2 else 4
fs = sorted(glob.glob(sys.argv[1] + "/*.wav")) + [f for f in glob.glob(os.path.dirname(sys.argv[1].rstrip("/")) + "/audio.wav")]
rows = []
for f in fs:
    d, sr = sf.read(f, always_2d=True); w = int(st * sr)
    rows.append([20 * np.log10(np.sqrt((d[i:i + w] ** 2).mean()) + 1e-9) for i in range(0, len(d) - w // 2, w)])
print("t".rjust(9), *[f"{i*st:4.0f}" for i in range(max(map(len, rows)))])
for f, r in zip(fs, rows): print(os.path.basename(f)[:9].rjust(9), *[f"{v:4.0f}" if v > -90 else "   ." for v in r])
