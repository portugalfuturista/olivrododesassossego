#!/usr/bin/env python3
"""Format the rhyme classes into readable, onset-grouped files."""
import collections, unicodedata

def strip_acc(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

import os
OUT = os.path.dirname(os.path.abspath(__file__))

def load(fn):
    d = {}
    for line in open(fn, encoding="utf-8"):
        w, ton = line.rstrip("\n").split("\t")
        d[w] = ton
    return d

HEAD = {
    "ida": ("perdida", "d"),
    "ido": ("ferido / tremido", None),
}

def render(end, d, target):
    path = f"{OUT}/rimas-{end}.md"
    by = collections.defaultdict(list)
    for w, ton in d.items():
        by[ton or ""].append(w)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f"# Rimas em -{end}\n\n")
        fh.write(f"Alvo: **{target}** · {len(d)} formas · fonte: hunspell pt_PT "
                 f"(expandido) + pyphen pt_PT para a sílaba tónica.\n\n")
        fh.write("Grupos pela consoante de ataque da sílaba tónica: "
                 "o grupo do alvo é a **rima rica** (consoante igual).\n\n")
        for ton in sorted(by, key=lambda t: (t != "", t)):
            ws = sorted(set(by[ton]))
            label = f"`-{ton}{end}`" if ton else f"`-{end}` (ataque vocálico ou outro)"
            fh.write(f"## {label} — {len(ws)}\n\n")
            fh.write(", ".join(ws) + "\n\n")
    return path, len(d)

ida = load(f"{OUT}/raw-ida.txt")
ido = load(f"{OUT}/raw-ido.txt")
p1, n1 = render("ida", ida, "perdida")
p2, n2 = render("ido", ido, "ferido / tremido")
print(p1, n1)
print(p2, n2)
for t in ("perdida", "ferido", "tremido"):
    ws = [l.strip() for l in open(f"{OUT}/rica-{t}.txt", encoding="utf-8") if l.strip()]
    print(t, len(ws))
