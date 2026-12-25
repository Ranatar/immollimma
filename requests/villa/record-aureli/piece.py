#!/usr/bin/env python3
"""Villa Aureliana — валик Аурели: «Ricercar per l'organo di casa».

Миксолидийский ре, 3/2, половинная = 0,83 с (♩ = 72), ≈ 2:30. Тихий домашний орган: язычковый регистр ведёт
тему, тихий — остальные голоса. Ричеркар в духе Фрескобальди на ячейке Аурели — кварта вверх, шаг вниз,
возврат, затем подъём по ступеням: ре – соль – фа# – соль – ля – си – до – си – ля. Ответ — от ля, с до-бекаром
(всё в ладу: ля – ре – до – ре – ми – фа# – соль – фа# – ми).
Свободные голоса считаются: на каждой половинной — консонанс со всеми звучащими голосами (терция, секста,
квинта, октава; кварта — только между верхними), без параллельных квинт и октав, шагом, если можно; между
половинными — проходящие и вспомогательные четвертями (свободный голос движется, когда тема стоит).
Форма: экспозиция (альт — тема, сопрано — ответ, бас — тема) — интермедия секвенцией — средние вступления
(сопрано, бас) — стретта (сопрано через две половинные после альта) — заключение: тема в басу увеличением, ре мажор.
Сквозной процесс — голосов прибавляется: один, два, три; в заключении — четыре.
Запись — восковой валик: моно, 200–3500 Гц, сильный шум.

    python3 -m kit run requests/villa/record-aureli/piece.py --parts
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from kit.events import Piece  # noqa: E402

H = 60 / 72 * 2  # половинная
SCALE = {2, 4, 6, 7, 9, 11, 0}  # ре миксолидийский
S = [62, 67, 66, 67, 69, 71, 72, 71, 69]
ANS = [57, 62, 60, 62, 64, 66, 67, 66, 64]
CONS = {0, 3, 4, 7, 8, 9}


def tr(line, k):
    return [m + k for m in line]


class Ric:
    def __init__(self):
        self.p = Piece("«Ricercar per l'organo di casa» (валик Аурели)", bpm=72, meter=(3, 2), key="D mixolydian",
                       seed=91)
        self.p.meta["sends"] = {"organ": 0.5}
        self.grid = {}  # голос → {половинная: midi}
        self.rng = self.p.rng

    def put(self, voice, h0, line, inst="org_quiet", part=None, dur=1, gain=0.34, vel=0.42):
        for k, m in enumerate(line):
            for j in range(dur):
                self.grid.setdefault(voice, {})[h0 + k * dur + j] = m
            self.p.note(inst, m, 0.6 + (h0 + k * dur) * H, dur * H * 0.97, vel=vel, gain=gain, attack=0.05,
                        release=0.5, part=part or voice)

    def sounding(self, h, skip):
        return [g[h] for v, g in self.grid.items() if v != skip and h in g]

    def free(self, voice, h0, h1, lo, hi, start, *, quarters=True, part=None, gain=0.3):
        """свободный голос: половинные по консонансам, между ними — проходящие четвертями"""
        prev, line = start, []
        prev_others = None
        for h in range(h0, h1):
            others = self.sounding(h, voice)
            bass = min(others) if others else None
            best, sc = None, 1e9
            for m in range(lo, hi + 1):
                if m % 12 not in SCALE:
                    continue
                ok = True
                for o in others:
                    iv = abs(m - o) % 12
                    if iv not in CONS and not (iv == 5 and o != bass and m > bass):
                        ok = False
                    if o == m:
                        ok = False
                if not ok:
                    continue
                s = abs(m - prev) * 1.0 + (6 if m == prev else 0) + (4 if abs(m - prev) > 7 else 0)
                if prev_others is not None:
                    for o0, o1 in zip(prev_others, others):
                        i0, i1 = abs(prev - o0) % 12, abs(m - o1) % 12
                        if i0 == i1 and i1 in (0, 7) and (m - prev) * (o1 - o0) > 0:
                            s += 50  # параллельные квинты и октавы
                    if others and prev_others and (m - prev) * (max(others) - max(prev_others)) < 0:
                        s -= 1.5  # противоположное движение
                s += self.rng.random() * 0.6
                if s < sc:
                    best, sc = m, s
            if best is None:
                best = prev
            line.append(best)
            prev, prev_others = best, others
        # четверти: между соседними половинными, если терция — проходящий, если секунда — вспомогательный
        g = self.grid.setdefault(voice, {})
        for k, m in enumerate(line):
            h = h0 + k
            g[h] = m
            nxt = line[k + 1] if k + 1 < len(line) else None
            t = 0.6 + h * H
            if quarters and nxt is not None and abs(nxt - m) in (3, 4):
                mid = next(x for x in range(min(m, nxt) + 1, max(m, nxt)) if x % 12 in SCALE)
                self.p.note("org_quiet", m, t, H * 0.48, vel=0.4, gain=gain, attack=0.04, release=0.4,
                            part=part or voice)
                self.p.note("org_quiet", mid, t + H / 2, H * 0.48, vel=0.38, gain=gain, attack=0.04, release=0.4,
                            part=part or voice)
            elif quarters and nxt is not None and nxt == m and k % 2:
                up = next(x for x in range(m + 1, m + 3) if x % 12 in SCALE)
                self.p.note("org_quiet", m, t, H * 0.48, vel=0.4, gain=gain, attack=0.04, release=0.4,
                            part=part or voice)
                self.p.note("org_quiet", up, t + H / 2, H * 0.48, vel=0.38, gain=gain, attack=0.04, release=0.4,
                            part=part or voice)
            else:
                self.p.note("org_quiet", m, t, H * 0.97, vel=0.4, gain=gain, attack=0.05, release=0.5,
                            part=part or voice)
        return line


def build(ctx):
    r = Ric()
    p = r.p
    bar = 3  # половинных в такте
    T = lambda b: b * bar  # noqa: E731
    # экспозиция
    p.mark(0.6, "Экспозиция: альт")
    r.put("alto", T(0), S, inst="org_reed", part="Tema (reed)", gain=0.38, vel=0.46)
    p.mark(0.6 + T(3) * H, "сопрано — ответ")
    r.put("sop", T(3), tr(ANS, 12), inst="org_reed", part="Tema (reed)", gain=0.36, vel=0.46)
    r.free("alto", T(3), T(6), 55, 69, 69, part="Alto")
    p.mark(0.6 + T(6) * H, "бас — тема")
    r.put("bass", T(6), tr(S, -12), part="Basso", gain=0.4, vel=0.46)
    r.free("sop", T(6), T(9), 67, 81, 76, part="Soprano")
    r.free("alto", T(6), T(9), 57, 69, 62, part="Alto")
    # интермедия: голова темы секвенцией вниз по ступеням в сопрано, остальные свободно
    p.mark(0.6 + T(9) * H, "Интермедия")
    for k, base in enumerate((74, 72, 71, 69)):
        head = [base, base + 5 if (base + 5) % 12 in SCALE else base + 4]
        r.put("sop", T(9) + k * 3, [head[0], head[1], head[1] - 1 if (head[1] - 1) % 12 in SCALE else head[1] - 2],
              inst="org_reed", part="Tema (reed)", gain=0.33, vel=0.44)
    r.free("alto", T(9), T(13), 57, 69, 64, part="Alto")
    r.free("bass", T(9), T(13), 43, 57, 50, part="Basso", quarters=False)
    # средние вступления
    p.mark(0.6 + T(13) * H, "Средние вступления: сопрано")
    r.put("sop", T(13), tr(S, 12), inst="org_reed", part="Tema (reed)", gain=0.36, vel=0.46)
    r.free("alto", T(13), T(16), 57, 71, 66, part="Alto")
    r.free("bass", T(13), T(16), 43, 57, 50, part="Basso", quarters=False)
    p.mark(0.6 + T(16) * H, "бас — ответ")
    r.put("bass", T(16), tr(ANS, -12), part="Basso", gain=0.4, vel=0.46)
    r.free("sop", T(16), T(19), 67, 81, 74, part="Soprano")
    r.free("alto", T(16), T(19), 55, 69, 62, part="Alto")
    # стретта: сопрано вступает через две половинные после альта (через такт — терлись бы секунды)
    p.mark(0.6 + T(19) * H, "Стретта")
    r.put("alto", T(19), S, inst="org_reed", part="Tema (reed)", gain=0.36, vel=0.46)
    r.put("sop", T(19) + 2, tr(S, 12), inst="org_reed", part="Tema (reed)", gain=0.34, vel=0.46)  # через две половинные: без секунд и септим
    r.free("bass", T(19), T(23), 43, 57, 50, part="Basso", quarters=False)
    # заключение: тема в басу увеличением (по целой с точкой), над ней три голоса; конец — ре мажор
    p.mark(0.6 + T(23) * H, "Заключение: тема в басу увеличением")
    r.put("bass", T(23), tr(S, -12), dur=2, part="Basso", gain=0.42, vel=0.48)
    r.free("sop", T(23), T(23) + 18, 69, 81, 74, part="Soprano")
    r.free("alto", T(23), T(23) + 18, 57, 71, 66, part="Alto")
    r.free("tenor", T(23), T(23) + 18, 50, 62, 57, part="Tenore", quarters=False, gain=0.24)
    end = T(23) + 18
    for m, part in ((38, "Basso"), (50, "Basso"), (57, "Tenore"), (66, "Alto"), (74, "Soprano")):
        p.note("org_quiet" if m > 40 else "org_loud", m, 0.6 + end * H, 3 * H, vel=0.4, gain=0.34 if m > 40 else 0.18,
               attack=0.1, release=1.6, part=part)
    bad = []
    for h in range(end):
        ms = sorted((g[h], v) for v, g in r.grid.items() if h in g)
        for i in range(len(ms)):
            for j in range(i + 1, len(ms)):
                iv = (ms[j][0] - ms[i][0]) % 12
                if iv in (1, 2, 6, 10, 11) or (iv == 5 and i == 0):
                    bad.append((h, ms[i], ms[j]))
    for b in bad:
        print("! половинная", b)
    p.balance(BAL)
    p.meta["length"] = 0.6 + (end + 3) * H + 3
    p.meta["post"] = [{"kind": "archive", "points": [
        {"t": 0, "lp": 3500, "hp": 200, "width": 0.0, "crackle": 0.7, "hiss": -38}]}]
    return p


# замер --parts без баланса: тема −36.2, бас −38.3, альт −42.6, тенор −44.2, сопрано −46.8 LUFS
BAL = {"Soprano": +7, "Alto": +3, "Tenore": +4}
