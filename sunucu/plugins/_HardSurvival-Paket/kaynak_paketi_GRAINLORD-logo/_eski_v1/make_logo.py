"""GRAINLORD logo generator — same grid, texture and palette as the original SURVIVAL logo.
usage: python make_logo.py <orig_tab_logo.png> <out_dir>
"""
import sys, os
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
orig = Image.open(SRC).convert("RGBA")
W, H = orig.size

FACE_Y0, FACE_Y1 = 207, 235          # 28 face rows (same as original)
EXT_Y1 = 243                          # extrusion rows 235..242
OUTLINE = (0, 75, 79, 255)            # #004b4f
ROWS = [6, 5, 5, 6, 6]                # band heights (from original "S")
ROW_Y = [FACE_Y0 + sum(ROWS[:i]) for i in range(5)] + [FACE_Y1]

def is_face(p):
    r, g, b, a = p
    if a == 0: return False
    if r < 10 and g < 90 and b < 90: return False      # outline
    if b > g * 0.95 and g < 110: return False           # extrusion shade
    return True

# --- texture sources: full-height stems of the original letters ---
full = [x for x in range(W) if all(is_face(orig.getpixel((x, y))) for y in range(FACE_Y0, FACE_Y1))]
runs, cur = [], []
for x in full:
    if cur and x != cur[-1] + 1:
        runs.append(cur); cur = []
    cur.append(x)
if cur: runs.append(cur)
runs = [r for r in runs if len(r) >= 8]
print("texture stems:", [(r[0], len(r)) for r in runs])

def ext_ok(x):
    return all(not is_face(orig.getpixel((x, y))) and orig.getpixel((x, y))[3] > 0 and orig.getpixel((x, y))[2] > 90
               for y in range(FACE_Y1, EXT_Y1))

# --- letters: 3 columns (stem, 3px slot, stem) x 5 bands; '#' face, '.' dark slot ---
STEM_L, SLOT, STEM_R = 8, 4, 8
N_SLOT = 6

def slot_of(c):
    return N_SLOT if c == "N" else SLOT
LETTERS = {
    "G": ["###", "#..", "#.#", "#.#", "###"],
    "R": ["###", "#.#", "##.", "#.#", "#.#"],
    "A": ["###", "#.#", "###", "#.#", "#.#"],
    "I": ["#", "#", "#", "#", "#"],
    "N": ["#.#", "#.#", "#.#", "#.#", "#.#"],   # diagonal carved in below (wide slot)
    "L": ["#..", "#..", "#..", "#..", "###"],
    "O": ["###", "#.#", "#.#", "#.#", "###"],
    "D": ["###", "#.#", "#.#", "#.#", "###"],
}

def bevel(face, lx, lw, corner, n):
    """cut an n-px staircase triangle off a corner of the letter face"""
    for d in range(n):
        for e in range(n - d):
            x = lx + d if corner[1] == "l" else lx + lw - 1 - d
            y = FACE_Y0 + e if corner[0] == "t" else FACE_Y1 - 1 - e
            face.discard((x, y))
# extra pixel carving (relative to letter x, band index) to separate look-alikes
def carve(ch, lx, face, lw):
    if ch == "A":
        bevel(face, lx, lw, "tl", 4); bevel(face, lx, lw, "tr", 4)
    if ch == "R":
        bevel(face, lx, lw, "tr", 5)
        for x in range(lx + lw - STEM_R, lx + lw):          # bowl closes back onto the stem
            for y in range(ROW_Y[2], ROW_Y[2] + 3):
                if x < lx + lw - 3: face.add((x, y))
    if ch == "D":
        bevel(face, lx, lw, "tr", 6); bevel(face, lx, lw, "br", 6)
    if ch == "O":
        for c in ("tl", "tr", "bl", "br"): bevel(face, lx, lw, c, 3)
    if ch == "G":
        bevel(face, lx, lw, "tl", 3); bevel(face, lx, lw, "bl", 3)
    if ch == "N":   # 4px-thick staircase diagonal across the wide slot
        slot = N_SLOT
        for y in range(FACE_Y0, FACE_Y1):
            t = (y - FACE_Y0) / (FACE_Y1 - FACE_Y0 - 1)
            c = round(t * (slot - 1))
            for dx in range(c - 2, c + 2):
                if 0 <= dx < slot:
                    face.add((lx + STEM_L + dx, y))
    if ch == "G":   # inward spur on the middle band
        for x in range(lx + STEM_L, lx + STEM_L + SLOT):
            for y in range(ROW_Y[2], ROW_Y[3] - 1):
                face.add((x, y))

