#!/usr/bin/env python3
"""Villa Aureliana — мотивы хранителей, головы их ячеек, аккорд дома и чужой звук полковника.

Набор коротких пьес одной партитурой; режется по меткам на файлы для страницы (tools/cut.py рядом).
Портреты, а не биографии: ни один раздел не называет событие. У всех ♩ = 60, чтобы в финале мотивы
складывались над одной гармонической основой (прелюдия до мажор Баха).

| Хранитель | Тембр | Лад | Ячейка |
|---|---|---|---|
| Аурели | тихий орган, язычковый в мелодии | миксолидийский ре | кварта вверх, шаг вниз, возврат (половинными, как пролёты) |
| Ирена | рояль | до мажор | ломаный аккорд прелюдии и своя верхняя нота |
| Хартли | валторна, низкие струнные, хор вполголоса | дорийский соль | широкий ход вверх и долгий звук |
| Нина | кларнет над пиццикато, челеста — звонок каретки | натуральный ля минор | шесть ударов машинки и звонок; фраза с опозданием |
| Хавьер | гобой (тенора), арфа | лидийский фа | стук крана «тук, тук-тук, тук, тук… тук-тук» |
| Лин | флейта с вибрато, вибрафон, арфа | пентатоника с опорой на ля | три шага и пауза |
| Дом | трубчатые колокола, педаль органа, хор | до мажор с секстой и ноной | семь ударов — здесь одно созвучие |
| Полковник | труба с сурдиной за стеной, под ней орган Аурели | натуральный звукоряд до против ре | обрывок сигнала |

    python3 -m kit run requests/villa/motifs/piece.py --parts
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from kit.events import Piece  # noqa: E402

SPB = 1.0  # ♩ = 60
GAP = 3.6  # тишина между разделами: хвост зала (3,2 с) не заходит в следующий


class Book:
    def __init__(self):
        self.p = Piece("Villa Aureliana — мотивы хранителей", bpm=60, meter=(4, 4), key="C major", seed=21)
        self.p.meta["sends"] = {"strings": 0.4, "winds": 0.35, "keys": 0.4, "brass": 0.35, "harp": 0.45,
                                "perc": 0.5, "choir": 0.5}
        self.t = 0.5
        self.cuts = []  # (имя файла, начало, конец звука)
        self.post = []  # точки «архива»: глухо только у полковника

    def section(self, name, label, dur):
        t0 = self.t
        self.p.mark(t0, label)
        self.cuts.append((name, t0, t0 + dur))
        self.t = t0 + dur + GAP
        return t0

    def n(self, inst, m, t, d, part, **kw):
        kw.setdefault("release", 0.8)
        return self.p.note(inst, m, t, d, part=part, **kw)

    def chord(self, inst, ms, t, d, part, **kw):
        for k, m in enumerate(sorted(ms)):
            self.n(inst, m, t + 0.012 * k, d, part, **kw)


# ── Аурели: миксолидийский ре, половинные. Мелодия на язычковом регистре, хорал на тихом (D | G | D | C | D)
def aureli(b, t, head=False):
    if head:
        for k, m in enumerate((62, 67)):  # ре – соль: кварта вверх, вдвое быстрее
            b.n("org_reed", m, t + k * 0.9, 0.85, "Organo (melodia)", vel=0.5, gain=0.5, attack=0.05)
        b.chord("org_quiet", (50, 57), t, 1.8, "Organo (coro)", vel=0.4, gain=0.3, attack=0.15)
        return 1.9
    mel = [(62, 2), (67, 2), (66, 2), (67, 2), (69, 3)]  # ре – соль – фа# – соль – ля: отмерить и положить
    harm = [(50, (57, 62, 66)), (43, (59, 62, 67)), (50, (57, 62, 66)), (48, (55, 60, 64)), (50, (57, 62, 66))]
    x = t
    for (m, d), (bass, ch) in zip(mel, harm):
        b.n("org_reed", m + 12, x, d * 0.96, "Organo (melodia)", vel=0.5, gain=0.46, attack=0.06)
        b.chord("org_quiet", ch, x, d * 0.98, "Organo (coro)", vel=0.4, gain=0.26, attack=0.12)
        b.n("org_quiet", bass, x, d * 0.98, "Organo (pedale)", vel=0.45, gain=0.34, attack=0.12)
        x += d
    return x - t


# ── Ирена: два такта фигурации прелюдии (C, Dm7/C), затем её своя верхняя нота — ми и соль над до мажором
PRE = [(60, 64, 67, 72, 76), (60, 62, 69, 74, 77)]
FIG = [0, 1, 2, 3, 4, 2, 3, 4]  # половина такта Баха: пять звуков, затем три верхних


def irena(b, t, head=False):
    dt = 0.25  # шестнадцатая при ♩ = 60
    if head:
        for k, m in enumerate(PRE[0]):
            b.n("piano", m, t + k * 0.2, 1.6 - k * 0.2, "Pianoforte", vel=0.5, gain=0.5, release=0.6)
        return 1.6
    x = t
    for bar in PRE:
        for half in range(2):
            for k, i in enumerate(FIG):
                hold = dt * (7 - k) if i < 2 else dt * 2.2  # бас и тенор держатся, как пальцы на клавишах
                b.n("piano", bar[i], x, hold, "Pianoforte", vel=0.42 + 0.06 * (i == 0), gain=0.45, release=0.5)
                x += dt
    # своя нота: снова до мажор, но сверху — ми–соль второй октавы, долго, мягко; бас до большой
    b.chord("piano", (48, 60, 64, 67), x, 3.4, "Pianoforte", vel=0.36, gain=0.4, release=1.2)
    b.n("piano", 76, x + 0.35, 1.1, "Pianoforte", vel=0.46, gain=0.48)
    b.n("piano", 79, x + 1.35, 2.4, "Pianoforte", vel=0.5, gain=0.5, release=1.6)
    return x + 3.6 - t


# ── Хартли: дорийский соль; валторна — соль малой, широкий ход на ми (дорийская секста), долго, спуск
#    гармония гимном, параллельными трезвучиями: Gm | C | Bb | F | Gm; хор вполголоса — под валторной
def hartley(b, t, head=False):
    if head:
        b.n("hn_sus", 55, t, 0.55, "Corno", vel=0.5, gain=0.5, attack=0.06)
        b.n("hn_sus", 64, t + 0.55, 1.4, "Corno", vel=0.56, gain=0.55, attack=0.08)
        b.chord("vc_sus", (43, 50), t, 1.95, "Archi bassi", vel=0.35, gain=0.25, attack=0.3)
        return 1.95
    mel = [(55, 1), (64, 3), (62, 1), (60, 1), (57, 1), (55, 2.5)]
    harm = [(0, 1, (43, 46, 50)), (1, 3, (48, 52, 55)), (4, 1, (46, 50, 53)), (5, 1, (41, 45, 48)),
            (6, 1, (45, 48, 53)), (7, 2.5, (43, 46, 50))]  # Gm C Bb F F/A Gm — трезвучия, гимном
    x = t
    for m, d in mel:
        b.n("hn_sus", m, x, d * 0.97, "Corno", vel=0.52 + 0.06 * (d >= 3), gain=0.5, attack=0.1)
        x += d
    for st, d, ch in harm:
        lo, mid, hi = ch
        b.n("cb_sus", lo - 12 if lo >= 40 else lo, t + st, d, "Contrabbasso", vel=0.4, gain=0.3, attack=0.25)
        b.chord("vc_sus", (lo, mid), t + st, d, "Archi bassi", vel=0.36, gain=0.24, attack=0.3)
        b.chord("choir", (mid, hi) if hi < 55 else (lo, mid), t + st, d, "Coro (a bocca chiusa)", vel=0.3,
                gain=0.18, attack=0.5)
    return x - t


# ── Нина: натуральный ля минор. Пиццикато печатают шесть ударов (неровно, как пальцы), звонок каретки — челеста.
#    Кларнет вступает на слабую долю и всё время чуть позади гармонии — перевод, отстающий от оригинала
TYPE = [0, 0.28, 0.5, 0.72, 1.12, 1.36]  # шесть ударов


def nina(b, t, head=False):
    if head:
        for k, s in enumerate(TYPE[:4]):
            b.n("vla_pizz", (57, 60, 64, 60)[k], t + s, 0.3, "Pizzicato", vel=0.55, gain=0.5)
        b.n("celesta", 93, t + 1.15, 0.8, "Celesta", vel=0.45, gain=0.3)
        return 1.9
    x = t
    for rep, ch in enumerate(((57, 60, 64), (53, 57, 62))):  # Am, Dm/F
        for k, s in enumerate(TYPE):
            b.n("vla_pizz" if k % 2 else "vc_pizz", ch[k % 3], x + s, 0.3, "Pizzicato", vel=0.5, gain=0.45)
        b.n("celesta", 93, x + 1.75, 0.9, "Celesta", vel=0.42, gain=0.28)  # звонок каретки
        x += 2.0
    # кларнет — на «и» каждой доли, ударение смещено
    mel = [(0.5, 1.5, 76), (2.0, 1.0, 74), (3.0, 1.5, 72), (4.5, 0.5, 71), (5.0, 1.0, 67), (6.5, 2.5, 69)]  # на ми-миноре — соль, не до (до против си аккорда)
    harm = [(0, 2, 45, (57, 60, 64)), (2, 2, 41, (57, 62, 65)), (4, 2, 40, (55, 59, 64)), (6, 3, 45, (57, 60, 64))]
    for s, d, m in mel:
        b.n("cl_sus", m, t + s, d * 0.95, "Clarinetto", vel=0.48, gain=0.48, attack=0.08)
    for s, d, bass, ch in harm[2:]:  # Em – Am пиццикато после двух «строк»
        for k, q in enumerate((0, 0.5, 1.0, 1.5)):
            b.n("vc_pizz" if k == 0 else "vla_pizz", bass if k == 0 else ch[(k - 1) % 3], t + s + q, 0.3,
                "Pizzicato", vel=0.45, gain=0.4)
    b.n("cb_pizz", 33, t + 6.5, 0.6, "Pizzicato", vel=0.5, gain=0.45)
    return 9.0


# ── Хавьер: лидийский фа. Арфа отбивает стук крана на квинте фа–до; гобой — тенора: до – фа – соль – ля – си – до,
#    вершина на си (лидийская кварта) и посадка на ля над фа. Гармония F | G/F | F
KNOCK = [0, 0.5, 0.75, 1.0, 1.5, 2.5, 3.0]  # тук, тук-тук, тук, тук… тук-тук


def javier(b, t, head=False):
    if head:
        for k, s in enumerate(KNOCK[:5]):
            b.n("harp", (53, 60, 60, 53, 60)[k], t + s * 0.7, 0.6, "Arpa", vel=0.55, gain=0.5)
        return 1.6
    for rep in range(2):
        for k, s in enumerate(KNOCK):
            b.n("harp", (41, 48, 48, 41, 53, 48, 60)[k], t + rep * 4 + s, 0.9, "Arpa", vel=0.5, gain=0.45)
    mel = [(0.0, 0.5, 72), (0.5, 1.0, 77), (1.5, 0.5, 79), (2.0, 0.5, 81), (2.5, 1.5, 83), (4.0, 0.5, 84),
           (4.5, 0.5, 83), (5.0, 3.0, 81)]
    for s, d, m in mel:
        b.n("ob_sus", m - 12, t + s, d * 0.95, "Oboe (tenora)", vel=0.52, gain=0.48, attack=0.05)
    b.n("harp", 41, t + 2.5, 2.0, "Arpa", vel=0.4, gain=0.32)  # G/F: соль–си–ре над фа
    b.chord("harp", (55, 59, 62), t + 2.52, 1.5, "Arpa", vel=0.4, gain=0.3)
    b.n("cb_pizz", 29, t, 0.8, "Contrabbasso (pizz.)", vel=0.5, gain=0.4)
    b.n("cb_pizz", 29, t + 5.0, 1.2, "Contrabbasso (pizz.)", vel=0.5, gain=0.4)
    b.chord("harp", (41, 48, 57, 60, 65), t + 5.0, 3.0, "Arpa", vel=0.42, gain=0.34)
    return 8.6


# ── Лин: пентатоника ля – до – ре – ми – соль. Флейта: три шага и пауза, дважды, вторая тройка — на кварту выше;
#    вибрафон держит ля минор с ноной, арфа флажолетами отмечает паузы
def lin(b, t, head=False):
    if head:
        for k, m in enumerate((69, 72, 74)):
            b.n("fl_vib", m, t + k * 0.45, 0.42, "Flauto", vel=0.5, gain=0.5, attack=0.04)
        b.n("vibes", 57, t, 1.6, "Vibrafono", vel=0.4, gain=0.3)
        return 1.6
    steps = [(0, 69), (1, 72), (2, 74), (4, 74), (5, 76), (6, 79)]
    for s, m in steps:
        b.n("fl_vib", m, t + s, 0.9, "Flauto", vel=0.5, gain=0.48, attack=0.05)
    b.n("fl_vib", 76, t + 8, 1.8, "Flauto", vel=0.46, gain=0.44, attack=0.1)  # ми — сверху, малая терция ниже — до
    for s, ch in ((0, (57, 60, 64, 71)), (4, (62, 69, 72, 76)), (8, (57, 60, 64, 71))):
        b.chord("vibes", ch, t + s, 3.6, "Vibrafono", vel=0.38, gain=0.28)
    b.n("harp", 69 + 12, t + 3.1, 0.8, "Arpa", vel=0.35, gain=0.22)  # отметка паузы — высоко и тихо
    b.n("harp", 76 + 12, t + 7.1, 0.8, "Arpa", vel=0.35, gain=0.22)
    b.n("vc_sus", 45, t, 9.6, "Violoncello (Lin)", vel=0.3, gain=0.18, attack=1.0)
    return 9.8


# ── Дом: одно созвучие до мажора с секстой и ноной — все ячейки вместе (ре Аурели, ми–соль Ирены, ля Лин, ...)
def house(b, t):
    b.n("org_quiet", 36, t, 8.0, "Organo (pedale)", vel=0.45, gain=0.4, attack=0.6, release=2.0)
    b.chord("choir", (48, 55, 62, 64, 69), t + 0.2, 7.5, "Coro (a bocca chiusa)", vel=0.32, gain=0.22, attack=1.2,
            release=2.0)
    for k, m in enumerate((72, 67, 76, 69, 74)):
        b.n("tubular", m - 12 if m > 77 else m, t + k * 0.6, 6.0, "Campane", vel=0.42 - 0.03 * k, gain=0.32)
    return 8.6


# ── Полковник: труба с сурдиной играет обрывок сигнала по натуральному звукоряду до (соль – соль – до – ми – соль…)
#    и обрывается на полуфразе; под ней — тихий орган Аурели на ре: чужой строй под его домом. Глухо, как из-за стены
def colonel(b, t):
    b.chord("org_quiet", (50, 57), t, 5.0, "Organo (coro)", vel=0.38, gain=0.3, attack=0.8, release=1.5)
    call = [(0.6, 0.38, 67), (1.0, 0.12, 67), (1.15, 0.5, 72), (1.7, 0.38, 76), (2.1, 0.12, 76), (2.25, 0.7, 79),
            (3.1, 0.25, 76)]  # обрыв: ми недосказано
    for s, d, m in call:
        b.n("tpt_mute", m, t + s, d, "Tromba (sordina)", vel=0.55, gain=0.4, attack=0.02, release=0.3)
    return 5.0


def build(ctx):
    b = Book()
    order = [("aureli", aureli), ("irena", irena), ("hartley", hartley), ("nina", nina), ("javier", javier),
             ("lin", lin)]
    names = {"aureli": "Аурели", "irena": "Ирена", "hartley": "Хартли", "nina": "Нина", "javier": "Хавьер",
             "lin": "Лин"}
    for k, f in order:
        dur = f(Book(), 0)  # длина — пробным прогоном в пустую книгу
        t0 = b.section(f"motif-{k}", f"Мотив: {names[k]}", dur)
        f(b, t0)
    for k, f in order:
        dur = f(Book(), 0, head=True)
        t0 = b.section(f"motif-{k}-head", f"Голова: {names[k]}", dur)
        f(b, t0, head=True)
    t0 = b.section("house-chord", "Аккорд дома", 8.6)
    house(b, t0)
    t0 = b.section("colonel", "Полковник", 5.0)
    colonel(b, t0)
    # глухо только у полковника: полоса 250–1600 Гц, без треска; до и после — чисто
    b.post = [{"t": 0, "lp": 20000, "hp": 20, "width": 1, "hiss": -120},
              {"t": t0 - 0.5, "lp": 20000, "hp": 20, "width": 1, "hiss": -120, "step": True},
              {"t": t0 - 0.4, "lp": 1600, "hp": 250, "width": 0.3, "hiss": -48, "step": True}]
    b.p.meta["post"] = [{"kind": "archive", "points": b.post}]
    b.p.meta["cuts"] = b.cuts
    b.p.meta["length"] = b.t
    b.p.balance(BAL)
    return b.p


# замер --parts без баланса (LUFS): кларнет −23.8, гобой −25.2, флейта −26.9, труба −27.3, валторна −30.0,
# пиццикато −31.7, арфа −32.8, орган-мелодия −35.7, орган-хор −40.8, хор −43.5, низкие струнные −43.6, рояль −43.8,
# челеста −49.2, педаль −49.5, контрабас −52.6, колокола −54.3, вибрафон −55.0. Сравнивать внутри мотива:
# бас и опора — к мелодии ±3 дБ, краски на 4–10 дБ ниже; ячейка (стук арфы у Хавьера, колокола дома) — не тише фона
BAL = {"Organo (pedale)": +11, "Organo (coro)": +2, "Archi bassi": +9, "Contrabbasso": +16, "Coro (a bocca chiusa)": +4,
       "Celesta": +13, "Arpa": +5, "Contrabbasso (pizz.)": +20, "Vibrafono": +20, "Violoncello (Lin)": +10,
       "Campane": +20, "Arpa (flag.)": +4, "Pizzicato": +2}
