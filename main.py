#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Draws one 1024x1024 PNG (gate: at most 1 MiB, 1024x1024) to
/output/entry.png with PIL only, no text anywhere. One joke,
readable at thumbnail size: inside the glowing fridge, a milk
carton in a guard cap sweeps a flashlight beam across the shelf
and catches the cake -- one slice already gone, the slice on a
plate beside it, fork still in the crumbs -- while the eggs and
the cheese watch. A wall clock with its hands at three tells the
hour without a single word.
"""

import math
import os

from PIL import Image, ImageDraw

W = H = 1024
NAVY = (16, 22, 48)
GLOW = (214, 240, 244)
GLOW_EDGE = (150, 205, 218)
SHELF = (120, 175, 192)
INK = (38, 44, 66)
WHITE = (252, 252, 250)
PINK = (244, 139, 172)
PINK_DARK = (214, 92, 132)
CREAM = (255, 236, 196)
SPONGE = (248, 205, 130)
RED = (216, 48, 64)
YELLOW = (250, 198, 64)
ORANGE = (240, 128, 48)
GREEN = (84, 176, 96)
BLUE = (70, 130, 210)
BEAM = (255, 240, 160)


def ellipse(d, box, fill, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def eyes(d, cx, cy, gap, r, look_x=0, look_y=0):
    """Two cartoon eyes with pupils glancing sideways."""
    for sx in (-gap, gap):
        ellipse(d, [cx + sx - r, cy - r, cx + sx + r, cy + r],
                WHITE, INK, 4)
        pr = max(4, r // 2)
        px, py = cx + sx + look_x, cy + look_y
        ellipse(d, [px - pr, py - pr, px + pr, py + pr], INK)


def clock(d, cx, cy, r):
    """Wall clock, hands at three, so the hour needs no text."""
    ellipse(d, [cx - r, cy - r, cx + r, cy + r], WHITE, INK, 6)
    for k in range(12):
        a = math.radians(k * 30)
        x1, y1 = cx + (r - 14) * math.sin(a), cy - (r - 14) * math.cos(a)
        x2, y2 = cx + (r - 5) * math.sin(a), cy - (r - 5) * math.cos(a)
        d.line([x1, y1, x2, y2], fill=INK, width=4)
    d.line([cx, cy, cx, cy - r + 26], fill=INK, width=8)
    d.line([cx, cy, cx + r - 18, cy], fill=RED, width=8)
    ellipse(d, [cx - 7, cy - 7, cx + 7, cy + 7], INK)


def milk_guard(d, x, y, s):
    """Milk carton standing guard: cap, stern eyes, flashlight."""
    # Carton body and folded top.
    d.polygon([(x, y), (x + s, y), (x + s, y + s * 1.7),
               (x, y + s * 1.7)], fill=WHITE, outline=INK)
    d.polygon([(x, y), (x + s // 2, y - s // 2), (x + s, y)],
              fill=(196, 226, 244), outline=INK)
    d.rectangle([x, y + s * 0.95, x + s, y + s * 1.25], fill=BLUE)
    ellipse(d, [x + s * 0.32, y + s * 1.32, x + s * 0.68, y + s * 1.62],
            BLUE, INK, 3)
    # Guard cap.
    d.pieslice([x + s * 0.08, y - s * 0.78, x + s * 0.92, y - s * 0.05],
               180, 360, fill=NAVY, outline=INK, width=4)
    d.rectangle([x + s * 0.02, y - s * 0.42, x + s * 0.98, y - s * 0.30],
                fill=NAVY, outline=INK)
    ellipse(d, [x + s * 0.42, y - s * 0.72, x + s * 0.58, y - s * 0.52],
            YELLOW, INK, 3)
    # Stern eyes and flat mouth.
    eyes(d, x + s // 2, y + s * 0.42, s // 5, s // 8, look_x=6)
    d.line([x + s * 0.38, y + s * 0.72, x + s * 0.62, y + s * 0.72],
           fill=INK, width=6)
    # Flashlight in a little arm, beam handled by the caller.
    hx, hy = x + s + 6, y + s * 0.95
    d.line([x + s, y + s * 1.05, hx + 26, hy + 12], fill=INK, width=10)
    d.polygon([(hx, hy), (hx + 44, hy - 14), (hx + 44, hy + 38),
               (hx, hy + 26)], fill=YELLOW, outline=INK)
    return hx + 44, hy + 12


def cake(d, cx, cy, r):
    """The caught cake: slice missing, guilty sideways glance."""
    # Plate.
    ellipse(d, [cx - r - 46, cy + r * 0.52, cx + r + 46, cy + r * 0.86],
            WHITE, INK, 5)
    # Body: sponge with pink frosting band.
    d.rounded_rectangle([cx - r, cy - r * 0.55, cx + r, cy + r * 0.62],
                        radius=26, fill=SPONGE, outline=INK, width=5)
    d.rounded_rectangle([cx - r, cy - r * 0.55, cx + r, cy - r * 0.05],
                        radius=26, fill=PINK, outline=INK, width=5)
    ellipse(d, [cx - r, cy - r * 0.82, cx + r, cy - r * 0.28],
            PINK, INK, 5)
    # Frosting drips.
    for i, fx in enumerate(range(-3, 4)):
        dx = cx + fx * r // 3.4
        drop = 30 + (18 if i % 2 else 0)
        ellipse(d, [dx - 17, cy - r * 0.28, dx + 17, cy - r * 0.28 + drop],
                PINK)
    # The missing slice: a wedge cut out of the right side,
    # showing pale interior walls.
    d.polygon([(cx + r * 0.25, cy - r * 0.55), (cx + r, cy - r * 0.30),
               (cx + r, cy + r * 0.62), (cx + r * 0.25, cy + r * 0.62)],
              fill=CREAM, outline=INK)
    d.line([cx + r * 0.25, cy - r * 0.55, cx + r * 0.25, cy + r * 0.62],
           fill=PINK_DARK, width=7)
    # Cherries on the part that is still pretending to be whole.
    for fx in (-0.62, -0.25, 0.08):
        x, y = cx + fx * r, cy - r * 0.72
        d.line([x, y - 8, x + 14, y - 34], fill=GREEN, width=5)
        ellipse(d, [x - 20, y - 20, x + 20, y + 20], RED, INK, 4)
        ellipse(d, [x - 11, y - 13, x - 2, y - 4], WHITE)
    # Guilty face: eyes sliding toward the slice, wobbly mouth.
    eyes(d, cx - r * 0.28, cy + r * 0.16, r // 4, r // 7, look_x=9)
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((cx - r * 0.52 + t * r * 0.5,
                    cy + r * 0.42 + 7 * math.sin(t * math.pi * 4)))
    d.line(pts, fill=INK, width=6)
    # One big sweat drop.
    sx, sy = cx - r * 0.78, cy - r * 0.30
    d.polygon([(sx, sy - 34), (sx - 17, sy + 12), (sx + 17, sy + 12)],
              fill=(120, 200, 240), outline=INK)
    ellipse(d, [sx - 17, sy - 4, sx + 17, sy + 26], (120, 200, 240))


def slice_and_fork(d, x, y, s):
    """The stolen slice on its own plate, fork left in the crumbs."""
    ellipse(d, [x - s * 0.7, y + s * 0.55, x + s * 0.9, y + s * 0.95],
            WHITE, INK, 5)
    d.polygon([(x - s * 0.55, y + s * 0.6), (x + s * 0.55, y - s * 0.5),
               (x + s * 0.55, y + s * 0.6)], fill=CREAM, outline=INK)
    d.polygon([(x + s * 0.38, y - s * 0.36), (x + s * 0.55, y - s * 0.5),
               (x + s * 0.55, y + s * 0.6), (x + s * 0.38, y + s * 0.6)],
              fill=PINK, outline=INK)
    ellipse(d, [x + s * 0.28, y - s * 0.72, x + s * 0.62, y - s * 0.38],
            RED, INK, 4)
    # Fork stuck at an angle, tines in the slice.
    fx, fy = x + s * 0.95, y - s * 0.95
    d.line([fx, fy, x + s * 0.30, y + s * 0.05], fill=(170, 180, 196),
           width=11)
    for k in (-1, 0, 1):
        d.line([x + s * 0.30 + k * 12, y + s * 0.05 - abs(k) * 4,
                x + s * 0.16 + k * 12, y + s * 0.30],
               fill=(170, 180, 196), width=6)
    # Crumbs: the evidence.
    for dx, dy, r in [(-70, 66, 8), (-38, 78, 6), (6, 70, 7),
                      (44, 80, 5), (-96, 52, 5)]:
        ellipse(d, [x + dx - r, y + dy - r, x + dx + r, y + dy + r],
                SPONGE, INK, 2)


def eggs(d, x, y, s):
    """Egg carton audience, all eyes on the cake."""
    d.rounded_rectangle([x, y + s * 0.55, x + s * 2.2, y + s * 1.05],
                        radius=14, fill=(214, 188, 152), outline=INK,
                        width=5)
    for i in range(4):
        ex = x + s * (0.32 + i * 0.52)
        ellipse(d, [ex - s * 0.24, y, ex + s * 0.24, y + s * 0.72],
                (255, 248, 232), INK, 4)
        eyes(d, ex, y + s * 0.34, s // 9, s // 11, look_x=3, look_y=2)


def cheese(d, x, y, s):
    """Cheese wedge witness, gasping."""
    d.polygon([(x, y + s), (x + s * 1.5, y + s), (x + s * 1.5, y)],
              fill=YELLOW, outline=INK)
    for hx, hy, r in [(0.95, 0.78, 0.16), (1.25, 0.45, 0.12),
                      (0.55, 0.88, 0.10)]:
        ellipse(d, [x + s * (hx - r), y + s * (hy - r),
                    x + s * (hx + r), y + s * (hy + r)],
                (232, 168, 44), INK, 3)
    eyes(d, x + s * 1.05, y + s * 0.62, s // 6, s // 8, look_x=-6)
    ellipse(d, [x + s * 0.98, y + s * 0.80, x + s * 1.14, y + s * 0.96],
            INK)


def jar(d, x, y, s, fill):
    d.rounded_rectangle([x, y, x + s, y + s * 1.35], radius=16,
                        fill=fill, outline=INK, width=5)
    d.rectangle([x - 4, y - 20, x + s + 4, y + 6], fill=RED, outline=INK)
    ellipse(d, [x + s * 0.18, y + s * 0.30, x + s * 0.44, y + s * 0.72],
            (255, 255, 255))


def carrot(d, x, y, s):
    d.polygon([(x, y), (x + s, y), (x + s // 2, y + s * 1.9)],
              fill=ORANGE, outline=INK)
    for dx in (-18, 0, 18):
        d.line([x + s // 2, y, x + s // 2 + dx, y - 52],
               fill=GREEN, width=10)
    eyes(d, x + s // 2, y + s * 0.42, s // 6, s // 9, look_y=-3)


def draw():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img, "RGBA")
    # Fridge interior: one big glowing box in the dark kitchen.
    d.rounded_rectangle([70, 50, 954, 974], radius=42, fill=GLOW,
                        outline=GLOW_EDGE, width=10)
    d.rounded_rectangle([104, 84, 920, 940], radius=30,
                        outline=(255, 255, 255), width=4)
    # Shelves.
    for sy in (352, 700):
        d.rectangle([104, sy, 920, sy + 16], fill=SHELF)
        d.rectangle([104, sy, 920, sy + 5], fill=WHITE)
    clock(d, 852, 168, 62)
    # Top shelf: jars and the egg audience.
    jar(d, 150, 216, 86, (240, 120, 120))
    jar(d, 262, 196, 96, (150, 210, 140))
    eggs(d, 470, 232, 108)
    # Middle shelf: guard, cake, slice, cheese witness.
    milk_guard(d, 140, 470, 118)
    cake(d, 540, 560, 168)
    slice_and_fork(d, 782, 596, 108)
    # Flashlight beam last, translucent, so it visibly catches
    # the cake and the stolen slice in its cone.
    beam = [(310, 588), (896, 428), (896, 700)]
    d.polygon(beam, fill=BEAM + (72,))
    cheese(d, 768, 800, 96)
    # Bottom shelf: leftovers that slept through it.
    carrot(d, 190, 788, 84)
    d.rounded_rectangle([380, 800, 620, 922], radius=20,
                        fill=(196, 226, 244), outline=INK, width=5)
    d.rectangle([368, 782, 632, 812], fill=BLUE, outline=INK)
    eyes(d, 500, 862, 34, 17, look_x=5)
    jar(d, 664, 786, 92, (250, 214, 120))
    # Cold mist pooling at the bottom.
    for cx, cy, r in [(240, 946, 120), (480, 958, 150), (720, 946, 130)]:
        ellipse(d, [cx - r, cy - 26, cx + r, cy + 26],
                (255, 255, 255, 90))
    return img


def main():
    img = draw()
    if img.size != (1024, 1024):
        raise ValueError("entry image must be 1024x1024")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    entry_path = os.path.join(out_dir, "entry.png")
    img.save(entry_path, format="PNG", optimize=True)
    if os.path.getsize(entry_path) > 1048576:
        raise ValueError("entry image must be at most 1 MiB")


if __name__ == "__main__":
    main()