WORD = "GRAINLORD"
GAP = 3
widths = [STEM_L if c == "I" else STEM_L + slot_of(c) + STEM_R for c in WORD]
total = sum(widths) + GAP * (len(WORD) - 1)
# centre on the original face span
ox0 = min(x for x in range(W) if any(is_face(orig.getpixel((x, y))) for y in range(FACE_Y0, FACE_Y1)))
ox1 = max(x for x in range(W) if any(is_face(orig.getpixel((x, y))) for y in range(FACE_Y0, FACE_Y1)))
start = (ox0 + ox1 + 1 - total) // 2
print("orig face x:", ox0, ox1, "new face x:", start, start + total - 1)

out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
px = out.load()
x = start
for i, ch in enumerate(WORD):
    lw = widths[i]
    mask = LETTERS[ch]
    sl = slot_of(ch)
    cols = [(0, STEM_L)] if ch == "I" else [(0, STEM_L), (STEM_L, STEM_L + sl), (STEM_L + sl, lw)]
    face = set()
    for b in range(5):
        for c, (c0, c1) in enumerate(cols):
            if mask[b][c] == "#":
                for xx in range(x + c0, x + c1):
                    for yy in range(ROW_Y[b], ROW_Y[b + 1]):
                        face.add((xx, yy))
    carve(ch, x, face, lw)
    run = runs[(i * 3) % len(runs)]
    # outline block: 2px around the letter body + extrusion
    bottom_cols = [xx for xx in range(x, x + lw) if (xx, FACE_Y1 - 1) in face]
    for xx in range(x - 2, x + lw + 2):
        for yy in range(FACE_Y0 - 2, FACE_Y1):
            px[xx, yy] = OUTLINE
    for xx in bottom_cols:
        for yy in range(FACE_Y1, EXT_Y1 + 1):
            for dx in (-2, -1, 0, 1, 2):
                px[xx + dx, yy] = OUTLINE
    # extrusion shading (sampled from the original, under the same stem)
    for xx in bottom_cols:
        sx = run[(xx - x) % len(run)]
        for yy in range(FACE_Y1, EXT_Y1):
            p = orig.getpixel((sx, yy))
            px[xx, yy] = p if (p[3] and p[2] > 90) else (2, 96, 119, 255)
    # face texture
    for (xx, yy) in face:
        sx = run[(xx - x) % len(run)]
        px[xx, yy] = orig.getpixel((sx, yy))
    x += lw + GAP

os.makedirs(OUT, exist_ok=True)
out.save(os.path.join(OUT, "tab_logo.png"))
sb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sb.paste(out.crop((0, 0, W - 8, H - 12)), (8, 12))
sb.save(os.path.join(OUT, "scoreboard_logo.png"))
print("bbox tab", out.getbbox(), "orig", orig.getbbox())

# previews (5x, on the tab's dark background) — original vs new
def prev(im, name):
    c = im.crop((0, 198, 216, 250))
    bg = Image.new("RGBA", c.size, (38, 36, 62, 255)); bg.alpha_composite(c)
    bg.resize((c.width * 5, c.height * 5), Image.NEAREST).save(os.path.join(OUT, name))
prev(orig, "preview_orig.png"); prev(out, "preview_new.png")
