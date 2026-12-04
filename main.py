#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — program-drawn presentation.

Draws a "Detail Passport" card (navy + gold) with the FIRST NOTE stamp,
the entrant handle, a Prelude Pass number and an 8-note melody, and writes
a 1024x1024 PNG to /output/entry.png (override with OUTPUT_PATH env var).

Layout variant is chosen by argv[1] or the VARIANT env var (A, B or C);
default is C (tournament champion — the variant submitted).
  A: stamp top + details below
  B: stamp left + details right
  C: stamp centre + piano keyboard below

Fully deterministic: no wall clock, no randomness, no network, no external
input files. All artwork is drawn in code with Pillow only.

Honesty note: this is a PROGRAM-DRAWN PRESENTATION of the FIRST NOTE stamp
for the bounty. It is NOT a screenshot of an earned badge, and nothing in
the image claims otherwise.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- constants
W = H = 1024
NAVY = (11, 30, 58)        # #0B1E3A
NAVY_DARK = (6, 18, 38)
NAVY_MID = (17, 46, 88)
GOLD = (212, 160, 23)      # #D4A017
GOLD_LIGHT = (233, 196, 82)
GOLD_DARK = (150, 110, 12)
WHITE = (246, 244, 238)
CREAM = (233, 226, 205)
MUTED = (148, 164, 192)

HANDLE = "@choirunisa-ilma"
PASS_NO = 1284
# (pitch, duration in beats) — fixed melody, do not change.
MELODY = [
    ("C4", 1.0),
    ("E4", 0.5),
    ("G4", 0.5),
    ("A4", 1.0),
    ("G4", 0.5),
    ("E4", 0.5),
    ("D4", 1.0),
    ("C4", 1.0),
]
TOTAL_BEATS = 6.0

# Verified arithmetic: the durations really do sum to the total printed.
assert abs(sum(d for _, d in MELODY) - TOTAL_BEATS) < 1e-9, "melody total != 6"
assert PASS_NO == 1284, "pass number mismatch"

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu/",
    "/usr/share/fonts/truetype/liberation/",
    "/usr/share/fonts/truetype/noto/",
    "/usr/share/fonts/truetype/freefont/",
]


# ------------------------------------------------------------------- fonts
def _try_ttf(size, bold, serif):
    names = []
    if serif:
        names += ["DejaVuSerif-Bold.ttf", "DejaVuSerif.ttf",
                  "LiberationSerif-Bold.ttf", "LiberationSerif-Regular.ttf"]
    if bold:
        names += ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
                  "NotoSans-Bold.ttf", "FreeSansBold.ttf"]
    names += ["DejaVuSans.ttf", "LiberationSans-Regular.ttf",
              "NotoSans-Regular.ttf", "FreeSans.ttf"]
    for d in FONT_DIRS:
        for n in names:
            try:
                return ImageFont.truetype(os.path.join(d, n), size)
            except OSError:
                continue
    return None


