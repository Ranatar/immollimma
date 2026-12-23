#!/usr/bin/env python3
"""Ловец света на Волге — звук и музыка к фильму (124 с, петля).

Мир — нойз, свет — арабески. Мелодии нет: мелодия значит, что кто-то собой владеет.

  * Мир (tools/world.py): ветер, скрип снега под каждой варежкой, стекло на зубах, глухой треск и стон льда.
  * Свет — шесть голосов по числу лучей: флейта, альтовая флейта, кларнет, арфа, флажолеты скрипок, челеста/флажолеты альтов.
    Там, где лучи плавают свободно, их ноты взяты из самого фильма (motion.json): высота головы луча на экране —
    ступень лада, место на экране — место в стереопанораме.
  * Лад — это радуга. Сначала семь звуков, C D E F♯ G A B♭. На словах «На нём радуга без голубого цвета» G и A сползаются в
    один звук, G♯, и остаётся шесть: целотонная гамма, зелёный рядом с синим. У неё нет ступени, на которой можно
    успокоиться, — это и есть нулевая масса покоя. Одно исключение — пляска: пять звуков, пентатоника.
  * «Масса покоя» (98,4–105,6 с): мир останавливается и смолкает целиком, движется только свет — глиссандо без атак.
  * Бантик: шесть росчерков входят через четверть секунды и завязываются в один шестизвучный аккорд.

    python3 requests/volga-light/tools/world.py requests/volga-light/tools     # звуки мира (WAV, не в git)
    python3 -m kit run requests/volga-light/piece.py --parts --stems
"""
import json
import math
import os
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kit.events import Piece  # noqa: E402

LEN = 124.0
SEVEN = (0, 2, 4, 6, 7, 9, 10)            # радуга с голубым
SIX = (0, 2, 4, 6, 8, 10)                 # радуга без голубого
FIVE = (1, 3, 6, 8, 10)                   # пляска
T_SIX = 77.0                              # с этой секунды звуков шесть
RAYS = (("fl_sus", 72, 93, "Flute"), ("afl_sus", 57, 76, "Alto flute"), ("cl_sus", 60, 82, "Clarinet"),
        ("harp", 50, 88, "Harp"), ("vln_harm", 78, 98, "Violins harmonics"), ("vla_harm", 68, 88, "Violas harmonics"))


def onset(path):
    """сэмплер срезает тишину в начале записи — вернуть файл на своё время"""
    d, sr = sf.read(path, always_2d=True, dtype="float32")
    env = np.abs(d).max(1)
    return max(0, int(np.argmax(env > env.max() * 0.02)) - 64) / sr


def ladder(scale, lo, hi):
    return [m for m in range(int(math.ceil(lo)), int(hi) + 1) if m % 12 in scale]


def scale_at(t):
    if 92.2 <= t < 98.3:
        return FIVE
    return SEVEN if t < T_SIX else SIX


