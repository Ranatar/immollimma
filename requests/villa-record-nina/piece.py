#!/usr/bin/env python3
"""Villa Aureliana — пластинка Нины: «Колыбельная для машинки».

Натуральный ля минор, 6/8, ♪ = 144 (♩. = 48), ≈ 2:20. Пиццикато печатают: шесть ударов на такт, неровно, как
пальцы; через такт — звонок каретки (челеста). Кларнет поёт колыбельную, которая всякий раз вступает на вторую
восьмую — с опозданием, как перевод за оригиналом. Ленинградская сдержанность: гармония простая, без «бриллиантов».
Форма: машинка одна — A (кларнет, два предложения) — B (до мажор: челеста ведёт, кларнет держит подголосок; машинка
сбивается на восьмую) — машинка одна, неровно — A′ (кларнет и скрипки пиццикато в унисон головы фразы; машинка
снова в такт) — кода (звонок, долгое ля).
Сквозной процесс — машинка: ровно → сбивается → находит себя.
Запись — винил «Мелодии» 1970-х: узкое стерео, 60–12000 Гц, лёгкий треск.

    python3 -m kit run requests/villa-record-nina/piece.py --parts
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "villa-common"))
from kit.events import Piece  # noqa: E402
from villa import bass_note, check, parse  # noqa: E402

E8 = 60 / 144  # восьмая
M = 6
A = [[(1, 2, 76), (3, 1, 74), (4, 2, 72)], [(0, 3, 71), (3, 3, 69)], [(1, 2, 72), (3, 1, 71), (4, 2, 69)],
     [(0, 4, 67), (4, 2, 64)],
     [(1, 2, 76), (3, 1, 74), (4, 2, 76)], [(0, 3, 74), (3, 3, 72)], [(1, 2, 71), (3, 1, 72), (4, 2, 74)],
     [(0, 6, 76)],
     [(1, 2, 76), (3, 1, 74), (4, 2, 72)], [(0, 3, 71), (3, 3, 69)], [(1, 2, 77), (3, 1, 76), (4, 2, 74)],
     [(0, 3, 72), (3, 3, 71)],
     [(1, 2, 69), (3, 1, 71), (4, 2, 72)], [(0, 3, 74), (3, 3, 71)], [(1, 2, 72), (3, 2, 71), (5, 1, 67)],
     [(0, 6, 69)]]
HA = [("Am",), ("Em", "Am"), ("F", "G"), ("C",), ("Am",), ("Dm", "Am"), ("Em", "C"), ("Em",),
      ("Am",), ("Em", "Am"), ("Dm", "C"), ("Am", "Em"), ("F", "G"), ("Dm", "Em"), ("Am", "Em"), ("Am",)]
B = [[(0, 1, 79), (1, 1, 76), (2, 1, 79), (3, 3, 84)], [(0, 1, 83), (1, 1, 81), (2, 1, 79), (3, 3, 81)],
     [(0, 1, 77), (1, 1, 74), (2, 1, 77), (3, 3, 81)], [(0, 3, 79), (3, 3, 76)],
     [(0, 1, 76), (1, 1, 72), (2, 1, 76), (3, 3, 81)], [(0, 1, 79), (1, 1, 77), (2, 1, 76), (3, 3, 74)],
     [(0, 1, 72), (1, 1, 74), (2, 1, 76), (3, 3, 77)], [(0, 6, 76)]]
HB = [("C",), ("G", "F"), ("Dm",), ("G", "C"), ("Am",), ("C", "Dm"), ("Am", "F"), ("E",)]


class R:
    def __init__(self):
        self.p = Piece("«Колыбельная для машинки» (пластинка Нины)", bpm=144, meter=(6, 8), key="A minor", seed=61)
        self.p.meta["sends"] = {"strings": 0.3, "winds": 0.32, "perc": 0.3}
        self.mel, self.har = [], []
        self.rng = self.p.rng

    def n(self, inst, m, e, dur, part, **kw):
        kw.setdefault("release", 0.5)
        return self.p.note(inst, m, 0.6 + e * E8, dur * E8, part=part, **kw)

    def chords(self, bar0, harm):
        out = []
        for i, hs in enumerate(harm):
            for k, h in enumerate(hs):
                out.append(((bar0 + i) * M + k * (M // len(hs)), M // len(hs), h))
        return out

    def typing(self, bar0, harm, *, shift=0, sparse=0.0, gain=0.4, bell=True):
        """шесть ударов на такт по звукам аккорда; shift — сбиться на восьмую; звонок через такт"""
        for t, d, h in self.chords(bar0, harm):
            r, bs, pcs = parse(h)
            tones = sorted(m for m in range(55, 69) if m % 12 in pcs)
            for k in range(d):
                if self.rng.random() < sparse:
                    continue
                jitter = (self.rng.random() - 0.5) * 0.12
                m = tones[(k * 2 + (t // M)) % len(tones)]
                inst = "vla_pizz" if k % 2 else "vln_pizz"
                self.n(inst, m, t + k + shift + jitter, 0.8, "Macchina (pizz.)", vel=0.48 + 0.08 * (k == 0),
                       gain=gain)
            if d:
                self.n("vc_pizz", bass_note(bs, 36, 47), t, 2.5, "Bassi (pizz.)", vel=0.52, gain=0.42)
                if t % M == 0:
                    self.n("cb_pizz", bass_note(bs, 28, 39), t, 2.5, "Bassi (pizz.)", vel=0.5, gain=0.4)
        if bell:
            for i in range(len(harm)):
                if i % 2 == 1:
                    self.n("celesta", 93, (bar0 + i) * M + 5.2 + shift, 2, "Campanello", vel=0.42, gain=0.25)
        return self.chords(bar0, harm)

    def tune(self, bar0, tune, inst, part, *, gain=0.46, vel=0.5, octave=0, double=None):
        for i, bar in enumerate(tune):
            for b, d, m in bar:
                t = (bar0 + i) * M + b
                self.n(inst, m + octave, t, d * 0.95, part, vel=vel + 0.04 * (d >= 3), gain=gain, attack=0.06)
                if double and b <= 2:
                    self.n(double, m + octave, t, 0.8, "Testa (pizz.)", vel=0.5, gain=0.3)
                self.mel.append((t, d, m + octave))


def build(ctx):
    o = R()
    p = o.p
    p.mark(0.6, "Машинка")
    o.har += o.typing(0, [("Am",), ("Am",), ("Dm",), ("Em",)])
    p.mark(0.6 + 4 * M * E8, "A")
    o.har += o.typing(4, HA)
    o.tune(4, A, "cl_sus", "Clarinetto")
    p.mark(0.6 + 20 * M * E8, "B: до мажор, челеста")
    o.har += o.typing(20, HB, shift=1, sparse=0.25, gain=0.32)
    o.tune(20, B, "celesta", "Celesta (melodia)", gain=0.4, vel=0.5)
    # подголосок кларнета в B — долгие звуки аккорда ниже челесты
    for t, d, h in o.chords(20, HB):
        r, bs, pcs = parse(h)
        m = min((x for x in range(62, 72) if x % 12 in pcs), key=lambda x: abs(x - 66))
        o.n("cl_sus", m, t, d * 0.95, "Clarinetto", vel=0.4, gain=0.3, attack=0.3)
    p.mark(0.6 + 28 * M * E8, "Машинка сбивается")
    o.har += o.typing(28, [("Am",), ("Dm",), ("Em",), ("E",)], shift=1, sparse=0.45, gain=0.34)
    p.mark(0.6 + 32 * M * E8, "A′")
    o.har += o.typing(32, HA, gain=0.42)
    o.tune(32, A, "cl_sus", "Clarinetto", vel=0.54, gain=0.5, double="vln_pizz")
    p.mark(0.6 + 48 * M * E8, "Кода")
    o.har += o.typing(48, [("Am",), ("Am",)], sparse=0.3, gain=0.3, bell=False)
    o.n("celesta", 93, 49 * M + 4, 3, "Campanello", vel=0.45, gain=0.3)
    o.n("cl_sus", 69, 48 * M + 1, 10, "Clarinetto", vel=0.42, gain=0.36, attack=0.2, release=1.5)
    for w in check(o.mel, o.har, beats_strong=(0, 3), meter=M, label="Нина"):
        print("!", w)
    p.balance(BAL)
    p.meta["length"] = 0.6 + 50 * M * E8 + 4
    p.meta["post"] = [{"kind": "archive", "points": [
        {"t": 0, "lp": 12000, "hp": 60, "width": 0.5, "crackle": 0.15, "hiss": -52}]}]
    return p


# замер --parts без баланса: кларнет −24.2, бас −39.0, машинка −41.6, челеста −45.7, головы −46.1, звонок −50.5
BAL = {"Bassi (pizz.)": +12, "Macchina (pizz.)": +9, "Celesta (melodia)": +18, "Testa (pizz.)": +8, "Campanello": +12}
