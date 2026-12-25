#!/usr/bin/env python3
"""Двойня фотонов — звук к фильму (108 с, петля).

Двойня — две скрипки флажолетами. Первая слева, за тем фотоном, что виден; вторая всё время справа и тише: это тот, кого
так и не нашли. Вторая — точное обращение первой: дорийский лад от D при обращении вокруг D переходит сам в себя, поэтому
m₂ = 172 − m₁, и вторая всегда чуть впереди (0,45 с — как в соседних фасетках).
  * «Шма Исраэль» — полная тишина (70,3–75,5 с).
  * «Густо покраснел» — голос первого сползает вниз, а второго ровно на столько же поднимается: красное смещение и фиолетовое.
  * Слепота: остаётся один слух. Муравей (бас-кларнет) начинает тот же вопрос ещё раз — второй умолкает, пока его ищут.

    python3 requests/photon-twins/tools/world.py requests/photon-twins/tools
    python3 -m kit run requests/photon-twins/piece.py --parts --stems
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kit.events import Piece  # noqa: E402

LEN, AXIS, LEAD = 108.0, 86, 0.45
DORIAN = (0, 2, 3, 5, 7, 9, 10)


def onset(path):
    d, sr = sf.read(path, always_2d=True, dtype="float32")
    env = np.abs(d).max(1)
    return max(0, int(np.argmax(env > env.max() * 0.02)) - 64) / sr


def step(k):
    """k-я ступень дорийского лада, считая от D6"""
    return AXIS + 12 * (k // 7) + DORIAN[k % 7]


def build(ctx):
    p = Piece("Двойня фотонов", bpm=60, meter=(4, 4), key="D minor", seed=1905)
    n = p.note
    for cue in ctx.cues["cues"]:
        if cue["kind"] == "section":
            p.mark(cue["t"], cue["label"])
    f = os.path.join(HERE, "tools", "world.wav")
    p.sample(f, onset(f), gain=0.5, bus="world")

    def twins(notes, gain=0.20, first=True, second=True, vel=0.36, attack=0.14, release=0.7):
        """[(время, ступень, длина)] — первый слева, его обращение справа и раньше"""
        for t, k, d in notes:
            m = step(k)
            if first:
                n("vln_harm" if m >= 72 else "vla_harm", m, t, d, vel=vel, gain=gain, attack=attack, release=release, pan=-0.75, part="Violin I (seen)")
            if second and t - LEAD > 0:
                n("vln_harm" if 2 * AXIS - m >= 72 else "vla_harm", 2 * AXIS - m, t - LEAD, d, vel=vel, gain=gain * 0.52, attack=attack, release=release, pan=1.0, part="Violin II (not found)")

    # изгородь: мечется, потом держат
    twins([(1.3, 0, .8), (2.0, 2, .7), (2.6, 4, .9), (3.4, 1, .7), (4.0, 3, .8), (4.7, 5, 1.0), (5.6, 2, .9), (6.4, 0, 2.2)])
    twins([(8.9, 1, 1.7), (10.7, 2, 1.7), (12.5, 1, 1.7), (14.2, 0, 1.5)], 0.17)
    for t, m in ((8.7, 50), (12.2, 53)):
        n("vc_sus", m, t, 3.7, vel=.36, gain=.15, attack=1.2, release=1.2, pan=-.1, part="Strings")
        n("vla_sus", m + 7, t + .2, 3.5, vel=.34, gain=.10, attack=1.4, release=1.2, pan=.15, part="Strings")
    # цех: бегут вместе с нитью — виток за виток катушки; потом выставлены
    TURN = 2 * np.pi / 2.1
    t = 16.1
    i = 0
    while t < 19.0:
        twins([(t, (0, 3, 5, 3)[i % 4], .42)], 0.17, attack=0.03, release=0.3)
        t += TURN / 8
        i += 1
    twins([(19.05 + .26 * j, k, .34) for j, k in enumerate((1, 2, 3, 4, 5, 6, 7, 9))], 0.19, attack=0.03, release=0.35)
    # первого не видно и не слышно; второй — слышен
    twins([(23.2, 3, 1.8), (25.4, 5, 1.8), (27.4, 4, 1.6)], 0.19, first=False)
    # косматая камера
    twins([(29.9, 0, 1.3), (31.3, 3, 1.3), (32.7, 1, 1.3), (34.1, 4, 1.3), (35.5, 2, 1.8)], 0.17)
    twins([(38.0, 0, 2.6), (41.0, 1, 2.6), (43.9, 3, 1.0), (45.0, 5, 1.9)], 0.17)
    for t, d, m, inst, g in ((30.2, 7, 38, "vc_sus", .17), (37.0, 5.2, 41, "vc_sus", .17), (42.0, 4.8, 38, "vc_sus", .18), (37.2, 9.6, 57, "vla_sus", .10), (43.6, 3.3, 65, "vla_sus", .11)):
        n(inst, m, t, d, vel=.36, gain=g, attack=1.6, release=1.4, pan=(m - 48) / 40, part="Strings")
    # спины: повернулся — и ход пошёл обратно
    twins([(48.9, 0, 1.3), (50.1, 1, .7), (50.8, 2, .7), (51.5, 4, 1.8), (54.7, 4, .7), (55.4, 2, .7), (56.1, 1, .7), (56.8, 0, 2.2)], 0.18)

    def question(t, gain, broken=False):
        """«Ва-ше по-свет-ло-е сло-во?» — в ритме речи, с подъёмом"""
        for j, (dt, m, d) in enumerate(((0, 45, .20), (.21, 43, .17), (.44, 45, .17), (.62, 50, .38), (1.02, 48, .16), (1.20, 47, .22), (1.50, 48, .26), (1.80, 53, .70))):
            if broken and j > 4:
                return
            n("bcl_sus", m, t + dt, d, vel=.46, gain=gain, attack=.025, release=.10, bend=2.0 if j == 7 else 0, pan=0.05, part="Bass clarinet (the ant)")

    question(60.5, 0.30)
    twins([(63.1, 5, 1.2), (64.4, 6, 2.0)], 0.17)                       # посветлел
    for dt, m in ((0, 41), (.24, 45), (.48, 48), (.78, 53)):              # гордо
        n("bcl_sus", m, 67.5 + dt, .22 if dt < .7 else 1.0, vel=.46, gain=.25, attack=.02, release=.2, pan=.05, part="Bass clarinet (the ant)")

    # покраснел: один вниз, другой вверх — на одно и то же расстояние
    for j, (t, d, a, b) in enumerate(((75.6, 1.9, 0, -2), (77.4, 1.9, -2, -5), (79.2, 1.9, -5, -9), (81.0, 2.4, -9, -14))):
        g = .24 - .02 * j
        lo = AXIS + a
        n("vln_harm" if lo >= 76 else "vla_harm", lo, t, d, vel=.42, gain=g, attack=.12 if j else .5, release=.35, bend=b - a, pan=-.75, part="Violin I (seen)")
        up = AXIS - a
        if up <= 100:
            n("vln_harm", up, t - LEAD * (j > 0), d, vel=.36, gain=.11, attack=.12 if j else .5, release=.35, bend=min(a - b, 4), pan=1.0, part="Violin II (not found)")
    for t, d, m, b, inst, g in ((75.8, 4.2, 50, -2, "vc_sus", .20), (76.4, 4.0, 57, -2, "vla_sus", .16), (77.2, 3.6, 62, -3, "vla_sus", .15), (79.6, 5.0, 43, -5, "vc_sus", .24), (79.8, 4.6, 50, -5, "vc_sus", .22), (80.0, 5.4, 33, -3, "cb_sus", .24), (80.2, 3.6, 55, -4, "vla_sus", .18)):
        n(inst, m, t, d, vel=.46, gain=g, attack=1.2, release=1.6, bend=b, pan=(m - 48) / 30, part="Strings")

    # темно. вопрос ещё раз — второй затаился
    twins([(89.6, 0, .9)], 0.26, first=False)
    question(91.2, 0.24, broken=True)
    twins([(94.6, 2, 1.5), (96.2, 4, 1.2), (97.5, 3, 1.2), (98.8, 1, 1.5), (100.4, 0, 1.8), (102.4, -2, 1.6), (104.0, -4, 2.6)], 0.27, first=False)

    levels = json.load(open(os.path.join(HERE, "levels.json")))
    for e in p.events:
        if e["kind"] == "note" and e["inst"] in levels:
            tab = levels[e["inst"]]
            near = min(tab, key=lambda a: abs(float(a) - e["midi"]))
            e["gain"] *= 10 ** (tab[near] / 20)
            if "Violin" in (e.get("part") or ""):
                e["gain"] *= 2.6 if e["t"] < 75 or e["t"] > 88 else 1.5
            if e["t"] > 88 and "not found" in (e.get("part") or ""):
                e["gain"] *= 1.35
    p.meta["length"] = LEN
    p.meta["reverb_seconds"] = 2.2
    p.meta["sends"] = {"world": 0.10}
    p.meta["gains"] = {"world": 0.0}
    return p
