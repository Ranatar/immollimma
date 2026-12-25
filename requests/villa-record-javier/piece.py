#!/usr/bin/env python3
"""Villa Aureliana — пластинка Хавьера: «Sardana de l'aixeta» (сардана крана) для маленькой коблы.

Лидийский фа, 6/8, ♩. = 66, ≈ 2:30. Гобой играет за тенору, флейта — за флабиоль, труба и тромбон — медь коблы,
арфа — за гитару и тамбури: она отбивает ячейку Хавьера, стук крана «тук, тук-тук, тук, тук… тук-тук».
Форма сарданы: вступление флабиоля (флейта и стук арфы) — «курты» (короткие шаги: тема гобоя, два раза, второй — с
трубой) — «льяргы» (длинные шаги: медь, до мажор, широко) — переход (стук крана в пиццикато, флейта сверху) —
«курты» ещё раз, ярче — «контрапунт»: один долгий аккорд и стук напоследок.
Сквозной процесс — кобла собирается: от одной флейты со стуком к полному составу и обратно к стуку.
Солнечно, но без открытки: андалузской каденции и испанских штампов нет — Каталония, не Андалусия.
Запись — компакт-диск 1990-х: стерео, без шума.

    python3 -m kit run requests/villa-record-javier/piece.py --parts
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "villa-common"))
from kit.events import Piece  # noqa: E402
from villa import Voicer, bass_note, check, parse  # noqa: E402

E8 = 60 / 66 / 3  # восьмая при ♩. = 66
M = 6
KNOCK = [0, 1, 1.5, 2, 3, 5, 6]  # тук, тук-тук, тук, тук… тук-тук — в восьмых

A = [[(0, 2, 72), (2, 1, 77), (3, 2, 81), (5, 1, 79)], [(0, 3, 77), (3, 2, 79), (5, 1, 81)],
     [(0, 2, 83), (2, 1, 84), (3, 2, 81), (5, 1, 79)], [(0, 6, 77)],
     [(0, 2, 72), (2, 1, 74), (3, 2, 76), (5, 1, 77)], [(0, 3, 79), (3, 3, 76)],
     [(0, 2, 74), (2, 1, 76), (3, 2, 77), (5, 1, 79)], [(0, 6, 72)],
     [(0, 2, 72), (2, 1, 77), (3, 2, 81), (5, 1, 79)], [(0, 3, 84), (3, 2, 83), (5, 1, 81)],
     [(0, 2, 79), (2, 1, 77), (3, 2, 76), (5, 1, 74)], [(0, 3, 74), (3, 3, 79)],
     [(0, 2, 81), (2, 1, 79), (3, 2, 77), (5, 1, 76)], [(0, 3, 74), (3, 3, 83)],
     [(0, 2, 84), (2, 1, 83), (3, 2, 81), (5, 1, 79)], [(0, 6, 77)]]
HA = [("F",), ("F", "C"), ("G/F", "F"), ("F",), ("C",), ("C",), ("G", "F"), ("C",),
      ("F",), ("F", "G"), ("C",), ("G",), ("F",), ("G",), ("C", "F"), ("F",)]
B = [[(0, 3, 67), (3, 3, 72)], [(0, 6, 71)], [(0, 3, 69), (3, 3, 65)], [(0, 6, 67)],
     [(0, 3, 67), (3, 3, 74)], [(0, 3, 72), (3, 3, 71)], [(0, 3, 69), (3, 3, 67)], [(0, 6, 65)]]
HB = [("C",), ("G",), ("F",), ("C",), ("G",), ("Am", "G"), ("F", "C"), ("F",)]


class R:
    def __init__(self):
        self.p = Piece("«Sardana de l'aixeta» (пластинка Хавьера)", bpm=198, meter=(6, 8), key="F lydian", seed=71)
        self.p.meta["sends"] = {"winds": 0.32, "brass": 0.3, "harp": 0.4, "strings": 0.3}
        self.v = Voicer((53, 57, 60), lo=45)
        self.mel, self.har = [], []

    def n(self, inst, m, e, dur, part, **kw):
        kw.setdefault("release", 0.5)
        return self.p.note(inst, m, 0.6 + e * E8, dur * E8, part=part, **kw)

    def chords(self, bar0, harm):
        out = []
        for i, hs in enumerate(harm):
            for k, h in enumerate(hs):
                out.append(((bar0 + i) * M + k * (M // len(hs)), M // len(hs), h))
        return out

    def knock(self, e, pcs, *, gain=0.42, inst="harp", part="Arpa (aixeta)", lo=53):
        tones = sorted(m for m in range(lo, lo + 13) if m % 12 in pcs)
        for k, s in enumerate(KNOCK):
            m = tones[0] if k in (0, 3, 5) else tones[min(2, len(tones) - 1)]
            self.n(inst, m, e + s, 1.4, part, vel=0.52 + 0.06 * (k == 0), gain=gain)

    def tune(self, bar0, tune, inst, part, *, gain=0.46, vel=0.52, octave=0, double=None):
        for i, bar in enumerate(tune):
            for b, d, m in bar:
                t = (bar0 + i) * M + b
                self.n(inst, m + octave, t, d * 0.92, part, vel=vel, gain=gain, attack=0.04)
                if double:
                    self.n(double[0], m + octave + double[1], t, d * 0.92, double[3], vel=vel, gain=double[2],
                           attack=0.04)
                self.mel.append((t, d, m + octave))

    def accomp(self, bar0, harm, top, *, brass=False, gain=0.34):
        """арфа по долям (♩.), бас коблы — контрабас, медь держит аккорды в льяргах"""
        for t, d, h in self.chords(bar0, harm):
            r, bs, pcs = parse(h)
            vo = self.v(pcs, top)
            for k in range(0, d, 3):
                for j, m in enumerate(vo):
                    self.n("harp", m, t + k + 0.01 * j, 2.6, "Arpa", vel=0.45, gain=gain)
            self.n("cb_pizz", bass_note(bs, 29, 40), t, 2, "Contrabbasso", vel=0.55, gain=0.45)
            if d >= 6:
                self.n("cb_pizz", bass_note((bs + 7) % 12, 29, 40), t + 3, 2, "Contrabbasso", vel=0.5, gain=0.4)
            if brass:
                for m in vo[:2]:
                    self.n("tbn_sus", m - 12 if m > 60 else m, t, d * 0.95, "Ottoni", vel=0.4, gain=0.28,
                           attack=0.15)
            self.har.append((t, d, h))


def build(ctx):
    o = R()
    p = o.p
    # вступление флабиоля: флейта зовёт, арфа стучит
    p.mark(0.6, "Флабиоль")
    call = [(0, 1, 84), (1, 1, 81), (2, 1, 84), (3, 3, 88), (6, 1, 86), (7, 1, 84), (8, 1, 83), (9, 3, 84),
            (12, 2, 81), (14, 1, 79), (15, 3, 77), (18, 6, 77)]
    for b, d, m in call:
        o.n("fl_sus", m, b, d * 0.9, "Flabiol (flauto)", vel=0.5, gain=0.44, attack=0.03)
    for bar in range(4):
        o.knock(bar * M, {5, 0, 9}, gain=0.4)
    p.mark(0.6 + 4 * M * E8, "Курты")
    o.accomp(4, HA, 70)
    o.tune(4, A, "ob_sus", "Tenora (oboe)")
    p.mark(0.6 + 20 * M * E8, "Курты, с трубой")
    o.accomp(20, HA, 70, gain=0.38)
    o.tune(20, A, "ob_sus", "Tenora (oboe)", double=("tpt_sus", -12, 0.3, "Tromba"))
    p.mark(0.6 + 36 * M * E8, "Льяргы")
    o.v.prev = [48, 52, 55]
    o.accomp(36, HB, 64, brass=True)
    o.tune(36, B, "tpt_sus", "Tromba", gain=0.4, vel=0.5, double=("tbn_sus", -12, 0.3, "Ottoni"))
    o.accomp(44, HB, 76, brass=True, gain=0.38)
    o.tune(44, B, "ob_sus", "Tenora (oboe)", octave=12, double=("tpt_sus", 0, 0.32, "Tromba"))
    p.mark(0.6 + 52 * M * E8, "Переход: кран")
    for bar in range(8):
        pcs = parse(["F", "G/F", "F", "C", "F", "G/F", "C", "C"][bar])[2]
        o.knock((52 + bar) * M, pcs, gain=0.36)
        o.knock((52 + bar) * M, pcs, gain=0.26, inst="vc_pizz", part="Archi (aixeta)", lo=41)
    for b, d, m in [(0, 3, 84), (3, 3, 83), (6, 6, 81), (12, 3, 79), (15, 3, 81), (18, 6, 83), (24, 3, 84),
                    (27, 3, 86), (30, 6, 84), (36, 6, 79), (42, 6, 79)]:
        o.n("fl_sus", m, 52 * M + b, d * 0.9, "Flabiol (flauto)", vel=0.46, gain=0.38, attack=0.05)
    p.mark(0.6 + 60 * M * E8, "Курты, ярче")
    o.v.prev = [53, 57, 60]
    o.accomp(60, HA, 70, gain=0.4)
    o.tune(60, A, "ob_sus", "Tenora (oboe)", double=("fl_sus", 12, 0.24, "Flabiol (flauto)"))
    # контрапунт: долгий аккорд фа лидийского (с си) — и стук напоследок
    p.mark(0.6 + 76 * M * E8, "Контрапунт")
    for j, m in enumerate((41, 53, 60, 65, 69, 71, 77)):
        o.n("harp", m, 76 * M + 0.02 * j, 8, "Arpa", vel=0.55, gain=0.4)
    for m, inst in ((77, "ob_sus"), (72, "tpt_sus"), (57, "tbn_sus"), (81, "fl_sus")):
        o.n(inst, m, 76 * M, 8, "Contrapunt", vel=0.55, gain=0.34, attack=0.06, release=1.4)
    o.n("cb_pizz", 29, 76 * M, 3, "Contrabbasso", vel=0.6, gain=0.5)
    o.knock(78 * M, {5, 0, 9}, gain=0.36)
    for w in check(o.mel, o.har, beats_strong=(0, 3), meter=M, label="Хавьер"):
        print("!", w)
    p.balance(BAL)
    p.meta["length"] = 0.6 + 80 * M * E8 + 3.5
    return p


# замер --parts без баланса: контрапунт −20.2, флейта −21.1, гобой −24.4, труба −24.9, стук арфы −30.8, арфа −33.4,
# стук пиццикато −37.2, контрабас −45.8, медь в аккордах −48.2
BAL = {"Contrapunt": -4, "Flabiol (flauto)": -5, "Contrabbasso": +17, "Ottoni": +12, "Archi (aixeta)": +4}
