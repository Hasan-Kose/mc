"""GRAINLORD logo v2 — drawn on the in-game pixel grid.

The 256x256 texture is shown at font height 128, so 1 GUI pixel = a 2x2 texture block.
Everything here is designed on a 128x128 logical grid and blown up 2x, so every
line, slot and gap renders with a uniform width in game.
usage: python make_logo2.py <orig_tab_logo.png> <out_dir>
"""
import sys, os
from collections import Counter
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
orig = Image.open(SRC).convert("RGBA")
N = 128                                   # logical canvas

OUTLINE = (0, 75, 79, 255)                # #004b4f
O_FACE0, O_FACE1 = 207, 235               # original face rows (28 px)
O_EXT1 = 243                              # original extrusion rows 235..242

FACE_Y0 = 103                             # logical: face rows 103..116 (= px 206..233)
FACE_H = 14
EXT_H = 4                                 # extrusion rows 117..120 (= px 234..241)
BANDS = [3, 3, 2, 3, 3]
BAND_Y = [FACE_Y0 + sum(BANDS[:i]) for i in range(5)] + [FACE_Y0 + FACE_H]
STEM, SLOT, GAP = 4, 2, 2

def is_face(p):
    r, g, b, a = p
    if a == 0: return False
    if r < 10 and g < 90 and b < 90: return False
    if b > g * 0.95 and g < 110: return False
    return True

# full-height stems of the original = texture sources
W = orig.width
full = [x for x in range(W) if all(is_face(orig.getpixel((x, y))) for y in range(O_FACE0, O_FACE1))]
runs, cur = [], []
for x in full:
    if cur and x != cur[-1] + 1: runs.append(cur); cur = []
    cur.append(x)
runs.append(cur)
runs = [r for r in runs if len(r) >= 8]

def block(sx, sy):
    """majority colour of a 2x2 source block"""
    c = Counter(orig.getpixel((sx + i, sy + j)) for i in (0, 1) for j in (0, 1))
    return c.most_common(1)[0][0]

def face_col(run, lc, lr):           # lc: 0..3 logical column inside the stem, lr: 0..13 logical row
    return block(run[0] + 2 * (lc % 4), O_FACE0 + 2 * lr)

def ext_col(run, lc, lr):            # lr: 0..3
    p = block(run[0] + 2 * (lc % 4), O_FACE1 + 2 * lr)
    return p if p[3] and not is_face(p) and p[2] > 90 else (2, 96, 119, 255)

