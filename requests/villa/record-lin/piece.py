#!/usr/bin/env python3
"""Villa Aureliana — пластинка Лин: «Доска без края».

Пентатоника, 4/4, ♩ = 63, ≈ 2:40. Флейта ходит, как фигура по доске: три шага и пауза. Вибрафон держит созвучия
самой пентатоники (в ней нет полутонов — ни один звук не трёт другой), арфа флажолетами отмечает паузы,
струнные флажолеты — снег за окном поезда, виолончель — земля.
Форма: вступление — A (ля: флейта) — B (на кварту дальше, ре: ходит арфа, флейта отвечает) — C (ещё на кварту,
соль: высоко, флажолеты) — A′ (снова ля: у доски нет края, путь вернулся туда, откуда начался; все вместе) — кода.
Минор слышен от малой терции: опоры мелодии — тоника и малая терция над ней (гипотеза о пентатонике в taste.md).
Сквозной процесс — каждый раздел на кварту дальше, а последний оказывается первым.
Запись — цифровая 2010-х: стерео, без шума.

    python3 -m kit run requests/villa/record-lin/piece.py --parts
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from kit.events import Piece  # noqa: E402

SPB = 60 / 63
PENT = (0, 3, 5, 7, 10)  # минорная пентатоника от тоники
# фразы — три шага и пауза: (смещение начала по ступеням, направления трёх шагов)
WALK = [(0, (0, 1, 1)), (1, (0, 1, 1)), (2, (0, -1, 1)), (1, (0, 1, 1)), (3, (0, -1, -1)), (2, (0, 1, -1)),
        (0, (0, 1, 1)), (2, (0, 1, 1)), (4, (0, -1, -1)), (3, (0, -1, -1)), (1, (0, 1, -1)), (0, (0, -1, 1))]


def deg(root, k):
    """k-я ступень пентатоники от root (k может быть отрицательной)"""
    o, i = divmod(k, 5)
    return root + 12 * o + PENT[i]


class R:
    def __init__(self):
        self.p = Piece("«Доска без края» (пластинка Лин)", bpm=63, meter=(4, 4), key="A minor pentatonic", seed=81)
        self.p.meta["sends"] = {"winds": 0.45, "perc": 0.5, "harp": 0.55, "strings": 0.5}
        self.p.meta["reverb_seconds"] = 3.8

    def n(self, inst, m, beat, dur, part, **kw):
        kw.setdefault("release", 0.9)
        return self.p.note(inst, m, 0.6 + beat * SPB, dur * SPB, part=part, **kw)

    def walk(self, bar0, bars, root, inst, part, *, base=0, gain=0.46, vel=0.5, answer=None):
        for i in range(bars):
            off, dirs = WALK[(i + base) % len(WALK)]
            k = off
            t = (bar0 + i) * 4
            notes = []
            for s, d in enumerate(dirs):
                k += d
                m = deg(root, k)
                notes.append(m)
                self.n(inst, m, t + s, 0.92, part, vel=vel + 0.04 * (s == 2), gain=gain, attack=0.04)
            # пауза: арфа флажолетом отмечает её — звуком, на котором фраза остановилась, двумя октавами выше
            self.n("harp", notes[-1] + 12, t + 3.05, 0.9, "Arpa (flag.)", vel=0.35, gain=0.2)
            if answer and i % 2 == 1:  # ответ флейты в паузе — тот же шаг в обратную сторону, на октаву выше
                self.n(answer, notes[-1] + 12 - (notes[-1] - notes[-2]), t + 3.1, 0.85, "Risposta", vel=0.44,
                       gain=0.3, attack=0.05)

    def field(self, bar0, bars, root):
        """созвучия пентатоники: m7 (тоника), 7sus4 (кварта выше), 6 (от малой терции) — по два такта"""
        shapes = [(0, 3, 7, 10, 14), (5, 10, 12, 15, 19), (3, 7, 10, 12, 15)]
        for i in range(0, bars, 2):
            sh = shapes[(i // 2) % 3]
            t = (bar0 + i) * 4
            for j, x in enumerate(sh):
                self.n("vibes", root - 12 + x, t + 0.03 * j, 7.6, "Vibrafono", vel=0.38, gain=0.26)
            self.n("vc_sus", root - 24 + (5 if sh[0] == 5 else 3 if sh[0] == 3 else 0) + (12 if root < 60 else 0),
                   t, 8, "Violoncello", vel=0.3, gain=0.22, attack=1.2, release=1.5)


def build(ctx):
    o = R()
    p = o.p
    A, D, G = 69, 62, 67  # ля, ре (на кварту дальше), соль (ещё на кварту)
    p.mark(0.6, "Вступление")
    o.field(0, 4, A)
    for k, b in enumerate((1.5, 5.5, 9.5, 13.5)):
        o.n("harp", deg(A, k) + 12, b, 1.2, "Arpa (flag.)", vel=0.36, gain=0.22)
    p.mark(0.6 + 16 * SPB, "A: ля")
    o.field(4, 12, A)
    o.walk(4, 12, A, "fl_vib", "Flauto")
    p.mark(0.6 + 64 * SPB, "B: ре — на кварту дальше")
    o.field(16, 10, D)
    o.walk(16, 10, D + 12 if D + 12 <= 79 else D, "harp", "Arpa (cammino)", base=3, gain=0.42, answer="fl_vib")
    p.mark(0.6 + 104 * SPB, "C: соль — ещё на кварту")
    o.field(26, 8, G)
    for i in range(0, 8, 2):  # снег: струнные флажолеты, долгие, высоко
        o.n("vln_harm", G + 24 + (0, 3, 7, 10)[i // 2 % 4], (26 + i) * 4, 8, "Armonici", vel=0.32, gain=0.18,
            attack=1.5, release=2.0)
    o.walk(26, 8, G + 12, "fl_vib", "Flauto", base=6, gain=0.42, vel=0.46)
    p.mark(0.6 + 136 * SPB, "A′: снова ля — у доски нет края")
    o.field(34, 8, A)
    o.walk(34, 8, A, "fl_vib", "Flauto", base=0)
    o.walk(34, 8, A - 12, "harp", "Arpa (cammino)", base=0, gain=0.3)
    # кода: три шага и пауза — и пауза остаётся
    p.mark(0.6 + 168 * SPB, "Кода")
    for s, m in enumerate((69, 72, 74)):
        o.n("fl_vib", m, 168 + s * 1.3, 1.2, "Flauto", vel=0.44, gain=0.4, attack=0.05)
    for j, x in enumerate((0, 3, 7, 10, 14)):
        o.n("vibes", A - 12 + x, 168 + 0.03 * j, 9, "Vibrafono", vel=0.36, gain=0.24)
    o.n("vc_sus", 45, 168, 9, "Violoncello", vel=0.3, gain=0.2, attack=1.0, release=2.0)
    p.balance(BAL)
    p.meta["length"] = 0.6 + 178 * SPB
    return p


# замер --parts без баланса: флейта −24.5, ответ −24.9, арфа-шаги −34.2, флажолеты арфы −42.5, виолончель −45.5,
# флажолеты струнных −51.1, вибрафон −53.1
BAL = {"Risposta": -7, "Arpa (cammino)": +8, "Arpa (flag.)": +7, "Violoncello": +13, "Armonici": +16, "Vibrafono": +21}
