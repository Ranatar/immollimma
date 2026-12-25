#!/usr/bin/env python3
"""Villa Aureliana — шкатулка в подвале: восемь тактов из ячеек шести хранителей, челеста, мелодия и бас.

До мажор, 3/4, ♩ = 80. Каждый такт закончен сам по себе: шкатулка играет столько тактов, сколько рядов у пола
подвала (один ряд — один такт), и замолкает. Такты по порядку Книги хранителей, с домом и каденцией в конце:

1. Ирена — ломаный аккорд прелюдии;  2. Аурели — кварта вверх, шаг вниз, возврат;  3. Хартли — ход на сексту и
долгий звук;  4. Нина — шесть ударов машинки;  5. Хавьер — стук крана;  6. Лин — три шага и пауза;
7. Дом — до мажор с секстой и ноной по звуку;  8. каденция.

Бас — по основным тонам на долях полутакта; гармония — под каждую долю мелодии, неаккордовы только слабые восьмые.
В страницу идут ноты (box.json → src/story/cellar-box.js через tools/villa_data.py), играются набором челесты; звук этого рендера —
для проверки и партитуры. Заводится на 90 с и к концу завода замедляется (это делает страница).

    python3 -m kit run requests/villa/cellar/piece.py --parts
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from kit.events import Piece  # noqa: E402
from villa import check, parse  # noqa: E402

E8 = 60 / 80 / 2
# такт: мелодия [(midi, восьмых)], гармония [(доля в восьмых, восьмых, аккорд)] — мелодия звучащая (до третьей)
BARS = [
    ([(84, 1), (88, 1), (91, 1), (96, 1), (91, 1), (88, 1)], [(0, 6, "C")]),
    ([(84, 2), (89, 2), (88, 1), (89, 1)], [(0, 4, "F"), (4, 2, "C/E")]),
    ([(79, 1), (88, 5)], [(0, 6, "C")]),
    ([(81, 1), (84, 1), (88, 1), (84, 1), (81, 1), (84, 1)], [(0, 6, "Am")]),
    ([(89, 1), (84, 0.5), (84, 0.5), (89, 1), (84, 2), (84, 1)], [(0, 6, "F")]),
    ([(81, 1.5), (84, 1.5), (86, 1.5), (None, 1.5)], [(0, 6, "Dm7")]),
    ([(84, 1), (86, 1), (88, 1), (91, 1), (93, 2)], [(0, 6, "C6")]),
    ([(91, 2), (86, 2), (84, 2)], [(0, 4, "G"), (4, 2, "C")]),
]
def bass_for(name):
    r, bs, pcs = parse(name)
    return 60 + bs % 12


def build(ctx):
    p = Piece("Шкатулка в подвале", bpm=80, meter=(3, 4), key="C major", seed=111)
    p.meta["sends"] = {"perc": 0.45}
    notes, mel, har = [], [], []
    for b, (tune, harm) in enumerate(BARS):
        t = b * 6
        p.mark(0.5 + t * E8, f"такт {b + 1}")
        x = t
        for m, d in tune:
            if m is not None:
                p.note("celesta", m, 0.5 + x * E8, d * E8 * 1.6, vel=0.55, gain=0.45, part="Melodia")
                notes.append({"bar": b, "e": x - t, "d": d, "m": m, "v": 0.55})
                mel.append((x, d, m))
            x += d
        for s, d, h in harm:
            bm = bass_for(h)  # до–си первой октавы: у челесты ниже нет записи
            for k in range(0, int(d), 3):
                p.note("celesta", bm, 0.5 + (t + s + k) * E8, 2.6 * E8, vel=0.45, gain=0.36, part="Basso")
                notes.append({"bar": b, "e": s + k, "d": 2.6, "m": bm, "v": 0.45})
            har.append((t + s, d, h))
    for w in check(mel, har, beats_strong=(0, 2, 4), meter=6, label="Шкатулка"):
        print("!", w)
    p.meta["length"] = 0.5 + 8 * 6 * E8 + 2.5
    with open(os.path.join(HERE, "box.json"), "w") as f:
        json.dump({"bpm": 80, "meter": [3, 4], "bars": 8, "notes": notes}, f, ensure_ascii=False)
    return p
