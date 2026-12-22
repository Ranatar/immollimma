#!/usr/bin/env python3
"""Темное золото — звук и музыка к фильму (86 с, петля).

Два голоса. Мелодия — «мне»: владеет собой, красива, ей не стоит верить. Шум — «ему»: шёпот (само стихотворение), дерево,
скрип, шаги.
Общий материал у них один — такт из шести долей-единиц (0,387 с), который делится двумя способами:
    2+2+2 — усмирённый (ровная тройка напева),   1+2+1+2 — хромой (шаг здоровой и больной ноги).
Хромой пульс слышен с третьей секунды, задолго до первого шага: паркет не вводит его, а выдаёт.

  * Напев: двенадцать нот, четыре такта: D–E | F G A | D' B♭ A–G | F D A. Доли всех тактов стоят на одних и тех же
    гармониях (Dm | Gm/B♭ | Am без вводного тона), поэтому напев складывается сам с собой каноном на такт.
  * Коса (14,4 с) — напев у альтов ясно и целиком. Жакет (23,68 с) — канон трёх голосов в одном регистре: альты,
    виолончели и скрипки поют одни и те же звуки и перекрещиваются, как три пряди.
  * Почерк (44,08–52 с): двенадцать шагов, пока тень уходит в след, — двенадцать нот напева, по ноте на шаг,
    из альтов в виолончели и в басы. Где нога не достала до пола, удара нет, а нота
    всё равно звучит, тише: след говорит и без шага.
  * След (52–62 с): тот же напев внизу, в ритме хромоты. Это его настоящий вид.
  * «Верь ему, мне же — нет»: напев возвращается ровным, поднимается к своей верхней ноте, и вместо неё шёпот
    говорит «нет». После этого — единственная тишина; остаются пульс, скрип и шёпот.

    sh requests/dark-gold/tools/make_sounds.sh голос.onnx   # шаги и шёпот (WAV, не в git)
    python3 -m kit run requests/dark-gold/piece.py --parts --stems
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kit.devices import Composer  # noqa: E402
from kit.events import Piece  # noqa: E402

LEN = 86.0
BPM = 51.7
U = 60.0 / BPM / 3                    # единица, 0,387 с
BAR = 6 * U                           # 2,32 с
T0 = 14.40                            # первый такт напева
THEME = [[(62, 4), (64, 2)], [(65, 2), (67, 2), (69, 2)], [(74, 2), (70, 2), (69, 1), (67, 1)], [(65, 2), (62, 2), (57, 2)]]
NOTES = [m for bar in THEME for m, _ in bar]


def onset(path):
    """сэмплер срезает тишину в начале записи — вернуть файл на своё время"""
    d, sr = sf.read(path, always_2d=True, dtype="float32")
    env = np.abs(d).max(1)
    return max(0, int(np.argmax(env > env.max() * 0.02)) - 64) / sr


def build(ctx):
    p = Piece("Темное золото", bpm=BPM, meter=(6, 8), key="D minor", seed=1222)
    c = Composer(p)
    rng = p.rng
    n = p.note
    steps = json.load(open(os.path.join(HERE, "steps.json")))
    bar = lambda k, u=0.0: T0 + k * BAR + u * U   # noqa: E731

    for cue in ctx.cues["cues"]:
        if cue["kind"] == "section":
            p.mark(cue["t"], cue["label"])

    # ------------------------------------------------------------------ «ему»: шёпот, шаги, скрип
    for name, bus, g in (("whisper", "whisper", 1.0), ("steps", "steps", 0.95)):
        f = os.path.join(HERE, "tools", name + ".wav")
        p.sample(f, onset(f), gain=g, bus=bus)

    def wave(t0, t1, dens, g):
        """волнение: длинные звуки без размера, наплывающие друг на друга"""
        t = t0
        while t < t1:
            x = (t - t0) / (t1 - t0)
            d = dens(x)
            m = rng.choice([38, 45, 50, 50, 52, 53, 55, 57, 57, 60, 62])
            inst = "vc_sus" if m < 53 or rng.random() < 0.5 else "vla_sus"
            dur = rng.uniform(3.2, 5.0) / (0.75 + 0.5 * d)
            n(inst, m, t, min(dur, max(0.8, t1 + 1.2 - t)), vel=0.22 + 0.22 * d, gain=g * (0.7 + 0.5 * d), attack=min(1.7, dur * 0.42),
              release=1.4, bend=rng.uniform(-0.22, 0.22) * (0.4 + d), pan=rng.uniform(-0.6, 0.6), part="Wave " + ("Cellos" if inst[:2] == "vc" else "Violas"))
            t += rng.uniform(1.5, 2.3) / (0.55 + 1.5 * d)

    def pulse(t0, t1, g0, g1):
        """хромой пульс: коротко — долго"""
        t, k = t0, 0
        while t < t1:
            x = (t - t0) / (t1 - t0)
            g = g0 + (g1 - g0) * x
            n("cb_pizz", 38, t, 0.5, vel=0.34, gain=0.55 * g, pan=-0.1, part="Hidden pulse")
            n("cb_pizz", 33, t + U, 0.9, vel=0.46, gain=0.80 * g, pan=0.12, part="Hidden pulse")
            c.fx("bd_soft", t + U, gain=0.16 * g, pan=0.1)
            t += 3 * U
            k += 1

    wave(0.6, 12.4, lambda x: 0.15 + 0.85 * min(1, max(0, (x * 11.8 - 4.5) / 5)), 0.30)
    pulse(3.0, 13.6, 0.45, 1.0)
    # обрывки напева — ещё не мелодия
    for t, ms, ds in ((4.4, (62, 64, 65), (1.3, 0.9, 2.1)), (8.1, (69, 74, 70), (0.8, 1.2, 1.6)), (10.9, (69, 67, 65, 62), (0.6, 0.5, 0.7, 1.6))):
        for m, d in zip(ms, ds):
            n("afl_sus", m, t, d * 1.12, vel=0.36, gain=0.30, attack=0.16, release=0.6, pan=0.25, bend=rng.uniform(-0.1, 0.1), part="Alto flute")
            t += d

    # ------------------------------------------------------------------ «мне»: напев
    def sing(inst, k0, bars, tr=0, vel=0.55, gain=0.6, pan=0.0, part=None, leg=1.05, drop=(), shape=True, only=None, **kw):
        i = 0
        for b in bars:
            u = 0
            for m, d in THEME[b]:
                if (b, u) not in drop and (only is None or b in only):
                    top = 1.0 + (0.16 if m >= 70 else 0.0) - (0.10 if b == 3 and u >= 2 else 0.0) if shape else 1.0
                    n(inst, m + tr, bar(k0, u) - (0.07 if "leg" in inst else 0.0), d * U * leg, vel=min(1, vel * top), gain=gain * top, pan=pan, attack=kw.get("attack", 0.05),
                      release=kw.get("release", 0.35), part=part, art=kw.get("art"))
                u += d
            k0 += 1
            i += 1

    # коса: изложение — ясно, наверху, одно
    sing("vla_leg", 0, range(4), vel=0.60, gain=0.74, pan=-0.05, part="Violas")
    CH = [((38, 45, 53), 6), ((41, 48, 53), 6), ((43, 50, 58), 4), ((45, 52), 2), ((38, 45, 50), 4), ((33, 45, 52), 2)]
    t = bar(0)
    for notes, d in CH:
        for j, m in enumerate(notes):
            inst = "cb_sus" if j == 0 else "vc_sus"
            n(inst, m, t, d * U * 1.04, vel=0.36, gain=0.50 if j == 0 else 0.30, attack=0.28, release=0.6, pan=(-0.2, 0.25, 0.4)[j], part="Basses" if j == 0 else "Cellos")
        t += d * U
    for k in range(4):                              # пульс усмирён: ровная тройка
        for u, m in ((0, 38), (2, 45), (4, 45)):
            n("cb_pizz", m if k != 2 else {38: 43, 45: 38}[m], bar(k, u), 0.5, vel=0.36, gain=0.40, pan=0.05, part="Basses pizz")
    for u, m in ((0, 74), (1, 79), (2, 82), (3, 86), (4, 81), (5, 76), (6, 74), (7, 81), (8, 77), (10, 81)):   # кружево: редкая арфа
        n("harp", m, bar(2, u), 0.8, vel=0.30, gain=0.16, pan=0.45, release=0.3, part="Harp")

    # жакет: канон-коса, один регистр, голоса перекрещиваются
    sing("vla_leg", 4, range(4), vel=0.50, gain=0.56, pan=-0.45, part="Violas", leg=0.92)
    sing("vc_leg", 5, range(4), vel=0.52, gain=0.56, pan=0.0, part="Cellos solo line", leg=0.92)
    sing("vln_leg", 6, range(4), vel=0.46, gain=0.42, pan=0.45, part="Violins", leg=0.92)
    sing("vla_leg", 8, range(1), vel=0.48, gain=0.52, pan=-0.45, part="Violas", leg=0.92)
    sing("vla_pizz", 4, range(4), vel=0.40, gain=0.30, pan=-0.45, part="Violas pizz")
    sing("vc_pizz", 5, range(4), vel=0.40, gain=0.30, pan=0.0, part="Cellos pizz")
    for k in range(4, 9):
        for u, m, a in ((0, 38, 0.62), (2, 43, 0.44), (4, 45 if k % 2 else 33, 0.50)):
            n("cb_pizz", m, bar(k, u), 0.6, vel=0.48, gain=a, pan=0.05, part="Basses pizz")
            if u == 0:
                n("cb_sus", m, bar(k, u), 2 * U, vel=0.34, gain=0.30, attack=0.1, part="Basses")
    # нить, которая не слушается: древком, в хромом ритме
    for k in range(9):
        t = bar(4) + (1.5 + k * 3) * U + (2 * U if k > 4 else 0)
        for dt, m in ((0, 69), (U, 64)):
            if t + dt < bar(9) - 0.2:
                n("vln_colleg", m, t + dt + rng.uniform(-0.02, 0.03), 0.25, vel=0.55, gain=0.34, pan=0.7, part="Violins col legno")

    # перья: взъерошены → приглажены (почти)
    t = 27.4
    while t < 34.2:
        ru = min(1, (t - 27.4) / 2.2) * (1 - min(1, max(0, (t - 31.6) / 2.4)))
        m = 81 + ru * rng.choice([-12, -7, -5, -4, 3, 5, 8, 12]) + ru * rng.uniform(-0.45, 0.45)
        n(rng.choice(["vln_harm", "vla_harm"]), min(94, max(74, m)), t, rng.uniform(0.16, 0.34) + 0.5 * (1 - ru) * (t > 32), vel=0.34, gain=0.13 + 0.05 * ru, attack=0.03,
          release=0.25, bend=ru * rng.uniform(-0.6, 0.6), pan=rng.uniform(-0.8, 0.8), part="Feathers")
        t += rng.uniform(0.07, 0.20) + (1 - ru) * 0.30
    n("vln_harm", 81, 33.3, 1.9, vel=0.36, gain=0.20, attack=0.6, release=0.3, pan=0.2, part="Feathers")
    n("vla_harm", 80.55, 33.9, 1.35, vel=0.34, gain=0.10, attack=0.3, release=0.2, pan=-0.6, part="Feathers")      # одно не легло

    # паркет: канон осыпается на дерево
    fall = 0
    t = bar(9, 1)
    while t < 39.3:
        x = (t - 35.6) / 3.7
        top = 86 - 38 * min(1, x)
        m = max([a for a in (38, 41, 43, 45, 50, 52, 53, 55, 57, 62, 64, 65, 67, 69, 74, 76, 77, 81, 86) if a <= top + rng.uniform(-5, 6)] or [38])
        kind = rng.random()
        pan = rng.uniform(-0.7, 0.7)
        if kind < 0.42 * (1 - x) + 0.10:
            n("marimba", max(45, m), t, 0.35, vel=0.40, gain=0.30, pan=pan, part="Marimba")
        elif kind < 0.62:
            n("vc_colleg" if m < 60 else "vln_colleg", max(36, min(76, m)) if m < 60 else m, t, 0.2, vel=0.5, gain=0.34, pan=pan, part="Col legno fall")
        else:
            c.fx(rng.choice(["wood_click", "woodblocks", "logdrum"]), t, gain=0.13 + 0.06 * x, pan=pan, shift=rng.uniform(-7, 1))
        t += rng.uniform(0.05, 0.13) * (1 + 2.6 * abs(x - 0.35))
        fall += 1
    for m, inst, g in ((38, "cb_sus", 0.36), (45, "vc_sus", 0.18)):      # пол под всем этим
        n(inst, m, 36.4, 5.4, vel=0.34, gain=g, attack=1.8, release=2.6, part="Floor")

    # ------------------------------------------------------------------ шаги
    far = lambda t: 1.0 - 0.5 * min(1, max(0, (t - 50.6) / 9.2)) - 0.25 * min(1, max(0, (t - 62) / 4.8))   # noqa: E731
    for s in steps:
        if s["gone"]:
            continue
        g, b = far(s["t"]), s["beast"]
        if not s["lame"]:
            c.fx("wood_click", s["t"], gain=0.20 * g * (1 - 0.8 * b), pan=s["pan"], shift=-9 + rng.uniform(-1, 1))
            c.fx("logdrum", s["t"] + 0.004, gain=0.10 * g * (0.5 + b), pan=s["pan"], shift=-8)
        else:
            c.fx("bd_soft", s["t"], gain=0.30 * g * (0.5 + 0.6 * b), pan=s["pan"])
    p.note("cb_sus", 38, 42.0, 9.6, vel=0.30, gain=0.24, attack=2.5, release=2.0, part="Floor")

    # почерк: по ноте на шаг, сверху вниз
    for i in range(12):
        s = steps[4 + i]
        soft = 0.62 if s["gone"] else 1.0
        nxt = steps[5 + i]["t"]
        x = i / 11
        if i < 4:
            parts, tr = (("vla_pizz", "Violas pizz", 0.62), ("vla_leg", "Violas", 0.42)), 0
        elif i < 8:
            parts, tr = (("vc_pizz", "Cellos pizz", 0.62), ("vc_sus", "Cellos solo line", 0.50)), -12
        else:
            parts, tr = (("cb_pizz", "Basses pizz", 0.80), ("vc_sus", "Cellos solo line", 0.50), ("bcl_sus", "Bass clarinet", 0.26)), -24
        for inst, part, g in parts:
            if s["gone"] and "pizz" in inst:
                continue
            n(inst, NOTES[i] + tr if NOTES[i] + tr >= 33 else 33, s["t"], (nxt - s["t"]) * 0.96, vel=0.56, gain=g * soft, pan=s["pan"] * 0.8, attack=0.0 if "pizz" in inst else 0.05,
              release=0.35, part=part)

    # след: напев в басу, хромой — таким он и был
    k = 0
    for i in range(16, len(steps) - 1):
        s = steps[i]
        if s["t"] > 62.2:
            break
        m = NOTES[k % 12] - 24
        k += 1
        m = max(33, m)
        d = (steps[i + 1]["t"] - s["t"]) * 1.02
        end = (1.0 if s["t"] < 59.5 else 0.72) * (0.55 if s["gone"] else 1.0)
        a = 1.12 if s["lame"] else 0.92
        n("vc_sus", m if m >= 36 else 45, s["t"], d, vel=0.62, gain=0.70 * end * a, pan=-0.15, attack=0.04, release=0.4, part="Cellos trace")
        n("cb_sus", m, s["t"], d, vel=0.62, gain=0.66 * end * a, pan=0.15, attack=0.04, release=0.4, part="Basses trace")
        n("bcl_sus", m if m >= 34 else 45, s["t"], d, vel=0.5, gain=0.30 * end, pan=0.3, attack=0.05, release=0.3, part="Bass clarinet")
    n("vla_harm", 81, 53.0, 8.6, vel=0.34, gain=0.16, attack=2.4, release=2.4, pan=-0.3, bend=-0.35, part="Moon")     # лунный свет, понемногу фальшивеющий
    n("vln_harm", 86, 56.0, 5.8, vel=0.30, gain=0.11, attack=2.0, release=2.2, pan=0.4, bend=0.25, part="Moon")

    # ------------------------------------------------------------------ «верь ему, мне же — нет»
    # «верь ему» сказано шёпотом почти в тишине; напев отвечает, поднимается — и на месте верхней ноты слышит «нет»
    sing("vla_leg", (64.75 - T0) / BAR, (0, 1), vel=0.48, gain=0.66, pan=-0.05, part="Violas", attack=0.10, release=0.5)
    for m, inst, g in ((38, "cb_sus", 0.36), (45, "vc_sus", 0.22)):
        n(inst, m, 64.7, 4.35, vel=0.32, gain=g, attack=0.9, release=0.35, part="Floor")
    pulse(64.75, 69.1, 0.75, 0.60)
    pulse(71.4, 71.4 + 8.9 * U, 0.26, 0.32)

    # петля: шёпот и волна возвращаются
    wave(73.6, 84.0, lambda x: 0.05 + 0.22 * x, 0.26)
    pulse(71.4 + 9 * U, 83.4, 0.30, 0.42)

    # выровнять ноты: у записей разных высот громкость расходится до 12 дБ (замер — levels.json)
    levels = json.load(open(os.path.join(HERE, "levels.json")))
    for e in p.events:
        if e["kind"] == "note" and e["inst"] in levels:
            tab = levels[e["inst"]]
            near = min(tab, key=lambda a: abs(float(a) - e["midi"]))
            e["gain"] *= 10 ** (tab[near] / 20)
    p.balance({"Cellos trace": -4, "Basses trace": 6, "Basses": 17, "Cellos": 9, "Basses pizz": 15, "Hidden pulse": 15,
               "Wave Cellos": 7, "Wave Violas": 7, "Alto flute": 6, "Violins": 15, "Floor": 18, "Moon": 9, "Feathers": 14,
               "Harp": 5, "Violins col legno": 5, "Col legno fall": 7, "Marimba": 6, "Violas pizz": 3, "Cellos pizz": 3, "Bass clarinet": 5})
    p.meta["length"] = LEN
    p.meta["reverb_seconds"] = 2.8
    p.meta["sends"] = {"whisper": 0.34, "steps": 0.08}
    p.meta["gains"] = {"whisper": 0.0, "steps": 0.0}
    return p
