#!/usr/bin/env python3
"""Writes tables/characters.bx: python3 tools/tables.py <folder>

The folder holds CaseFolding.txt, UnicodeData.txt and EastAsianWidth.txt (the
Unicode Character Database, https://www.unicode.org/Public/17.0.0/ucd/) and
emoji.json (GitHub's
gemoji, https://github.com/github/gemoji/blob/master/db/emoji.json). HTML's
named characters come from Python's own html.entities.
"""
import html.entities
import json
import pathlib
import sys

folder = pathlib.Path(sys.argv[1])
out = pathlib.Path(__file__).resolve().parent.parent / "tables/characters.bx"

HEAD = """/*
  tables/characters.bx: the names and characters Markdown needs to know. An
  inner part of the markdown package. Written by tools/tables.py: change
  that, not this file.

  Each table is one text, so it costs nothing until it's read:

    ENTITIES  HTML's named characters: `name value`, a line each, sorted
    EMOJI     GitHub's emoji names: the same
    PUNCT     Unicode's punctuation and symbols after ASCII (categories P
              and S): `first last`, five hex digits each
    FOLD      capitals to small letters: `first last step small 0 0`, where
              `small` is the first one's; step 0 is for one that becomes up
              to three letters
    WIDTHS    characters that aren't one column wide: `first last columns`,
              where it's 0 for an accent of its own and 2 for `日`
*/

"""


def quoted(s):
    return s.replace("\\", "\\\\").replace("{", "\\{")


def table(name, lines):
    return f'let {name} = """\n' + "".join(f"  {l}\n" for l in lines) + '\n  """\n\n'


# ---------------------------------------------------------------- names

entities = {
    k[:-1]: v
    for k, v in html.entities.html5.items()
    if k.endswith(";") and k != "NewLine;"
}
names = [f"{k} {quoted(v)}" for k, v in sorted(entities.items())]

emoji = {}
for e in json.loads((folder / "emoji.json").read_text()):
    for a in e["aliases"]:
        if "emoji" in e:
            emoji[a] = e["emoji"]
smileys = [f"{k} {v}" for k, v in sorted(emoji.items())]

# ---------------------------------------------------------------- punctuation

marks = []
start = None
for line in (folder / "UnicodeData.txt").read_text().splitlines():
    f = line.split(";")
    cp = int(f[0], 16)
    if cp < 128 or f[2][0] not in "PS":
        continue
    if marks and marks[-1][1] == cp - 1:
        marks[-1][1] = cp
    else:
        marks.append([cp, cp])
punct = [f"{a:05x} {b:05x}" for a, b in marks]

# ---------------------------------------------------------------- capitals

common, full = [], []
for line in (folder / "CaseFolding.txt").read_text().splitlines():
    line = line.split("#")[0].strip()
    if not line:
        continue
    code, status, to = [x.strip() for x in line.split(";")[:3]]
    cp = int(code, 16)
    if cp < 128:
        continue
    if status == "C":
        common.append((cp, int(to, 16)))
    elif status == "F":
        full.append((cp, [int(x, 16) for x in to.split()]))

runs = []  # first, last, step, distance
for cp, to in common:
    d = to - cp
    if runs:
        r = runs[-1]
        if r[3] == d:
            gap = cp - r[1]
            if gap in (1, 2) and (r[0] == r[1] or gap == r[2]):
                r[1], r[2] = cp, gap
                continue
    runs.append([cp, cp, 1, d])
records = [(a, f"{a:05x} {b:05x} {st} {a + d:05x} 00000 00000") for a, b, st, d in runs]
records += [
    (a, f"{a:05x} {a:05x} 0 " + " ".join(f"{x:05x}" for x in (t + [0, 0])[:3]))
    for a, t in full
]
fold = [r for _, r in sorted(records)]
for one_, two in zip(fold, fold[1:]):
    assert one_[6:11] < two[:5], (one_, two)

# ---------------------------------------------------------------- widths

columns = {}
for line in (folder / "EastAsianWidth.txt").read_text().splitlines():
    line = line.split("#")[0].strip()
    if line:
        where, kind = [x.strip() for x in line.split(";")[:2]]
        if kind in "WF":
            first, _, last = where.partition("..")
            for cp in range(int(first, 16), int(last or first, 16) + 1):
                columns[cp] = 2
for line in (folder / "UnicodeData.txt").read_text().splitlines():
    f = line.split(";")
    cp = int(f[0], 16)
    if cp >= 128 and cp != 0xAD and (f[2] in ("Mn", "Me", "Cf") or 0x1160 <= cp <= 0x11FF):
        columns[cp] = 0
spans = []
for cp, kind in sorted(columns.items()):
    if spans and spans[-1][1] == cp - 1 and spans[-1][2] == kind:
        spans[-1][1] = cp
    else:
        spans.append([cp, cp, kind])
widths = [f"{a:05x} {b:05x} {k}" for a, b, k in spans]

# Every table starts with a line break, so a record is what's between two.
text = HEAD
for name, lines in [
    ("ENTITIES", [""] + names),
    ("EMOJI", [""] + smileys),
    ("PUNCT", punct),
    ("FOLD", fold),
    ("WIDTHS", widths),
]:
    text += table(name, lines)
out.write_text(text.rstrip("\n") + "\n")
print(len(names), len(smileys), len(punct), len(fold), len(widths))
