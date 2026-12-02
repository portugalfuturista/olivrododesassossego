#!/usr/bin/env python3
"""Expand the pt_PT hunspell dictionary and extract rhyme classes -ida / -ido."""
import re, sys
import pyphen

DIC = "/usr/share/hunspell/pt_PT.dic"
AFF = "/usr/share/hunspell/pt_PT.aff"

ACCENT_STRESS = "áéíóúâêô"          # stress-bearing accents
ANY_ACCENT = "áàâãéêíóôõúü"

def parse_aff(path):
    sfx, pfx = {}, {}
    cross = {}
    cur = None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        f = line.split()
        if f[0] in ("SFX", "PFX"):
            flag = f[1]
            if len(f) == 4 and f[2] in ("Y", "N"):
                cross[(f[0], flag)] = f[2] == "Y"
                cur = (f[0], flag)
                (sfx if f[0] == "SFX" else pfx)[flag] = []
                continue
            if len(f) >= 4 and cur == (f[0], flag):
                strip = "" if f[2] == "0" else f[2]
                add = "" if f[3] == "0" else f[3]
                cond = f[4] if len(f) > 4 else "."
                cont = f[5] if len(f) > 5 and not f[5].startswith("+") else ""
                (sfx if f[0] == "SFX" else pfx)[flag].append((strip, add, cond, cont))
    return sfx, pfx, cross

def cond_re(cond, end=True):
    """Approximate hunspell condition (char classes) as a regex."""
    out = []
    i = 0
    while i < len(cond):
        c = cond[i]
        if c == "[":
            j = cond.index("]", i)
            body = cond[i+1:j].replace("^", "^")
            out.append("[" + body + "]")
            i = j + 1
        elif c == ".":
            out.append(".")
            i += 1
        else:
            out.append(re.escape(c))
            i += 1
    pat = "".join(out)
    return re.compile(pat + ("$" if end else "^"))

def load_dic(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    out = []
    for line in lines[1:]:
        if not line.strip():
            continue
        line = line.split("[")[0].strip()
        if "/" in line:
            stem, flags = line.split("/", 1)
            flags = flags.strip()
        else:
            stem, flags = line, ""
        out.append((stem, set(flags)))
    return out

def expand(entries, sfx, pfx, cross):
    words = set()
    pfx_cache = {}
    for stem, flags in entries:
        words.add(stem)
        base = [stem]
        for fl in flags:
            for strip, add, cond, cont in pfx.get(fl, ()):
                if stem.lower().startswith(strip) and cond_re(cond, end=False).match(stem):
                    w = add + stem[len(strip):]
                    words.add(w)
                    if cross.get(("PFX", fl)):
                        base.append(w) if w not in base else None
                        pfx_cache.setdefault(stem, []).append(w)
        for fl in flags:
            for strip, add, cond, cont in sfx.get(fl, ()):
                if strip and not stem.endswith(strip) and strip != "":
                    pass
                if not cond_re(cond, end=True).search(stem):
                    continue
                w = (stem[: len(stem) - len(strip)] if strip else stem) + add
                words.add(w)
                if cross.get(("SFX", fl)) and stem in pfx_cache:
                    for pw in pfx_cache[stem]:
                        w2 = (pw[: len(pw) - len(strip)] if strip else pw) + add
                        words.add(w2)
    return words

hyphen = pyphen.Pyphen(lang="pt_PT")

def sylls(word):
    s = hyphen.inserted(word)
    parts = s.split("-") if s else [word]
    out = []
    for p in parts:
        out.extend(split_hiatus(p))
    return out

def split_hiatus(syl):
    """saí -> sa|í ; herói stays one syllable."""
    for i, c in enumerate(syl):
        if c in ACCENT_STRESS and i > 0 and syl[i-1] in VOW:
            return [syl[:i], syl[i:]]
    return [syl]

def tonic_index(parts):
    if any(c in ACCENT_STRESS for c in "".join(parts)):
        idx = [i for i, p in enumerate(parts) if any(c in ACCENT_STRESS for c in p)]
        return idx[-1] if idx else None
    # no accent: default stress
    last = parts[-1]
    if re.search(r"(am|em|ens|os|as|es)$", last) or re.search(r"[aeo]$", last):
        return len(parts) - 2 if len(parts) > 1 else 0
    return len(parts) - 1

VOW = "aeiouáàâãéêíóôõúü"
import unicodedata

def strip_acc(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

def vowels(s):
    return "".join(c for c in s if c in VOW)

def onset(s):
    """Consonant cluster before the first vowel of a syllable."""
    m = re.match(r"[^" + VOW + r"]*", s)
    return m.group(0)

def classify(word, target_i, target_onset):
    """Return (is_rhyme, is_rich) for target stressed vowel 'i'."""
    if "-" in word or " " in word or not word:
        return False, False
    low = word.lower()
    if not (low.endswith("ida") or low.endswith("ido")):
        return False, False
    parts = sylls(low)
    if len(parts) < 2:
        return False, False
    ti = tonic_index(parts)
    if ti is None:
        return False, False
    if ti != len(parts) - 2:          # must be paroxytone, tonic = penult
        return False, False
    syl = parts[ti]
    if vowels(syl) != target_i:       # tonic vowel must be the 'i'
        return False, False
    if parts[-1] not in ("da", "do"):
        return False, False
    rich = onset(syl) == target_onset
    return True, rich

def analyse(word):
    """Return (ending, onset_of_tonic_syllable) if the word rhymes in -ida/-ido."""
    if "-" in word or " " in word or not word:
        return None
    low = word.lower()
    base = strip_acc(low)
    if base.endswith("ida"):
        end = "ida"
    elif base.endswith("ido"):
        end = "ido"
    else:
        return None
    parts = sylls(low)
    if len(parts) < 2:
        return None
    if strip_acc(parts[-1]) not in ("da", "do"):
        return None
    ti = tonic_index(parts)
    if ti is None or ti != len(parts) - 2:
        return None
    if strip_acc(vowels(parts[ti])) != "i":
        return None
    return end, onset(parts[ti])

def main():
    sfx, pfx, cross = parse_aff(AFF)
    entries = load_dic(DIC)
    words = expand(entries, sfx, pfx, cross)
    print("expanded forms:", len(words), file=sys.stderr)

    fam = {"ida": {}, "ido": {}}
    for w in words:
        r = analyse(w)
        if r:
            end, ton = r
            fam[end][w.lower()] = ton

    import os
    outdir = os.path.dirname(os.path.abspath(__file__))
    for end, d in fam.items():
        with open(f"{outdir}/raw-{end}.txt", "w", encoding="utf-8") as fh:
            for w in sorted(d):
                fh.write(f"{w}\t{d[w]}\n")
        print(end, len(d), file=sys.stderr)

    for target in ("perdida", "ferido", "tremido"):
        ton = onset(sylls(target)[-2])
        sel = sorted(w for w, t in fam[target[-1] == "a" and "ida" or "ido"].items() if t == ton)
        with open(f"{outdir}/rica-{target}.txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(sel) + "\n")
        print(target, "onset", ton, "->", len(sel), file=sys.stderr)

if __name__ == "__main__":
    main()
