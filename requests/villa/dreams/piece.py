#!/usr/bin/env python3
"""Villa Aureliana — музыка снов о хранителях. Шесть разделов, каждый — под картиной сна.

Сон длится 3 + 4,6·(строк) + 3 с; музыка начинается с первой строкой (2,5 с) и гаснет к пробуждению:
четыре строки — 21,9 с, три (Нина) — 17,3 с. Сон звучит дальше, чем явь: зал 5 с, мягкие атаки, мотивы
хранителей в увеличении и с пропусками. Материал — мотивы из requests/villa/motifs.

| Сон | Что звучит |
|---|---|
| Подсвечник на лестнице (Аурели) | мотив Аурели в увеличении, тихий орган без педали, далеко |
| Рояль играет сам (Ирена) | шесть тактов прелюдии, седьмой начат первой нотой и не сыгран |
| Звёзды над травой (Хартли) | хор без слов держит «горизонт» (секста соль–ми), трезвучия плывут, флажолеты — звёзды |
| Клавиши-комнаты (Нина) | ритм машинки на челесте, кларнет отвечает с опозданием |
| Дорога к горам (Хавьер) | сардана вдвое медленнее, гобой и арфа, удаляются |
| Доска без края (Лин) | вибрафон: три шага и пауза, каждый раз на кварту дальше |

    python3 -m kit run requests/villa/dreams/piece.py --parts
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from kit.events import Piece  # noqa: E402

GAP = 6.0
L4, L3 = 21.9, 17.3


class D:
    def __init__(self):
        self.p = Piece("Villa Aureliana — сны", bpm=60, meter=(4, 4), key="C major", seed=101)
        self.p.meta["sends"] = {k: 0.7 for k in ("strings", "winds", "keys", "organ", "harp", "perc", "choir")}
        self.p.meta["reverb_seconds"] = 5.0
        self.t = 0.5
        self.cuts = []

    def section(self, name, label, dur):
        t0 = self.t
        self.p.mark(t0, label)
        self.cuts.append((name, t0, t0 + dur))
        self.t = t0 + dur + GAP
        return t0

    def n(self, inst, m, t, d, part, fade=None, **kw):
        kw.setdefault("release", 1.4)
        kw.setdefault("attack", 0.25)
        return self.p.note(inst, m, t, d, part=part, **kw)


def aureli(o, t):
    mel = [(62, 0, 3.4), (67, 3.6, 3.4), (66, 7.2, 3.4), (67, 10.8, 3.4), (69, 14.4, 6.0)]
    ch = [(50, 57), (55, 59), (50, 57), (52, 55), (50, 57)]
    for (m, s, d), c in zip(mel, ch):
        o.n("org_quiet", m + 12, t + s, d, "Organo", vel=0.36, gain=0.3, attack=0.4)
        for x in c:
            o.n("org_quiet", x + 12, t + s, d, "Organo (coro)", vel=0.32, gain=0.16, attack=0.6)


PRE = [(60, 64, 67, 72, 76), (60, 62, 69, 74, 77), (59, 62, 67, 74, 77), (60, 64, 67, 72, 76),
       (60, 64, 69, 76, 81), (60, 62, 66, 69, 74)]


def irena(o, t):
    u = 0.18  # шестнадцатая
    x = t
    for b, ch in enumerate(PRE):
        for half in range(2):
            for k, i in enumerate([0, 1, 2, 3, 4, 2, 3, 4]):
                hold = u * (8 - k) if i < 2 else u * 2
                o.n("piano", ch[i], x, hold, "Pianoforte", vel=0.34 - 0.012 * b, gain=0.42, attack=0.0,
                    release=1.2)
                x += u * (1 + 0.04 * b)  # сон замедляется
    o.n("piano", 59, x + 0.15, 3.0, "Pianoforte", vel=0.3, gain=0.36, attack=0.0, release=2.5)  # седьмой — и всё


def hartley(o, t):
    o.n("choir", 55, t, 7.5, "Coro", vel=0.32, gain=0.3, attack=1.5)
    o.n("choir", 64, t + 3.0, 9.0, "Coro", vel=0.34, gain=0.32, attack=2.0)  # горизонт: секста вверх
    for k, (c, s) in enumerate((((43, 50, 58), 0), ((48, 52, 55), 5.0), ((46, 50, 53), 10.0), ((43, 50, 55), 15.0))):
        for x in c:
            o.n("choir", x, t + s, 6.5, "Coro (armonia)", vel=0.28, gain=0.2, attack=2.0, release=2.5)
        o.n("vc_sus", c[0] - 12 if c[0] >= 48 else c[0], t + s, 6.5, "Archi", vel=0.28, gain=0.2, attack=2.0)
    o.n("choir", 62, t + 12.0, 8.0, "Coro", vel=0.3, gain=0.28, attack=2.0, release=3.0)
    for k, s in enumerate((2.2, 5.9, 8.4, 11.7, 14.3, 17.8)):
        o.n("vln_harm", (79, 86, 82, 91, 84, 88)[k], t + s, 1.4, "Stelle (flag.)", vel=0.3, gain=0.16, attack=0.2)


def nina(o, t):
    typ = [0, 0.28, 0.5, 0.72, 1.12, 1.36]
    for rep, base in enumerate((0, 3.2, 8.0)):
        for k, s in enumerate(typ):
            o.n("celesta", (81, 84, 88, 84, 81, 84)[k] - 12 * (rep == 2), t + base + s, 0.8, "Celesta", vel=0.38,
                gain=0.3, attack=0.0)
        o.n("celesta", 93, t + base + 2.0, 1.2, "Celesta", vel=0.32, gain=0.22, attack=0.0)
    mel = [(1.9, 1.6, 76), (3.9, 1.0, 74), (5.3, 2.0, 72), (7.7, 0.8, 71), (9.6, 1.8, 72), (12.0, 4.0, 69)]
    for s, d, m in mel:
        o.n("cl_sus", m, t + s, d, "Clarinetto", vel=0.4, gain=0.36, attack=0.2)
    o.n("vc_sus", 45, t, 15.5, "Archi", vel=0.26, gain=0.16, attack=2.5)


def javier(o, t):
    tune = [(0.0, 1.2, 72), (1.2, 0.6, 77), (1.8, 1.2, 81), (3.0, 0.6, 79), (3.6, 1.8, 77), (5.4, 1.2, 79),
            (6.6, 0.6, 81), (7.2, 1.2, 83), (8.4, 0.6, 84), (9.0, 1.2, 81), (10.2, 0.6, 79), (10.8, 4.0, 77)]
    for k, (s, d, m) in enumerate(tune):
        far = 1 - 0.045 * k  # удаляется
        o.n("ob_sus", m - 12, t + s, d * 0.95, "Oboe", vel=0.4, gain=0.38 * far, attack=0.08)
    knock = [0, 1.2, 1.8, 2.4, 3.6, 6.0, 7.2]
    for rep in range(3):
        for k, s in enumerate(knock):
            o.n("harp", (41, 48, 48, 41, 53, 48, 60)[k], t + rep * 6.6 + s, 1.6, "Arpa", vel=0.38,
                gain=0.32 * (1 - 0.25 * rep), attack=0.0)


def lin(o, t):
    roots = (57, 62, 67, 72)
    for g, r in enumerate(roots):
        for s, x in enumerate((0, 3, 5)):
            o.n("vibes", r + x, t + g * 5.0 + s * 1.1, 1.6, "Vibrafono", vel=0.4 - 0.02 * g, gain=0.34, attack=0.0)
        o.n("harp", r + 12, t + g * 5.0 + 3.6, 1.0, "Arpa (flag.)", vel=0.3, gain=0.18, attack=0.0)
    o.n("vc_sus", 45, t, 20.0, "Archi", vel=0.26, gain=0.15, attack=2.5)


def build(ctx):
    o = D()
    for name, label, f, L in (("dream-candle", "Сон: подсвечник на лестнице", aureli, L4),
                              ("dream-piano", "Сон: рояль играет сам", irena, L4),
                              ("dream-sky", "Сон: звёзды над травой", hartley, L4),
                              ("dream-keys", "Сон: клавиши-комнаты", nina, L3),
                              ("dream-road", "Сон: дорога к горам", javier, L4),
                              ("dream-chess", "Сон: доска без края", lin, L4)):
        t0 = o.section(name, label, L)
        f(o, t0)
    o.p.balance(BAL)
    o.p.meta["cuts"] = o.cuts
    o.p.meta["length"] = o.t
    return o.p


# замер --parts без баланса (сравнивать внутри сна): кларнет −25.6, челеста −47.9 (Нина); вибрафон −55.7, флажолеты арфы
# −41.7 (Лин); хор −41.7, гармония −46.4, звёзды −57.2 (Хартли)
BAL = {"Celesta": +17, "Vibrafono": +18, "Stelle (flag.)": +14, "Coro (armonia)": +3}