def build(ctx):
    p = Piece("Ловец света на Волге", bpm=60, meter=(4, 4), key="C major", seed=480)
    rng, n = p.rng, p.note
    film = json.load(open(os.path.join(HERE, "motion.json")))
    heads = film["heads"]

    for cue in ctx.cues["cues"]:
        if cue["kind"] == "section":
            p.mark(cue["t"], cue["label"])

    for name, g in (("wind", 0.35), ("snow", 0.20), ("ice", 0.14), ("glass", 1.0)):
        f = os.path.join(HERE, "tools", name + ".wav")
        p.sample(f, onset(f), gain=g, bus=name)

    # ------------------------------------------------------------------ свет плавает: ноты взяты из движения лучей
    def where(k, t):
        h = heads[k][max(0, min(len(heads[k]) - 1, int(t * 30)))]
        return h

    def pan_of(k, t):
        h = where(k, t)
        return 0.0 if h is None else max(-0.8, min(0.8, h[0] * 0.75))

    def swim(k, t0, t1, gain=0.3, vel=0.4, gap=0.34, longest=2.4, lo=None, hi=None, inst=None, part=None, reach=0.75, dyn=lambda t: 1.0, legato=1.12, attack=0.07):
        """луч k поёт сам: высота его головы на экране — ступень лада; новая нота, когда ступень сменилась"""
        i0, a, b, prt = RAYS[k]
        inst, lo, hi, prt = inst or i0, lo or a, hi or b, part or prt
        t, last, since, out = t0, None, t0, []
        while t < t1:
            h = where(k, t)
            if h is not None and abs(h[0]) < 1.25:
                lad = ladder(scale_at(t), lo, hi)
                y = max(0.0, min(0.999, 0.5 + h[1] / (2 * reach)))
                m = lad[int(y * len(lad))]
                if (m != last and t - since >= gap) or t - since > longest or last is None:
                    out.append((t, m, h))
                    last, since = m, t
            elif last is not None and t - since > 0.8:
                out.append((t, None, None))
                last = None
            t += 1 / 30
        out.append((t1, None, None))
        for (a_, m, h), (b_, _, _) in zip(out, out[1:]):
            if m is None:
                continue
            near = 1.25 / (1 + h[2] / 14)                 # близкий луч громче
            g = gain * (0.65 + 0.35 * near) * dyn(a_)
            n(inst, m, a_, max(0.3, (b_ - a_) * legato), vel=vel, gain=g, attack=attack if inst != "harp" else 0.0, release=0.5 if inst != "harp" else 1.6,
              pan=pan_of(k, a_), part=prt)

    def run(inst, notes, t, step, gain, vel=0.42, dur=None, pan=0.0, pan1=None, part=None, hold=0.0, release=0.5, attack=0.02, swell=0.0):
        """росчерк: ряд нот; последняя может остаться"""
        if inst == "harp" and step < 0.06:                # глиссандо: звуки накладываются и складываются
            gain *= 0.52
        for i, m in enumerate(notes):
            x = i / max(1, len(notes) - 1)
            d = (dur or step * 1.25) + (hold if i == len(notes) - 1 else 0)
            n(inst, m, t + i * step, d, vel=vel, gain=gain * (1 + swell * x), attack=attack, release=release, pan=pan + ((pan1 if pan1 is not None else pan) - pan) * x, part=part)

    def halo(notes, t, dur, gain, insts=("vln_harm", "vla_harm"), attack=1.2, release=1.8, bends=None, part="Halo", vel=0.34):
        """воздух: флажолеты, по одному звуку на голос"""
        for i, m in enumerate(notes):
            inst = insts[0] if m >= 80 else insts[1]
            n(inst, m, t + 0.04 * i, dur, vel=vel, gain=gain, attack=attack, release=release, bend=bends[i] if bends else 0.0,
              pan=-0.6 + 1.2 * i / max(1, len(notes) - 1), part=part)

    # ------------------------------------------------------------------ река: он раскручивает верёвку, лучи далеко
    for k, t0, t1, g in ((1, 0.8, 4.6, .16), (4, 1.4, 5.0, .10), (0, 2.6, 5.2, .15), (2, 6.4, 10.2, .13), (5, 6.0, 10.2, .10), (4, 7.4, 10.2, .09)):
        swim(k, t0, t1, gain=g, vel=0.36, gap=0.5)
    # бросок и поимка: арфа вверх, верёвка натянулась
    run("harp", ladder(SEVEN, 45, 91), 4.62, 0.036, 0.13, vel=0.38, pan=-0.4, pan1=0.35, part="Harp", swell=0.9, release=1.4)
    halo((78, 86, 88), 5.36, 2.2, 0.17, attack=0.05)
    for t, m in ((5.4, 90), (6.05, 88), (6.8, 91), (7.35, 86), (8.2, 88), (8.75, 84), (9.45, 86)):     # пойманный дёргается
        run("fl_sus", (m - 2 if m % 12 in (0, 4, 6, 8) else m - 1, m), t, 0.085, 0.15, vel=0.42, pan=0.2, part="Flute", hold=0.28, release=0.3)

    # ------------------------------------------------------------------ ползком: скрип впереди, свет только принюхивается
    halo((66, 76), 11.2, 5.0, 0.07, attack=2.0, release=2.4)
    SNIFF = ((15.05, (67, 69, 70)), (15.95, (69, 70, 72, 74)), (17.05, (67, 66, 67)), (17.85, (70, 74, 76, 78, 76)), (18.9, (74, 72)))
    for t, ms in SNIFF:
        run("afl_sus", ms, t, 0.17, 0.21, vel=0.42, pan=0.1, part="Alto flute", hold=0.35, attack=0.03)
    swim(4, 18.8, 21.5, gain=0.09, gap=0.5)

    # ------------------------------------------------------------------ секонд: луч читает бирку — и на миг всё ясно
    n("cl_sus", 62, 22.3, 2.4, vel=0.36, gain=0.15, attack=0.8, release=0.8, pan=-0.2, part="Clarinet")
    n("bcl_sus", 48, 22.6, 6.4, vel=0.34, gain=0.12, attack=1.6, release=1.6, pan=0.2, part="Bass clarinet")
    halo((74, 78, 81, 88, 94), 24.4, 3.8, 0.13, attack=1.0, release=1.4)
    run("harp", (62, 69, 74, 78, 81, 88), 24.5, 0.16, 0.16, vel=0.36, pan=-0.3, pan1=0.3, part="Harp", dur=2.4)
    for t, m, d in ((25.9, 78, .5), (26.4, 76, .3), (26.7, 81, .9), (27.6, 79, .3), (27.9, 78, 1.1)):
        n("cl_sus", m, t, d * 1.1, vel=0.38, gain=0.17, attack=0.05, release=0.4, pan=-0.1, part="Clarinet")

    # ------------------------------------------------------------------ намотка: оборот руки — оборот арпеджио; охват сжимается
    TURN = 2 * math.pi / 3.1
    t = 30.15
    while t < 40.7:
        x = min(1, max(0, (t - 30.2) / 10.4))
        ph = (t * 3.1) % (2 * math.pi)
        mid, wide = 63 + 9 * x, 30 * (1 - x) ** 1.15 + 3.2                    # от всей реки до катушки
        lad = ladder(SEVEN, 26, 100)
        m = min(lad, key=lambda q: abs(q - (mid + wide * math.sin(ph))))
        side = 0.75 * math.cos(ph) * (1 - 0.75 * x)
        n("harp", m, t, 0.5, vel=0.36 + 0.14 * x, gain=0.115 + 0.10 * x, pan=side, release=1.0, part="Harp")
        if math.sin(ph) > 0.55 and 0.12 < x:                                    # гребень подхватывают духовые
            hi = min(lad, key=lambda q: abs(q - (mid + 12 * (1 - x) + wide * math.sin(ph))))
            n("fl_sus" if int(t / TURN) % 2 else "cl_sus", max(62, min(92, hi)), t, 0.22, vel=0.4, gain=0.10 + 0.08 * x, attack=0.02, release=0.25, pan=-side,
              part="Flute" if int(t / TURN) % 2 else "Clarinet")
        t += TURN / 13 * (1 - 0.18 * x)
    for m, t0, g in ((48, 30.4, .20), (55, 32.4, .14), (66, 34.4, .13), (76, 36.4, .12)):     # свет наматывается — воздух густеет
        n("vc_sus" if m < 60 else "vla_sus", m, t0, 41.1 - t0, vel=0.34, gain=g, attack=2.2, release=0.9, pan=(m - 62) / 30, part="Strings")

    # ------------------------------------------------------------------ свет повисает: шесть голосов соскальзывают с верёвки
    for k, (m, b) in enumerate(((86, -2), (74, -3), (81, -2), (66, 0), (93, -2), (84, -3))):
        inst, _, _, prt = RAYS[k]
        t = 41.15 + 0.27 * k
        if inst == "harp":
            run(inst, (m + 6, m + 3, m), t, 0.16, 0.15, vel=0.38, pan=-0.6 + 0.24 * k, part=prt, release=1.6)
        else:
            n(inst, m, t, 2.3 - 0.12 * k, vel=0.38, gain=0.16 if k < 3 else 0.10, attack=0.07, release=0.9, bend=b, pan=-0.6 + 0.24 * k, part=prt)
    # ------------------------------------------------------------------ радуга проступает из-под лучей: из одной точки — во все семь звуков
    BLOOM = ((43.3, 1.0, .10), (44.15, 0.9, .28), (44.95, 0.8, .50), (45.65, 0.75, .75), (46.3, 2.0, 1.00))
    for t, d, w in BLOOM:
        for i, off in enumerate((-31, -19, -8, 0, 7, 14, 21)):
            if abs(i - 3) > 0.6 + 3 * w:
                continue
            m = min(ladder(SEVEN, 36, 96), key=lambda q: abs(q - (69 + off * w + (1 - w) * 2)))
            inst, prt = (("vc_sus", "Strings"), ("vc_sus", "Strings"), ("vla_sus", "Strings"), ("vla_sus", "Strings"), ("vln_sus", "Strings"), ("cl_sus", "Clarinet"), ("fl_sus", "Flute"))[i]
            m = max({"vc_sus": 36, "vla_sus": 50, "vln_sus": 57, "cl_sus": 60, "fl_sus": 62}[inst], m)
            n(inst, m, t + 0.03 * i, d * 1.12, vel=0.36 + 0.12 * w, gain=0.13 + 0.12 * w, attack=0.32 if w < 1 else 0.2, release=0.5 if w < 1 else 1.5, pan=(-0.8 + 1.6 * i / 6) * w, part=prt)
        if w > .4:
            n("hn_sus", 54 if w > .6 else 60, t, d * 1.05, vel=0.4, gain=0.17 * w, attack=0.25, release=0.8, pan=-0.2, part="Horn")
        run("harp", ladder(SEVEN, 69 - 33 * w, 69 + 24 * w)[::2], t, 0.045, 0.17, vel=0.42, pan=-0.6 * w, pan1=0.6 * w, part="Harp", release=1.4)

    # ------------------------------------------------------------------ шесть лучей висят и качаются — у каждого свой период
    HANG = ((90, 88, 86), (69, 72, 67), (78, 76, 74), (60, 64, 66), (94, 90, 93), (81, 79, 78))
    for k, ms in enumerate(HANG):
        w = 2.2 + 0.23 * k
        half = math.pi / w
        t, i = 46.5 + 0.35 * k, k
        while t < 58.2:
            wild = max(0.0, min(1.0, (t - 52.6) / 3.0))                    # «Корча радугу» → «скорчился и я»
            m = ms[(0, 1, 0, 2)[i % 4]]
            up = 1 if i % 2 else -1
            inst, prt = RAYS[k][0], RAYS[k][3]
            e = min(1, max(0.25, (58.6 - t) / 1.2))
            n(inst, m, t, half * 1.15, vel=0.38, gain=(0.15 if k not in (4, 5) else 0.09) * (0.8 + 0.35 * wild) * e, attack=0.0 if inst == "harp" else 0.12, release=0.4 if inst != "harp" else 1.6,
              bend=0.0 if inst == "harp" else up * (0.25 + 1.75 * wild), pan=-0.6 + 0.24 * k, part=prt)
            t += half
            i += 1
    for t, m, b in ((53.2, 50, 2.0), (54.9, 54, -3.0), (56.5, 49, 1.0)):       # скорчило и слушателя
        n("vc_sus", m, t, 1.9, vel=0.42, gain=0.20, attack=0.3, release=0.7, bend=b, pan=-0.3, part="Strings")
        n("bcl_sus", m - 10, t + 0.1, 1.8, vel=0.40, gain=0.17, attack=0.25, release=0.6, bend=-b * 0.6, pan=0.35, part="Bass clarinet")

    # ------------------------------------------------------------------ «В Планете»: луч бегает вокруг планеты на бирке
    ORB = 2 * math.pi / 4.2
    for j in range(4):
        for i, m in enumerate((74, 78, 81, 82, 76)):
            t = 58.62 + (j + i / 5) * ORB
            if t < 64.0:
                a = 2 * math.pi * i / 5
                n("celesta", m, t, 0.3, vel=0.36, gain=0.12, pan=0.55 * math.cos(a), release=0.8, part="Celesta")
                if j:
                    n("cl_stac", m - 12, t, 0.16, vel=0.32, gain=0.085, pan=-0.4 * math.cos(a), part="Clarinet")
    n("vc_harm", 62, 58.8, 5.0, vel=0.32, gain=0.10, attack=1.0, release=0.8, pan=-0.2, part="Halo")
    halo((74, 81), 59.6, 4.2, 0.07, attack=1.2, release=0.6)

    # ------------------------------------------------------------------ хрум: аккорд висит, и каждый укус отнимает у него голос
    bites = film["bites"][:4]
    CH = [("fl_sus", 88, "Flute"), ("cl_sus", 78, "Clarinet"), ("vln_harm", 93, "Halo"), ("vla_harm", 81, "Halo"), ("afl_sus", 70, "Alto flute")]
    t0 = 64.5
    for b in bites + [70.0]:
        for i, (inst, m, prt) in enumerate(CH):
            n(inst, m + 0, t0 + 0.02 * i, b - t0 + 0.02, vel=0.36, gain=0.13 if inst[:3] != "vln" else 0.08, attack=0.10 if t0 > 65 else 0.4, release=0.07 if b < 70 else 1.0, pan=-0.5 + 0.25 * i, part=prt)
        if b < 70:
            for m, inst in ((82, "vln_pizz"), (76, "vln_pizz"), (66, "vla_pizz"), (48, "vc_pizz")):       # свет вздрагивает
                n(inst, m, b, 0.2, vel=0.5, gain=0.15, part="Pizzicato", pan=0.3 if m > 70 else -0.2)
            gone = CH.pop(0 if len(CH) % 2 else -1)
            run("harp" if gone[1] < 85 else "fl_sus", [gone[1] - q for q in ((0, 2, 4, 6) if gone[1] < 85 else (0, 1, 2))], b + 0.06, 0.06, 0.12, vel=0.4, pan=0.3, part="Harp" if gone[1] < 85 else "Flute")
        t0 = b + 0.10

    # ------------------------------------------------------------------ «радуга без голубого»: G и A сползаются в один звук
    for (inst, m, prt, pn), up in zip((("fl_sus", 79, "Flute", -0.7), ("cl_sus", 81, "Clarinet", 0.7), ("vla_sus", 67, "Strings", -0.6), ("vla_sus", 69, "Strings", 0.6)), (1, -1, 1, -1)):
        g = 0.20 if inst[:3] != "vla" else 0.13
        n(inst, m, 70.9, 3.0, vel=0.38, gain=g * 0.8, attack=0.7, release=0.25, pan=pn, part=prt)
        n(inst, m, 73.75, 3.45, vel=0.42, gain=g, attack=0.18, release=0.12, bend=up, pan=pn * 0.7, part=prt)
        n(inst, 80 if m > 75 else 68, 77.1, 2.2, vel=0.40, gain=g * 0.8, attack=0.08, release=1.4, pan=pn * 0.15, part=prt)
    for t in (71.65, 72.45, 74.05, 74.85, 75.65):                             # варежка тычет в пиджак
        for m, inst, g in ((38, "vc_pizz", .20), (54, "vla_pizz", .12)):
            n(inst, m, t, 0.3, vel=0.46, gain=g, pan=0.35, part="Pizzicato")

    # ------------------------------------------------------------------ повесил свет: бельё на ветру — аккорды качаются целиком
    SWING = 2 * math.pi / 1.7
    lad = ladder(SIX, 40, 100)
    t, i = 78.15, 0
    PATH = (0, 1, 2, 1, 0, -1, 0, 1, 2, 3, 2)
    while t < 84.2:
        base = lad.index(56) + PATH[i % len(PATH)]
        for j, st in enumerate((0, 2, 5, 7, 10, 12)):                     # шесть полотен
            m = lad[base + st]
            inst = "vla_sus" if m < 68 else "vln_sus"
            n(inst, m, t + 0.018 * j, SWING / 4 * 1.2, vel=0.42, gain=0.135, attack=0.22, release=0.45, pan=-0.75 + 0.3 * j, part="Strings")
        run("harp", [lad[base + s] for s in (0, 2, 5, 7, 10, 12)][:: 1 if i % 2 == 0 else -1], t, 0.055, 0.13, vel=0.38, pan=-0.6 if i % 2 == 0 else 0.6, pan1=0.6 if i % 2 == 0 else -0.6, part="Harp", release=1.6)
        t += SWING / 4 * (1.0 + 0.10 * (i % 2))
        i += 1
    n("hn_sus", 56, 78.2, 3.0, vel=0.38, gain=0.13, attack=0.8, release=0.8, pan=0.2, part="Horn")
    n("hn_sus", 58, 81.2, 3.1, vel=0.38, gain=0.13, attack=0.6, release=0.9, pan=0.2, part="Horn")

    # ------------------------------------------------------------------ свет озирается; потом заглянул в лицо — и всё ясно
    for k, g in ((0, .16), (1, .16), (2, .14), (3, .13), (4, .08), (5, .09)):
        swim(k, 84.7 + 0.45 * k, 91.0, gain=g, gap=0.42 + 0.03 * k, reach=0.5)
    halo((74, 80, 84, 90, 94, 100), 88.9, 2.7, 0.15, attack=0.9, release=1.0)
    for i, m in enumerate((56, 62, 66, 72, 78, 82)):
        n("vln_trem" if m > 60 else "vla_sus", m, 88.95 + 0.06 * i, 2.7, vel=0.34, gain=0.11, attack=0.9, release=0.9, pan=-0.6 + 0.24 * i, part="Strings")
    run("harp", ladder(SIX, 44, 98), 89.35, 0.03, 0.15, vel=0.42, pan=-0.6, pan1=0.6, part="Harp", release=1.6)
    for t, m in ((89.85, 96), (90.35, 90), (90.95, 100)):
        n("celesta", m, t, 0.6, vel=0.34, gain=0.09, pan=rng.uniform(-0.5, 0.5), release=1.2, part="Celesta")

    # ------------------------------------------------------------------ «слишком весело»: пляска и смех
    def low(k, t):
        h = where(k, t)
        return 9 if h is None else h[1]
    for k in range(6):
        last = 0
        for i in range(int(91.9 * 30), int(98.2 * 30)):                     # нота там, где луч оттолкнулся от льда
            t = i / 30
            if low(k, t) < low(k, t - 1 / 15) and low(k, t) <= low(k, t + 1 / 15) and low(k, t) < 2 and t - last > 0.24:
                h = where(k, t)
                lad5 = ladder(FIVE, 54, 92)
                m = lad5[(k * 4 + int(6 * (0.5 + h[1])) + int(t * 1.7)) % len(lad5)]
                inst = ("fl_stac", "vla_pizz", "cl_stac", "harp", "vln_pizz", "vc_pizz")[k]
                lo, hi = {"fl_stac": (68, 92), "vla_pizz": (54, 75), "cl_stac": (58, 82), "harp": (54, 87), "vln_pizz": (66, 87), "vc_pizz": (42, 63)}[inst]
                while m < lo:
                    m += 12
                while m > hi:
                    m -= 12
                g = {"vla_pizz": .16, "vln_pizz": .15, "vc_pizz": .19}.get(inst, .17)
                n(inst, m, t, 0.18, vel=0.5, gain=g, pan=pan_of(k, t), release=0.3, part="Pizzicato" if "pizz" in inst else RAYS[k][3])
                last = t
    for j, t in enumerate((92.6, 93.3, 94.0, 95.4, 96.0, 96.6)):              # смех — по кадрам
        top = (85, 87, 90, 87, 90, 92)[j]
        ms = [q for q in ladder(FIVE, top - 12, top)][::-1]
        for i in range(5 + j % 3):
            hi_ = i % 2 == 0
            n("fl_stac" if j % 2 == 0 else "cl_stac", (ms[i // 2] if j % 2 == 0 else ms[i // 2] - 12) - (0 if hi_ else 2 if (ms[i // 2] - 2) % 12 in FIVE else 3), t + i * 0.088, 0.09, vel=0.52 - 0.03 * i, gain=0.14 - 0.011 * i,
              pan=-0.4 + 0.16 * j, part="Flute" if j % 2 == 0 else "Clarinet")
    run("harp", ladder(FIVE, 54, 94), 97.45, 0.052, 0.13, vel=0.46, pan=-0.4, pan1=0.5, part="Harp", swell=0.7)

    # ------------------------------------------------------------------ масса покоя: мир стоит, свет скользит без атак
    GL = ((98.45, 3.3, 90, -2), (99.1, 3.2, 80, 2), (100.3, 3.4, 94, -2), (101.5, 3.4, 82, 2), (102.5, 3.0, 88, 2), (103.5, 2.0, 92, -2))
    for j, (t, d, m, b) in enumerate(GL):
        n("vln_harm" if m > 84 else "vla_harm", m, t, d, vel=0.32, gain=0.17, attack=1.0, release=1.1, bend=b, pan=-0.6 + 0.24 * j, part="Halo")
    for t, d, m, b, inst in ((98.7, 2.6, 76, 2, "fl_sus"), (100.6, 2.4, 70, -2, "cl_sus"), (102.0, 2.5, 80, -2, "fl_sus"), (103.3, 2.1, 72, 2, "afl_sus")):
        n(inst, m, t, d, vel=0.32, gain=0.15, attack=0.8, release=0.8, bend=b, pan=pan_of(int(t) % 6, t) * 0.8, part={"fl_sus": "Flute", "cl_sus": "Clarinet", "afl_sus": "Alto flute"}[inst])

    # ------------------------------------------------------------------ бантик: шесть росчерков — один узел
    for i, b in enumerate(film["bites"][4:]):
        n("vla_pizz", (66, 64, 62, 60)[i], b, 0.2, vel=0.46, gain=0.13, pan=0.2, part="Pizzicato")
        n("cl_sus", (78, 76, 74, 72)[i], b + 0.08, 0.55, vel=0.34, gain=0.11, attack=0.04, release=0.12 if i < 3 else 0.5, pan=-0.2, part="Clarinet")
    KNOT = (80, 60, 74, 66, 88, 82)                                         # C D E F♯ G♯ B♭, по звуку на луч
    for k, m in enumerate(KNOT):
        inst, _, _, prt = RAYS[k]
        t = 108.72 + 0.25 * k
        up = ladder(SIX, m - 14, m + 9)
        i = up.index(m)
        loop = [up[max(0, i - 4)], up[max(0, i - 2)], up[min(len(up) - 1, i + 1)], up[min(len(up) - 1, i + 3)], up[min(len(up) - 1, i + 2)], up[i]]     # петля: вверх, через и назад
        if inst == "harp":
            run(inst, loop + [m - 12, m], t, 0.13, 0.17, vel=0.42, pan=-0.6 + 0.24 * k, part=prt, release=2.2)
        else:
            run(inst, loop[:-1], t, 0.13, 0.17 if k < 3 else 0.12, vel=0.40, pan=-0.7 + 0.28 * k, pan1=-0.1 + 0.04 * k, part=prt, release=0.2)
            n(inst, m, t + 0.65, 113.9 - t - 0.65 + 0.35 * k, vel=0.40, gain=0.17 if k < 3 else 0.12, attack=0.06, release=1.6, pan=-0.35 + 0.14 * k, part=prt)
    for t in (110.35, 111.55):                                               # затянул
        run("harp", ladder(SIX, 56, 90)[:: 1 if t < 111 else -1], t, 0.028, 0.11, vel=0.42, pan=-0.5, pan1=0.5, part="Harp", release=1.4)
    for m, inst, g in ((44, "vc_sus", .15), (54, "vla_sus", .12), (62, "vla_sus", .11)):
        n(inst, m, 111.0, 4.6, vel=0.36, gain=g, attack=1.6, release=2.2, pan=(m - 52) / 24, part="Strings")

    # ------------------------------------------------------------------ петля: отходим; бант дрожит, и снова ветер
    t = 114.6
    while t < 121.6:                                                         # дрожь банта — трель, что редеет
        x = (t - 114.6) / 7.0
        for i in range(4):
            n("fl_sus", 80 if i % 2 else 82, t + 0.095 * i, 0.13, vel=0.30, gain=0.115 * (1 - 0.6 * x), attack=0.015, release=0.16, pan=0.08, part="Flute")
        t += 1.05 + 0.55 * x
    for t, m in ((115.2, 74), (117.0, 78), (118.9, 72), (120.7, 76)):
        n("harp", m, t, 1.0, vel=0.32, gain=0.10, pan=rng.uniform(-0.4, 0.4), release=2.0, part="Harp")
    halo((74, 80, 88), 116.2, 3.4, 0.075, attack=1.4, release=2.4)

    # выровнять ноты: у записей разных высот громкость расходится до 20 дБ (замер — levels.json)
    levels = json.load(open(os.path.join(HERE, "levels.json")))
    for e in p.events:
        if e["kind"] == "note" and e["inst"] in levels:
            tab = levels[e["inst"]]
            near = min(tab, key=lambda a: abs(float(a) - e["midi"]))
            e["gain"] *= 10 ** (tab[near] / 20)
            e["gain"] *= 1.45 if 91.9 <= e["t"] < 98.3 else 1.5 if 98.4 <= e["t"] < 105.4 else 1.0
    p.meta["length"] = LEN
    p.meta["reverb_seconds"] = 3.4
    p.meta["sends"] = {"wind": 0.10, "snow": 0.16, "ice": 0.42, "glass": 0.24}
    p.meta["gains"] = {"wind": 0.0, "snow": 0.0, "ice": 0.0, "glass": 0.0}
    return p
