"""Общие средства пьес Villa Aureliana (пластинки, сны, финал): аккорды по ладу, голосоведение фона под мелодией,
бас по основным тонам, проверка созвучий мелодии с гармонией на долях.

Такт задаётся списком (доля, длительность, midi) для мелодии и (доля, длительность, аккорд) для гармонии;
аккорд — строка «Gm», «C», «F#dim», «G7», «Bbmaj7», «Dsus4», «C/E» (бас после косой).
"""
PC = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
      "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
QUAL = {"": (0, 4, 7), "m": (0, 3, 7), "dim": (0, 3, 6), "aug": (0, 4, 8), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10),
        "maj7": (0, 4, 7, 11), "sus4": (0, 5, 7), "sus2": (0, 2, 7), "add9": (0, 4, 7, 2), "m9": (0, 3, 7, 10, 2),
        "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "5": (0, 7), "dim7": (0, 3, 6, 9), "maj9": (0, 4, 7, 11, 2),
        "madd9": (0, 3, 7, 2)}


def parse(name):
    """«C/E» → (основной тон, бас, высотные классы)"""
    bass = None
    if "/" in name:
        name, b = name.split("/")
        bass = PC[b]
    r = PC[name[:2]] if name[:2] in PC else PC[name[:1]]
    q = name[2:] if name[:2] in PC else name[1:]
    pcs = {(r + x) % 12 for x in QUAL[q]}
    return r, (bass if bass is not None else r), pcs


class Voicer:
    """фон под мелодией: n голосов из звуков аккорда, все ниже `top`, ближайшие к прежним"""

    def __init__(self, start=(50, 57, 62), lo=40):
        self.prev = list(start)
        self.lo = lo

    def __call__(self, pcs, top):
        out = []
        for v in self.prev:
            c = [m for m in range(self.lo, max(self.lo + 1, top)) if m % 12 in pcs and m not in out]
            if not c:
                c = [m for m in range(self.lo, top + 12) if m % 12 in pcs and m not in out]
            out.append(min(c, key=lambda m: (abs(m - v), m)))
        # хотя бы два разных звука аккорда
        out.sort()
        self.prev = out
        return out


def bass_note(pc, lo=36, hi=47):
    m = lo + (pc - lo) % 12
    return m if m <= hi else m - 12


def check(melody, harmony, beats_strong=(0,), meter=3, label=""):
    """созвучия на сильных долях: звук мелодии не из аккорда и в полутоне/тритоне от звука аккорда.
    melody: [(абс. доля, длит., midi)], harmony: [(абс. доля, длит., имя)]. Возвращает список предупреждений."""
    warn = []
    for b, d, m in melody:
        if m is None:
            continue
        if (b % meter) not in beats_strong and abs(b - round(b)) > 1e-6:
            continue
        if (b % meter) not in beats_strong:
            continue
        ch = [h for h in harmony if h[0] <= b + 1e-6 < h[0] + h[1]]
        if not ch:
            continue
        r, bs, pcs = parse(ch[0][2])
        if m % 12 in pcs:
            continue
        clash = [p for p in pcs if min((m - p) % 12, (p - m) % 12) in (1, 6)]
        if clash:
            warn.append(f"{label} доля {b}: {m} против {ch[0][2]}")
    return warn
