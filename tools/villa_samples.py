#!/usr/bin/env python3
"""Набор нот из рендера requests/villa-samples → src/music/samples/<имя>.mp3 + .json (Villa Aureliana).

    python3 tools/villa_samples.py piano [--out ПАПКА] [--kbps 80]

Сдвигает начало на `lead` (тишина перед первой нотой), так что нота k лежит в окне [k·slot, (k+1)·slot);
моно; общий пик — −1 дБ (силы между собой не выравниваются: тихий слой остаётся тихим).
"""
import argparse
import json
import os
import subprocess

import numpy as np
import soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("name")
ap.add_argument("--out", default=os.environ.get("VILLA_MUSIC", os.path.expanduser("~/ranatar/html-generated/visual/mansion/src/music")) + "/samples")
ap.add_argument("--kbps", type=int, default=80)
a = ap.parse_args()
req = os.path.join(os.path.dirname(__file__), "..", "requests", "villa-samples")
y, sr = sf.read(os.path.join(req, "out", "audio.wav"), always_2d=True)
meta = json.load(open(os.path.join(req, f"{a.name}.json")))
z = y.mean(axis=1)[int(meta["lead"] * sr):]
z = z[:int(len(meta["notes"]) * meta["slot"] * sr)]
z *= 10 ** (-1 / 20) / max(1e-9, np.abs(z).max())
os.makedirs(a.out, exist_ok=True)
wav = f"/tmp/villa_samples_{a.name}.wav"
sf.write(wav, z.astype(np.float32), sr)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-ar", "44100", "-ac", "1", "-b:a", f"{a.kbps}k",
                "-codec:a", "libmp3lame", os.path.join(a.out, a.name + ".mp3")], check=True)
json.dump({"slot": meta["slot"], "notes": meta["notes"]}, open(os.path.join(a.out, a.name + ".json"), "w"))
print(a.name, len(meta["notes"]), "нот,", round(os.path.getsize(os.path.join(a.out, a.name + ".mp3")) / 1024), "КБ")
