#!/usr/bin/env python3
"""Villa Aureliana — наборы записанных нот для страницы (docs/plan-music.md, Д2).

Не пьеса: ноты по одной, каждая в своём окне, сухо (без зала — зал даёт комната дома). Набор выбирается
переменной SET; библиотека — ключом --backend:

    SET=piano   python3 -m kit run requests/villa/samples/piece.py --backend sso    # концертный рояль (Sonatina)
    SET=upright python3 -m kit run requests/villa/samples/piece.py --backend vsco   # пианино (VSCO-2, CC0)
    SET=tubular python3 -m kit run requests/villa/samples/piece.py --backend vsco   # трубчатые колокола
    SET=celesta python3 -m kit run requests/villa/samples/piece.py --backend sso    # челеста
    python3 tools/villa_samples.py SET                                              # → src/music/samples/SET.*
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from kit.events import Piece  # noqa: E402
from kit.mix import SENDS  # noqa: E402

SETS = {
    # имя: (инструмент, высоты, силы, окно с, длина ноты с)
    "piano": ("piano", list(range(33, 97, 3)), [0.42, 0.78], 3.6, 3.2),
    "upright": ("piano", list(range(36, 97, 3)), [0.38], 3.4, 3.0),
    "tubular": ("tubular", [60, 64, 67, 72, 76], [0.6], 6.5, 6.0),
    "celesta": ("celesta", list(range(60, 97, 3)), [0.55], 3.0, 2.6),
}


def build(ctx):
    name = os.environ.get("SET", "piano")
    inst, pitches, vels, slot, dur = SETS[name]
    p = Piece(f"Villa Aureliana — набор «{name}»", bpm=60, seed=3)
    p.meta["sends"] = {k: 0.0 for k in SENDS}
    p.meta["reverb_seconds"] = 0.2
    notes = []
    k = 0
    for v in vels:
        for m in pitches:
            p.note(inst, m, 0.5 + k * slot, dur, vel=v, gain=0.6, release=0.3, part=name)
            notes.append({"m": m, "v": v})
            k += 1
    p.meta["length"] = 0.5 + k * slot
    p.meta["samples"] = {"slot": slot, "lead": 0.5, "notes": notes}
    with open(os.path.join(HERE, f"{name}.json"), "w") as f:
        json.dump(p.meta["samples"], f)
    return p