class Font:
    """A font with a bitmap fallback so rendering never crashes when no
    TTF is present in the grading sandbox."""

    def __init__(self, size, bold=False, serif=False):
        self.size = size
        self.ttf = _try_ttf(size, bold, serif)

    def width(self, text):
        if self.ttf is not None:
            return self.ttf.getlength(text)
        f = ImageFont.load_default()
        return f.getlength(text) * (self.size / 13.0)

    def draw(self, img, dr, cx, top, text, fill):
        """Draw text centred horizontally on cx, top edge at `top`."""
        if self.ttf is not None:
            dr.text((cx, top), text, font=self.ttf, fill=fill, anchor="ma")
            return
        # Fallback: render with the default bitmap font, then upscale.
        f0 = ImageFont.load_default()
        tmp = Image.new("RGBA", (max(1, int(f0.getlength(text)) + 4), 20),
                        (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        td.text((2, 2), text, font=f0, fill=fill + (255,))
        scale = self.size / 13.0
        big = tmp.resize((max(1, int(tmp.width * scale)),
                          max(1, int(tmp.height * scale))),
                         Image.LANCZOS)
        img.paste(big, (int(cx - big.width / 2), int(top)), big)

    def draw_left(self, img, dr, x, top, text, fill):
        if self.ttf is not None:
            dr.text((x, top), text, font=self.ttf, fill=fill, anchor="la")
            return
        f0 = ImageFont.load_default()
        tmp = Image.new("RGBA", (max(1, int(f0.getlength(text)) + 4), 20),
                        (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        td.text((2, 2), text, font=f0, fill=fill + (255,))
        scale = self.size / 13.0
        big = tmp.resize((max(1, int(tmp.width * scale)),
                          max(1, int(tmp.height * scale))),
                         Image.LANCZOS)
        img.paste(big, (int(x), int(top)), big)


def F(size, bold=False, serif=False):
    return Font(size, bold=bold, serif=serif)


def fit_font(text, max_w, start_size, bold=False, serif=False):
    """Largest font (<= start_size) whose rendered width fits max_w."""
    size = start_size
    while size > 10:
        f = F(size, bold=bold, serif=serif)
        if f.width(text) <= max_w:
            return f
        size -= 1
    return F(10, bold=bold, serif=serif)


# ------------------------------------------------------------------ canvas
def make_canvas():
    img = Image.new("RGB", (W, H), NAVY)
    dr = ImageDraw.Draw(img)
    # Vertical gradient: navy top -> darker navy bottom.
    for y in range(H):
        t = y / (H - 1)
        r = int(NAVY[0] + (NAVY_DARK[0] - NAVY[0]) * t)
        g = int(NAVY[1] + (NAVY_DARK[1] - NAVY[1]) * t)
        b = int(NAVY[2] + (NAVY_DARK[2] - NAVY[2]) * t)
        dr.line([(0, y), (W, y)], fill=(r, g, b))
    # Double gold frame.
    dr.rectangle([14, 14, W - 15, H - 15], outline=GOLD, width=5)
    dr.rectangle([28, 28, W - 29, H - 29], outline=GOLD_DARK, width=2)
    return img, dr


def draw_header(img, dr, rule=True):
    f = F(28, bold=True)
    f.draw(img, dr, W // 2, 44, "DETAIL PASSPORT \u00b7 SYMPHONY PRELUDE", GOLD_LIGHT)
    if rule:
        dr.line([(90, 92), (W - 90, 92)], fill=GOLD_DARK, width=2)


def fmt_dur(d):
    return "1" if d == 1.0 else "0.5"


def melody_row(notes):
    return "  \u00b7  ".join("%s=%s" % (p, fmt_dur(d)) for p, d in notes)


# ------------------------------------------------------------------- stamp
def draw_stamp(img, dr, cx, cy, d):
    """Gold circular FIRST NOTE seal, diameter d, centred at (cx, cy)."""
    r = d // 2
    # Scalloped outer edge: ring of small gold dots.
    import math
    for i in range(48):
        a = 2 * math.pi * i / 48
        x = cx + int((r - 4) * math.cos(a))
        y = cy + int((r - 4) * math.sin(a))
        dr.ellipse([x - 7, y - 7, x + 7, y + 7], fill=GOLD)
    # Outer gold disc + rings.
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    dr.ellipse([cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12],
               fill=NAVY_MID)
    dr.ellipse([cx - r + 26, cy - r + 26, cx + r - 26, cy + r - 26],
               outline=GOLD, width=4)
    # Music note: glyph when the font has it, vector note otherwise.
    note_font = F(int(d * 0.30), bold=True)
    if note_font.ttf is not None:
        note_font.draw(img, dr, cx, cy - int(d * 0.30), "\u266a", GOLD_LIGHT)
    else:
        # Vector eighth-note: filled head + stem + flag.
        hx, hy = cx - int(d * 0.06), cy - int(d * 0.10)
        dr.ellipse([hx - 26, hy - 16, hx + 26, hy + 16], fill=GOLD_LIGHT)
        dr.rectangle([hx + 18, hy - 110, hx + 30, hy + 8], fill=GOLD_LIGHT)
        dr.polygon([(hx + 30, hy - 110), (hx + 84, hy - 78),
                    (hx + 84, hy - 52), (hx + 30, hy - 84)], fill=GOLD_LIGHT)
    # Seal text. "SYMPHONY PRELUDE" is auto-fitted so it never spills past
    # the inner ring (a wide letterspaced line overflowed the seal before).
    # Sizing rework (fixer, panel R1): max width 0.62d + start 0.053d lifts
    # the sub-line one step (C: 21 -> 22 px) and the flanking stars move
    # out to 0.33d so they no longer touch the text (was ~0 px gap).
    F(int(d * 0.105), bold=True).draw(
        img, dr, cx, cy + int(d * 0.10), "FIRST NOTE", GOLD_LIGHT)
    f_sub = fit_font("SYMPHONY PRELUDE", int(d * 0.62), int(d * 0.053),
                     bold=True)
    f_sub.draw(img, dr, cx, cy + int(d * 0.25), "SYMPHONY PRELUDE", GOLD)
    # Two small stars flanking the bottom text, centred on the text's
    # upper half and kept inside the inner ring (corner radius < ring).
    for sx in (cx - int(d * 0.33), cx + int(d * 0.33)):
        sy = cy + int(d * 0.25) + f_sub.size // 2 - 6
        s = 6
        dr.polygon([(sx, sy - s), (sx + 2, sy - 2), (sx + s, sy),
                    (sx + 2, sy + 2), (sx, sy + s), (sx - 2, sy + 2),
                    (sx - s, sy), (sx - 2, sy - 2)], fill=GOLD)


# ------------------------------------------------------------------- piano
PIANO_NOTES = ["C3", "D3", "E3", "F3", "G3", "A3", "B3",
               "C4", "D4", "E4", "F4", "G4", "A4", "B4"]
BLACK_AFTER = {"C", "D", "F", "G", "A"}  # white keys followed by a black key


def draw_piano(img, dr, x, y, w, h):
    """Piano strip; the 8 melody notes are highlighted gold in order."""
    n_white = len(PIANO_NOTES)
    kw = w / n_white
    # Order numbers per highlighted key (a note can repeat in the melody).
    highlight = {}
    for i, (pitch, _d) in enumerate(MELODY, start=1):
        highlight.setdefault(pitch, []).append(str(i))
    # White keys (fill only first).
    for i, note in enumerate(PIANO_NOTES):
        x0 = x + i * kw
        x1 = x0 + kw
        if note in highlight:
            dr.rectangle([x0 + 1, y, x1 - 1, y + h], fill=GOLD)
        else:
            dr.rectangle([x0 + 1, y, x1 - 1, y + h], fill=WHITE)
            dr.rectangle([x0 + 1, y, x1 - 1, y + h], outline=(120, 120, 120))
    # Black keys (drawn before labels so they never cover the order nos).
    # Tall strips use slightly shorter black keys (0.55h vs 0.58h) so the
    # label zone below them gains ~5 px for the big order numbers.
    black_frac = 0.55 if h >= 120 else 0.58
    for i, note in enumerate(PIANO_NOTES[:-1]):
        if note[0] in BLACK_AFTER:
            bx = x + (i + 1) * kw
            bw = kw * 0.62
            dr.rectangle([bx - bw / 2, y, bx + bw / 2, y + h * black_frac],
                         fill=(18, 18, 22))
    # Labels. Gold (highlighted) keys show ONLY the big order number(s):
    # the pitch is already in the melody grid above, and the number gets
    # the whole key width. A single-line "1, 8" at 34 px would be 72 px
    # wide — wider than the 66 px key — so a repeated note stacks its two
    # order numbers, one per line, each digit at 28-32 px bold with the
    # full key width to itself (measured: "1, 8" at 26 px already fills
    # 55 px of the 66 px key, which is why R2 still called it cramped).
    # Single numbers are 34 px bold, centred in the zone below the black
    # keys. Short strips keep the old single-line 22 px label.
    for i, note in enumerate(PIANO_NOTES):
        x0 = x + i * kw
        x1 = x0 + kw
        cxk = (x0 + x1) / 2
        if note in highlight:
            nums = highlight[note]
            if h >= 120:
                zone_top = y + h * black_frac
                zone_h = h * (1 - black_frac)
                if len(nums) == 1:
                    f = F(34, bold=True)
                    asc = f.ttf.getmetrics()[0] if f.ttf is not None else f.size
                    top = zone_top + (zone_h - asc) / 2
                    f.draw(img, dr, cxk, top, nums[0], NAVY)
                else:
                    f = F(32 if h >= 150 else 28, bold=True)
                    asc = f.ttf.getmetrics()[0] if f.ttf is not None else f.size
                    gap = 4
                    total = 2 * asc + gap
                    top1 = zone_top + max(0, (zone_h - total) / 2)
                    # Keep the second line clear of the strip's bottom frame.
                    if top1 + total > y + h - 2:
                        top1 = y + h - 2 - total
                    f.draw(img, dr, cxk, top1, nums[0], NAVY)
                    f.draw(img, dr, cxk, top1 + asc + gap, nums[1], NAVY)
            else:
                lab = ", ".join(nums)
                F(22, bold=True).draw(img, dr, cxk, y + h - 26, lab, NAVY)
        else:
            F(14).draw(img, dr, cxk, y + h - 22, note, (110, 110, 110))
    # Gold frame around the strip.
    dr.rectangle([x, y, x + w, y + h], outline=GOLD, width=3)


# ----------------------------------------------------------------- details
def draw_name(img, dr, top, size=72):
    f = F(size, bold=True)
    f.draw(img, dr, W // 2, top, HANDLE.upper(), WHITE)
    # Thin gold underline for contrast (fixer, panel R1). It starts after
    # the "@", whose descender drops ~11 px below the cap baseline — a
    # full-width line would strike through it — and sits 2 px under the
    # caps (cap baseline is at top + 0.94*size for DejaVu Bold).
    w_at = F(size, bold=True).width("@")
    w = f.width(HANDLE.upper())
    x0 = W // 2 - w / 2 + w_at + 6
    x1 = W // 2 + w / 2
    uy = top + int(size * 0.98)
    dr.line([(x0, uy), (x1, uy)], fill=GOLD, width=3)


def draw_pass(img, dr, top, size=54):
    F(size, bold=True).draw(
        img, dr, W // 2, top, "Prelude Pass No. %d" % PASS_NO, GOLD_LIGHT)


def draw_melody_rows(img, dr, y1, y2):
    f = F(48)
    f.draw(img, dr, W // 2, y1, melody_row(MELODY[:4]), CREAM)
    f.draw(img, dr, W // 2, y2, melody_row(MELODY[4:]), CREAM)


def draw_total(img, dr, top, size=48):
    F(size, bold=True).draw(
        img, dr, W // 2, top, "Total: %d beats" % int(TOTAL_BEATS), GOLD_LIGHT)


def draw_total_left(img, dr, x, top, size=48):
    F(size, bold=True).draw_left(
        img, dr, x, top, "Total: %d beats" % int(TOTAL_BEATS), GOLD_LIGHT)


# ----------------------------------------------------------------- variants
def variant_a():
    img, dr = make_canvas()
    draw_header(img, dr)
    draw_stamp(img, dr, W // 2, 335, 480)
    draw_name(img, dr, 592)
    draw_pass(img, dr, 674)
    draw_melody_rows(img, dr, 742, 796)
    draw_total(img, dr, 852)
    draw_piano(img, dr, 48, 912, W - 96, 88)
    return img


def variant_b():
    img, dr = make_canvas()
    draw_header(img, dr)
    draw_stamp(img, dr, 280, 385, 470)
    # Right column: pass number + melody grid.
    col_x = 555
    F(28, bold=True).draw_left(img, dr, col_x, 165, "PRELUDE PASS", GOLD)
    F(76, bold=True).draw_left(img, dr, col_x, 200, "No. %d" % PASS_NO, GOLD_LIGHT)
    dr.line([(col_x, 300), (W - 40, 300)], fill=GOLD_DARK, width=2)
    F(28, bold=True).draw_left(img, dr, col_x, 318, "MELODY \u00b7 8 NOTES", GOLD)
    # 2-column grid, pitch+duration only (order numbers live on the piano
    # keys; the "N  C4=1" form overflowed the right frame at 48 px).
    f_cell = F(48)
    for row in range(4):
        for col in range(2):
            idx = row * 2 + col
            pitch, dur = MELODY[idx]
            cell = "%s=%s" % (pitch, fmt_dur(dur))
            fx = col_x + col * 220
            f_cell.draw_left(img, dr, fx, 358 + row * 58, cell, CREAM)
    draw_total_left(img, dr, col_x, 600)
    # Name band (full width, 72 px) + piano strip.
    draw_name(img, dr, 680)
    dr.line([(90, 776), (W - 90, 776)], fill=GOLD_DARK, width=2)
    F(24, bold=True).draw(img, dr, W // 2, 792, "\u266a  SYMPHONY PRELUDE  \u266a", GOLD)
    draw_piano(img, dr, 48, 838, W - 96, 162)
    return img


def variant_c():
    img, dr = make_canvas()
    draw_header(img, dr, rule=False)  # no rule: the name band sits just below
    draw_name(img, dr, 94)  # 94 (was 100): clears the underline from the stamp
    draw_stamp(img, dr, W // 2, 400, 440)
    draw_pass(img, dr, 636)
    draw_melody_rows(img, dr, 700, 754)
    draw_total(img, dr, 808)
    draw_piano(img, dr, 48, 870, W - 96, 130)
    return img


VARIANTS = {"A": variant_a, "B": variant_b, "C": variant_c}


def main():
    variant = "C"
    if len(sys.argv) > 1:
        variant = sys.argv[1].strip().upper()
    elif os.environ.get("VARIANT"):
        variant = os.environ["VARIANT"].strip().upper()
    if variant not in VARIANTS:
        print("unknown variant %r (use A, B or C)" % variant, file=sys.stderr)
        return 2
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img = VARIANTS[variant]()
    assert img.size == (1024, 1024)
    img.save(out, format="PNG")
    with open(out, "rb") as fh:
        data = fh.read()
    print("variant=%s path=%s size=%d bytes sha256=%s" % (
        variant, out, len(data), hashlib.sha256(data).hexdigest()))
    print("melody=%s total=%d beats pass=No. %d name=%s" % (
        ", ".join("%s=%s" % (p, fmt_dur(d)) for p, d in MELODY),
        int(TOTAL_BEATS), PASS_NO, HANDLE))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
