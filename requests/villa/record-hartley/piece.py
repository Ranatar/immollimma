#!/usr/bin/env python3
"""Villa Aureliana — пластинка Хартли: «Fields Above Huddersfield», английская пасторальная хоровая прелюдия.

Дорийский соль, 3/4, ♩ = 58, ≈ 2:40. Валторна поёт тему «горизонта»: ход вверх на дорийскую сексту и долгий звук,
затем спуск по ступеням. Гармония — гимн параллельными трезвучиями (дорийская IV — до мажор, VII — фа мажор).
Форма: вступление (пустые квинты, хор вполголоса) — A (валторна, два предложения) — B (хор поёт обращённый ход
в си-бемоль мажоре, отвечает валторна, полукаданс на ре мажоре) — A′ (тема у скрипок и валторны в две октавы,
хор гармонией) — кода (IV–i, долгий соль минор).
Сквозной процесс — горизонт раздвигается: бас от раздела к разделу опускается, верхний голос поднимается.
Запись — шеллак-78 1950-х: моно, 100–7000 Гц, лёгкий треск.

    python3 -m kit run requests/villa/record-hartley/piece.py --parts
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from kit.events import Piece  # noqa: E402
from villa import Voicer, bass_note, check, parse  # noqa: E402

BPM = 58
SPB = 60 / BPM
M = 3

# тема A: (такт → [(доля, длит., midi)]), звучащая высота валторны (соль малой — 55)
A = [[(0, 1, 55), (1, 2, 64)], [(0, 1, 62), (1, 1, 60), (2, 1, 62)], [(0, 2, 58), (2, 1, 57)], [(0, 3, 55)],
     [(0, 1, 55), (1, 2, 64)], [(0, 1, 65), (1, 1, 67), (2, 1, 65)], [(0, 2, 64), (2, 1, 62)], [(0, 3, 60)],
     [(0, 1, 60), (1, 2, 67)], [(0, 1, 69), (1, 1, 67), (2, 1, 65)], [(0, 1, 64), (1, 1, 62), (2, 1, 60)],
     [(0, 3, 62)],
     [(0, 1, 55), (1, 2, 64)], [(0, 1, 62), (1, 1, 60), (2, 1, 58)], [(0, 2, 57), (2, 1, 58)], [(0, 3, 55)]]
HA = ["Gm", "Bb", "Gm", "Gm", "C", "F", "C", "C", "C", "F", "C", "Dm", "C", "Bb", "F", "Gm"]
# B: хор — обращённый ход (вниз на сексту, затем подъём), си-бемоль мажор; ответ валторны и полукаданс на ре
B = [[(0, 1, 70), (1, 2, 62)], [(0, 1, 63), (1, 1, 65), (2, 1, 67)], [(0, 2, 65), (2, 1, 63)], [(0, 3, 62)],
     [(0, 1, 70), (1, 2, 74)], [(0, 1, 72), (1, 1, 70), (2, 1, 69)], [(0, 2, 67), (2, 1, 65)], [(0, 3, 65)]]
HB = ["Bb", "Eb", "F", "Bb", "Bb", "F", "Eb", "F"]
B2 = [[(0, 1, 55), (1, 2, 64)], [(0, 3, 62)], [(0, 1, 60), (1, 1, 58), (2, 1, 57)], [(0, 3, 57)]]
HB2 = ["C", "Bb", "F", "D"]


class R:
    def __init__(self):
        self.p = Piece("«Fields Above Huddersfield» (пластинка Хартли)", bpm=BPM, meter=(3, 4), key="G dorian",
                       seed=51)
        self.p.meta["sends"] = {"strings": 0.45, "brass": 0.4, "choir": 0.55}
        self.v = Voicer((50, 55, 58), lo=40)
        self.mel, self.har = [], []

    def n(self, inst, m, beat, dur, part, **kw):
        kw.setdefault("release", 0.9)
        return self.p.note(inst, m, 0.6 + beat * SPB, dur * SPB, part=part, **kw)

    def section(self, bar0, tune, harm, lead, *, octave=0, top_voice=None, choir=True, bass_lo=36, gain=0.5,
                vel=0.52, pad_gain=0.22, double=None):
        for i, (bar, ch) in enumerate(zip(tune, harm)):
            t = (bar0 + i) * M
            for b, d, m in bar:
                self.n(lead, m + octave, t + b, d * 0.97, "Melodia", vel=vel + 0.05 * (d >= 2), gain=gain,
                       attack=0.1)
                if double:
                    self.n(double[0], m + octave + double[1], t + b, d * 0.97, "Raddoppio", vel=vel, gain=double[2],
                           attack=0.12)
                self.mel.append((t + b, d, m + octave))
            r, bs, pcs = parse(ch)
            lo = min(m for _, _, m in bar) + octave
            for m in self.v(pcs, lo - 2):
                self.n("vla_sus" if m >= 52 else "vc_sus", m, t, 3, "Archi", vel=0.36, gain=pad_gain, attack=0.4,
                       release=0.7)
            bass = bass_note(bs, bass_lo, bass_lo + 11)
            self.n("cb_sus", bass, t, 3, "Bassi", vel=0.42, gain=0.34, attack=0.3)
            self.n("vc_sus", bass + 12, t, 3, "Bassi", vel=0.38, gain=0.2, attack=0.3)
            if choir:
                hum = sorted(self.v.prev)[-2:]
                for m in hum:
                    self.n("choir", m, t, 3, "Coro", vel=0.3, gain=0.2, attack=0.6)
            self.har.append((t, 3, ch))


def build(ctx):
    o = R()
    p = o.p
    # вступление: пустые квинты соль–ре, хор вполголоса, четыре такта
    p.mark(0.6, "Вступление")
    for i in range(4):
        o.n("cb_sus", 43, i * M, 3, "Bassi", vel=0.4, gain=0.3, attack=0.8)
        o.n("vc_sus", 50, i * M, 3, "Archi", vel=0.34, gain=0.22, attack=0.8)
        o.n("choir", 55 if i % 2 == 0 else 57, i * M, 3, "Coro", vel=0.28, gain=0.18, attack=1.0)
    p.mark(0.6 + 4 * M * SPB, "A: валторна")
    o.section(4, A, HA, "hn_sus", bass_lo=36)
    p.mark(0.6 + 20 * M * SPB, "B: хор, си-бемоль мажор")
    o.v.prev = [53, 58, 62]
    o.section(20, B, HB, "choir", choir=False, bass_lo=34, gain=0.42, vel=0.45, pad_gain=0.24)
    o.section(28, B2, HB2, "hn_sus", bass_lo=34)
    p.mark(0.6 + 32 * M * SPB, "A′: скрипки и валторна")
    o.v.prev = [48, 55, 58]
    o.section(32, A, HA, "vln_sus", octave=12, bass_lo=31, gain=0.4, vel=0.5,
              double=("hn_sus", -12, 0.34))
    # кода: дорийская IV – i, долгий соль минор; валторна напоследок — ход на сексту
    p.mark(0.6 + 48 * M * SPB, "Кода")
    for i, ch in enumerate(["C", "C", "Gm", "Gm"]):
        r, bs, pcs = parse(ch)
        t = (48 + i) * M
        for m in o.v(pcs, 66):
            o.n("vla_sus" if m >= 52 else "vc_sus", m, t, 3.2, "Archi", vel=0.33, gain=0.2, attack=0.6)
            o.n("choir", m, t, 3.2, "Coro", vel=0.28, gain=0.18, attack=0.8)
        o.n("cb_sus", bass_note(bs, 31, 42), t, 3.2, "Bassi", vel=0.4, gain=0.32, attack=0.5)
    o.n("hn_sus", 55, 48 * M, 1, "Melodia", vel=0.48, gain=0.45, attack=0.1)
    o.n("hn_sus", 64, 48 * M + 1, 5, "Melodia", vel=0.5, gain=0.45, attack=0.15)
    o.n("hn_sus", 62, 50 * M, 6.5, "Melodia", vel=0.44, gain=0.4, attack=0.2, release=2.0)
    for w in check(o.mel, o.har, beats_strong=(0,), meter=M, label="Хартли"):
        print("!", w)
    p.balance(BAL)
    p.meta["length"] = 0.6 + 52 * M * SPB + 4
    p.meta["post"] = [{"kind": "archive", "points": [
        {"t": 0, "lp": 7000, "hp": 100, "width": 0.0, "crackle": 0.35, "hiss": -46}]}]
    return p


# замер --parts без баланса: мелодия −30.6, удвоение −32.9, фон −43.1, бас −45.4, хор −47.5 LUFS
BAL = {"Bassi": +13, "Archi": +6, "Coro": +8, "Raddoppio": -2}