LETTERS = {
    "G": ["###", "#..", "#.#", "#.#", "###"],
    "R": ["###", "#.#", "##.", "#.#", "#.#"],
    "A": ["###", "#.#", "###", "#.#", "#.#"],
    "I": ["#", "#", "#", "#", "#"],
    "N": ["#.#", "#.#", "#.#", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "O": ["###", "#.#", "#.#", "#.#", "###"],
    "D": ["###", "#.#", "#.#", "#.#", "###"],
}
SLOTS = {"N": 3}

def width(ch):
    return STEM if ch == "I" else STEM + SLOTS.get(ch, SLOT) + STEM

def bevel(face, lx, lw, corner, n):
    for d in range(n):
        for e in range(n - d):
            x = lx + d if corner[1] == "l" else lx + lw - 1 - d
            y = FACE_Y0 + e if corner[0] == "t" else FACE_Y0 + FACE_H - 1 - e
            face.discard((x, y))

def carve(ch, lx, lw, face):
    sl = SLOTS.get(ch, SLOT)
    if ch == "G":
        bevel(face, lx, lw, "tl", 2); bevel(face, lx, lw, "bl", 2)
        for y in range(BAND_Y[2], BAND_Y[3]):            # inward spur
            for x in range(lx + STEM + 1, lx + STEM + SLOT):
                face.add((x, y))
    if ch == "R":
        bevel(face, lx, lw, "tr", 2)
        for y in range(BAND_Y[2], BAND_Y[3]):            # bowl closes, leg steps out
            for x in range(lx + STEM + SLOT, lx + lw - 2):
                face.add((x, y))
    if ch == "A":
        bevel(face, lx, lw, "tl", 2); bevel(face, lx, lw, "tr", 2)
    if ch == "O":
        for c in ("tl", "tr", "bl", "br"): bevel(face, lx, lw, c, 1)
    if ch == "D":
        bevel(face, lx, lw, "tr", 3); bevel(face, lx, lw, "br", 3)
    if ch == "N":                                         # 2-wide staircase diagonal
        for i, y in enumerate(range(FACE_Y0, FACE_Y0 + FACE_H)):
            c = round(i * (sl - 1) / (FACE_H - 1))
            for dx in (c - 1, c):
                if 0 <= dx < sl: face.add((lx + STEM + dx, y))

WORD = "GRAINLORD"
total = sum(width(c) for c in WORD) + GAP * (len(WORD) - 1)
start = round((10 + 205) / 4 - total / 2)                # centre on the original face span (px 10..204)

face_px, ext_px = {}, {}
x = start
for i, ch in enumerate(WORD):
    lw, sl = width(ch), SLOTS.get(ch, SLOT)
    cols = [(0, STEM)] if ch == "I" else [(0, STEM), (STEM, STEM + sl), (STEM + sl, lw)]
    face = set()
    for b in range(5):
        for c, (c0, c1) in enumerate(cols):
            if LETTERS[ch][b][c] == "#":
                face |= {(xx, yy) for xx in range(x + c0, x + c1) for yy in range(BAND_Y[b], BAND_Y[b + 1])}
    carve(ch, x, lw, face)
    run = runs[(i * 3) % len(runs)]
    for (xx, yy) in face:
        face_px[(xx, yy)] = face_col(run, xx - x, yy - FACE_Y0)
    bottom = FACE_Y0 + FACE_H - 1
    for xx in range(x, x + lw):
        if (xx, bottom) in face:
            for r in range(EXT_H):
                ext_px[(xx, bottom + 1 + r)] = ext_col(run, xx - x, r)
    x += lw + GAP

# one continuous dark plate behind everything (like the original), 1px border, rounded corners
solid = set(face_px) | set(ext_px)
x0 = min(p[0] for p in solid) - 1; x1 = max(p[0] for p in solid) + 1
y0 = FACE_Y0 - 1; y1 = FACE_Y0 + FACE_H + EXT_H
outline = {(xx, yy) for xx in range(x0, x1 + 1) for yy in range(y0, y1 + 1)} - solid
for c in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
    outline.discard(c)

logical = Image.new("RGBA", (N, N), (0, 0, 0, 0))
for p in outline: logical.putpixel(p, OUTLINE)
for p, c in ext_px.items(): logical.putpixel(p, c)
for p, c in face_px.items(): logical.putpixel(p, c)

tab = logical.resize((256, 256), Image.NEAREST)
os.makedirs(OUT, exist_ok=True)
tab.save(os.path.join(OUT, "tab_logo.png"))
sb = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
sb.paste(tab.crop((0, 0, 248, 244)), (8, 12))             # same offset as the original scoreboard logo
sb.save(os.path.join(OUT, "scoreboard_logo.png"))

def mixed(im):
    n = 0
    for yy in range(0, 256, 2):
        for xx in range(0, 256, 2):
            if len({im.getpixel((xx + i, yy + j)) for i in (0, 1) for j in (0, 1)}) > 1: n += 1
    return n
print("logical width:", total, "px span:", tab.getbbox(), "orig:", orig.getbbox())
print("mixed 2x2 blocks  tab:", mixed(tab), " scoreboard:", mixed(sb))

c = logical.crop((0, 99, 108, 124))
bg = Image.new("RGBA", c.size, (38, 36, 62, 255)); bg.alpha_composite(c)
bg.resize((c.width * 8, c.height * 8), Image.NEAREST).save(os.path.join(OUT, "sim_ingame.png"))
