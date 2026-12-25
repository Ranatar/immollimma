#!/usr/bin/env python3
"""Villa Aureliana — «Прелюдия хранителей», финал (≈ 4:50).

Основа — гармония прелюдии до мажор BWV 846, по аккорду на такт; фигурация Ирены на рояле восьмыми (каждый такт
Баха — 8 с при ♩ = 60, вдвое шире пластинки: финал не торопится). Первые шесть тактов — рояль один, как на
пластинке. С седьмого, где в её Бахе обрывается пальцовка, по одному входят голоса хранителей — в порядке Книги
хранителей — и каждый ведёт свою ячейку против нот остальных: высота ячейки берётся по её контуру, а на сильных
долях притягивается к звукам аккорда этого такта (так ячейка остаётся узнаваемой, а голоса не трутся).

| Такты Баха | Кто входит | Тембр | Ячейка |
|---|---|---|---|
| 1–6 | Ирена | рояль | фигурация прелюдии |
| 7–10 | Аурели | орган, язычковый | кварта вверх, шаг вниз, возврат — половинными |
| 11–14 | Хартли | валторна, хор без слов | ход на сексту и долгий звук |
| 15–18 | Нина | кларнет, пиццикато | шесть ударов машинки; фраза с опозданием на восьмую |
| 19–22 | Хавьер | гобой, арфа | стук крана; подъём по ступеням |
| 23 | Лин | флейта, вибрафон | три шага и пауза |
| 24–31 | посетитель | пианино (играется в браузере) | ноты его первого дворца; записанные голоса уходят из середины (до–до первой и второй октав) |
| 32–35 | все | — | тоника; семь ударов трубчатых колоколов |

Вошедший голос не умолкает до конца: после своей ячейки он держит долгие звуки аккорда — ткань растёт по одному
голосу (сквозной процесс). В тактах посетителя все держат только долгие тихие звуки вне его регистра.
Сетка тактов посетителя (времена и звуки аккордов) — grid.json → src/story/finale-grid.json.

    python3 -m kit run requests/villa-finale/piece.py --parts
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kit.events import Piece  # noqa: E402

BAR = 8.0  # такт Баха, с
E = BAR / 16
T0 = 0.6
BARS = [
    (60, 64, 67, 72, 76), (60, 62, 69, 74, 77), (59, 62, 67, 74, 77), (60, 64, 67, 72, 76),
    (60, 64, 69, 76, 81), (60, 62, 66, 69, 74), (59, 62, 67, 74, 79), (59, 60, 64, 67, 72),
    (57, 60, 64, 67, 72), (50, 57, 62, 66, 72), (55, 59, 62, 67, 71), (55, 58, 64, 67, 73),
    (53, 57, 62, 69, 74), (53, 56, 62, 65, 71), (52, 55, 60, 67, 72), (52, 53, 57, 60, 65),
    (50, 53, 57, 60, 65), (43, 50, 55, 59, 65), (48, 52, 55, 60, 64), (48, 55, 58, 60, 64),
    (41, 53, 57, 60, 64), (42, 48, 57, 60, 63), (44, 53, 59, 60, 62), (43, 53, 55, 59, 62),
    (43, 52, 55, 60, 64), (43, 50, 55, 60, 65), (43, 50, 55, 59, 65), (43, 51, 57, 60, 66),
    (43, 52, 55, 60, 67), (43, 50, 55, 60, 65), (43, 50, 55, 59, 65), (36, 48, 55, 58, 64),
    (36, 48, 53, 57, 60), (36, 47, 55, 62, 65), (36, 48, 55, 64, 72),
]
CMAJ = [0, 2, 4, 5, 7, 9, 11]


def pcs(b):
    return {m % 12 for m in BARS[b]}


def snap(m, b, lo, hi, strong=True):
    """к ближайшему звуку аккорда такта b (на сильной доле) или звуку лада без полутона к аккорду (на слабой)"""
    ch = pcs(b)
    if strong:
        ok = [x for x in range(lo, hi + 1) if x % 12 in ch]
    else:
        ok = [x for x in range(lo, hi + 1) if x % 12 in ch or (x % 12 in CMAJ and all(
            min((x - c) % 12, (c - x) % 12) > 1 for c in ch))]
    return min(ok, key=lambda x: (abs(x - m), x))


class F:
    def __init__(self):
        self.p = Piece("Прелюдия хранителей", bpm=60, meter=(4, 4), key="C major", seed=121)
        self.p.meta["sends"] = {"keys": 0.35, "organ": 0.45, "brass": 0.4, "winds": 0.4, "harp": 0.5,
                                "perc": 0.45, "choir": 0.55, "strings": 0.45}
        self.p.meta["reverb_seconds"] = 4.0
        self.at = lambda b, beat=0.0: T0 + b * BAR + beat  # noqa: E731

    def n(self, inst, m, t, d, part, **kw):
        kw.setdefault("release", 1.0)
        return self.p.note(inst, m, t, d, part=part, **kw)

    def piano(self):
        for b, ch in enumerate(BARS[:32]):
            for half in range(2):
                for k, i in enumerate([0, 1, 2, 3, 4, 2, 3, 4]):
                    t = self.at(b) + (half * 8 + k) * E
                    hold = E * (8 - k) if i < 2 else E * 1.8
                    quiet = 0.85 if 23 <= b <= 30 else 1.0  # такты посетителя: рояль тише, середина свободна
                    self.n("piano", ch[i], t, hold, "Pianoforte (Irena)", vel=0.42 + 0.05 * (i == 0),
                           gain=0.46 * quiet, release=0.6)
        # 33–34: пассажи, как у Баха, восьмыми; 35 — аккорд
        for b, (bass, run) in ((32, (36, [48, 53, 57, 60, 65, 60, 57, 60, 57, 53, 57, 53, 50, 53, 50])),
                               (33, (36, [47, 67, 71, 74, 77, 74, 71, 74, 71, 67, 71, 62, 65, 64, 62]))):
            self.n("piano", bass, self.at(b), BAR, "Pianoforte (Irena)", vel=0.46, gain=0.46)
            for k, m in enumerate(run):
                self.n("piano", m, self.at(b) + (k + 1) * E * (1 + 0.06 * (b == 33) * k / 15), E * 1.6,
                       "Pianoforte (Irena)", vel=0.4, gain=0.44)
        for k, m in enumerate(BARS[34]):
            self.n("piano", m, self.at(34) + 0.03 * k, 9, "Pianoforte (Irena)", vel=0.46, gain=0.46, release=3.0)

    def hold_voice(self, inst, part, b0, b1, lo, hi, start, *, gain, vel=0.36, every=1, skip=None):
        """после ячейки: долгие звуки аккорда — по такту, шагом к ближайшему"""
        m = start
        for b in range(b0, b1, every):
            if skip and skip[0] <= b < skip[1]:  # такты посетителя: из его регистра (до–до) — вниз или вверх
                lo2, hi2 = (min(lo, 48), 59) if (lo + hi) / 2 < 66 else (73, max(hi, 81))
                m = snap(m, b, lo2, hi2)
                self.n(inst, m, self.at(b), BAR * every * 0.98, part, vel=vel * 0.85, gain=gain * 0.6, attack=1.2)
                continue
            m = snap(m, b, lo, hi)
            self.n(inst, m, self.at(b), BAR * every * 0.98, part, vel=vel, gain=gain, attack=0.8)

    def cell(self, inst, part, b0, nbar, notes, lo, hi, start, *, gain, vel=0.5, attack=0.08):
        """ячейка: notes = [(доля 0..8 внутри такта, длит., шаг лада от прежнего)], повторяется nbar тактов"""
        m = start
        last = m
        for k in range(nbar):
            b = b0 + k
            for beat, d, step in notes:
                if step is None:
                    continue
                strong = beat % 2 == 0
                # шаг по ладу C мажор от прежнего звука
                deg = min(range(7), key=lambda i: abs(CMAJ[i] - last % 12))
                oc = last // 12
                tgt = oc * 12 + CMAJ[(deg + step) % 7] + 12 * ((deg + step) // 7)
                m = snap(tgt, b, lo, hi, strong)
                self.n(inst, m, self.at(b, beat), d * 0.95, part, vel=vel, gain=gain, attack=attack)
                last = m
        return last


def build(ctx):
    f = F()
    p = f.p
    f.piano()
    marks = [(0, "Рояль один: такты 1–6"), (6, "Аурели: такты 7–10"), (10, "Хартли: такты 11–14"),
             (14, "Нина: такты 15–18"), (18, "Хавьер: такты 19–22"), (22, "Лин: такт 23"),
             (23, "Такты посетителя: 24–31"), (31, "Кода: такты 32–35")]
    for b, lab in marks:
        p.mark(f.at(b), lab)
    visitor = (23, 31)
    # Аурели: орган, половинными (по 2 с): кварта вверх, шаг вниз, возврат — и подъём
    last = f.cell("org_reed", "Organo (Aureli)", 6, 4, [(0, 2, 0), (2, 2, 3), (4, 2, -1), (6, 2, 1)], 72, 86, 74,
                  gain=0.36)
    f.hold_voice("org_quiet", "Organo (Aureli)", 10, 35, 55, 72, 64, gain=0.26, every=1, skip=visitor)
    # Хартли: валторна — ход на сексту и долгий звук; хор вполголоса под ней
    last = f.cell("hn_sus", "Corno (Hartley)", 10, 4, [(0, 1, 0), (1, 3, 5), (4, 1, -1), (5, 1, -1), (6, 2, -1)],
                  55, 72, 60, gain=0.42, vel=0.5)
    for b in range(10, 14):
        for m in sorted(x for x in range(48, 60) if x % 12 in pcs(b))[:2]:
            f.n("choir", m, f.at(b), BAR, "Coro (Hartley)", vel=0.3, gain=0.18, attack=1.5)
    f.hold_voice("hn_sus", "Corno (Hartley)", 14, 35, 48, 64, last, gain=0.24, every=1, skip=visitor)
    # Нина: пиццикато печатают шесть ударов в такт по звукам аккорда; кларнет — на «и», с опозданием
    for b in range(14, 23):
        tones = sorted(x for x in range(55, 70) if x % 12 in pcs(b))
        for k, s in enumerate((0, 0.55, 1.0, 1.45, 2.25, 2.7)):
            f.n("vla_pizz" if k % 2 else "vln_pizz", tones[k % len(tones)], f.at(b, s), 0.5, "Pizzicato (Nina)",
                vel=0.45, gain=0.34 * (1.0 if b < 18 else 0.7))
    last = f.cell("cl_sus", "Clarinetto (Nina)", 14, 4, [(1, 1.5, 0), (3, 1, -1), (5, 1.5, -1), (7, 1, 1)], 64, 79,
                  76, gain=0.42)
    f.hold_voice("cl_sus", "Clarinetto (Nina)", 18, 35, 60, 76, last, gain=0.22, every=1, skip=visitor)
    # Хавьер: арфа — стук крана на основном тоне и квинте; гобой — подъём по ступеням
    knock = [0, 0.5, 0.75, 1.0, 1.5, 2.5, 3.0]
    for b in range(18, 23):
        r = BARS[b][0]
        root = r + 12 * ((48 - r) // 12 + 1) if r < 48 else r
        for k, s in enumerate(knock):
            alt = min((x for x in range(root + 3, root + 10) if x % 12 in pcs(b)), key=lambda x: abs(x - root - 7))
            f.n("harp", root if k in (0, 3, 5) else alt, f.at(b, s * 1.5), 1.2, "Arpa (Javier)", vel=0.45,
                gain=0.36)
    last = f.cell("ob_sus", "Oboe (Javier)", 18, 4, [(0, 1, 0), (1, 1, 2), (2, 1, 1), (3, 1, 1), (4, 3, 1)], 67,
                  84, 72, gain=0.4)
    f.hold_voice("ob_sus", "Oboe (Javier)", 22, 35, 67, 84, last, gain=0.2, every=1, skip=visitor)
    # Лин: флейта — три шага и пауза, дважды; вибрафон держит аккорд
    f.cell("fl_vib", "Flauto (Lin)", 22, 1, [(0, 1, 0), (1, 1, 1), (2, 1, 1), (4, 1, 1), (5, 1, 1), (6, 1, 1)],
           76, 91, 79, gain=0.4)
    for b in range(22, 35):
        for m in sorted(x for x in range(72, 88) if x % 12 in pcs(b))[:3]:
            gain = 0.12 if visitor[0] <= b < visitor[1] else 0.2
            f.n("vibes", m, f.at(b) + 0.02, BAR * 0.95, "Vibrafono (Lin)", vel=0.34, gain=gain)
    # кода: все на тонике, семь ударов (ми первой октавы — как часы в столовой)
    for k in range(7):
        f.n("tubular", 64, f.at(34) + 1.0 + k * 1.25, 5, "Campane", vel=0.5, gain=0.34)
    f.n("cb_sus", 36, f.at(31), BAR * 4, "Contrabbasso", vel=0.38, gain=0.3, attack=2.0)
    # проверка: одновременные полутоны между долгими звуками голосов хранителей (рояль не в счёт: фигурация)
    long = [e for e in p.events if e.get("kind") == "note" and e["dur"] >= 0.9 and "Pianoforte" not in e["part"]]
    bad = 0
    for e in long:
        for g in long:
            if g is e or g["t"] < e["t"] or g["t"] >= e["t"] + e["dur"] or g["part"] == e["part"]:
                continue
            if min((g["midi"] - e["midi"]) % 12, (e["midi"] - g["midi"]) % 12) == 1:
                bad += 1
                if bad <= 12:
                    print("! полутон", round(g["t"], 1), e["part"], int(e["midi"]), g["part"], int(g["midi"]))
    print("полутонов:", bad)
    p.balance(BAL)
    # сетка тактов посетителя: начало и звуки аккорда каждого такта (для седьмого голоса в браузере)
    grid = {"bar": BAR, "start": T0, "visitor": [{"t": round(f.at(b), 3), "pcs": sorted(pcs(b))}
                                                   for b in range(*visitor)], "lo": 60, "hi": 72}
    with open(os.path.join(HERE, "grid.json"), "w") as fh:
        json.dump(grid, fh)
    p.meta["length"] = f.at(35) + 3
    return p


# замер --parts без баланса: флейта −24.1, кларнет −31.8, валторна −34.3, арфа −35.2, гобой −39.2, орган −43.1,
# рояль −44.7, пиццикато −48.3, хор −49.3, колокола −50.4, контрабас −55.6, вибрафон −58.5. Рояль — основа всей
# пьесы: он не тише входящих голосов больше чем на 6 дБ; голос, только что вошедший, — сверху
BAL = {"Flauto (Lin)": -11, "Clarinetto (Nina)": -5, "Oboe (Javier)": +3, "Organo (Aureli)": +5,
       "Pianoforte (Irena)": +8, "Pizzicato (Nina)": +6, "Coro (Hartley)": +5, "Campane": +13, "Contrabbasso": +14,
       "Vibrafono (Lin)": +17}
