#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded cushion, zero remorse.

Pure-stdlib editorial cartoon. Draws one 1024x1024 PNG to /output/entry.png
(falling back to ./output/entry.png when /output is not writable, for local runs).
"""
import math
import os
import random
import struct
import zlib

W = H = 1024

# --- palette -------------------------------------------------------------
INK = (58, 36, 28)          # warm brown-black outline
WALL = (250, 231, 199)
WALL_D = (243, 214, 168)
FLOOR = (196, 116, 78)
FLOOR_D = (172, 96, 62)
RUG = (154, 52, 58)
RUG_D = (128, 40, 48)
SOFA = (35, 112, 116)       # deep teal
SOFA_D = (24, 86, 92)
SOFA_L = (52, 136, 140)
CUSHION = (238, 164, 62)    # mustard throw cushion (the victim)
CUSHION_D = (205, 130, 40)
FLUFF = (255, 253, 247)
FLUFF_S = (224, 219, 205)
GOLD = (232, 168, 76)
GOLD_D = (196, 126, 48)
GOLD_L = (248, 205, 128)
CREAM = (255, 238, 205)
NOSE = (40, 28, 26)
RED = (196, 48, 52)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, int(x0)), min(self.w - 1, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h - 1, int(y1))
        row = bytes(c) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def polygon(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(xs[i], y, xs[i + 1], y, c)

    def line(self, x1, y1, x2, y2, width, c):
        dist = max(1.0, math.hypot(x2 - x1, y2 - y1))
        steps = int(dist * 1.5) + 1
        r = width / 2
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)

    def polyline(self, pts, width, c, close=False):
        seq = list(pts) + ([pts[0]] if close else [])
        for a, b in zip(seq, seq[1:]):
            self.line(a[0], a[1], b[0], b[1], width, c)

    def rounded(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, c)

    def outlined_ellipse(self, cx, cy, rx, ry, fill, ow=7):
        self.ellipse(cx, cy, rx + ow, ry + ow, INK)
        self.ellipse(cx, cy, rx, ry, fill)

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


# --- tiny 5x7 bitmap font for the caption --------------------------------
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    ".": "00000 00000 00000 00000 00000 01100 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def draw_text(cv, text, cx, cy, scale, c):
    width = len(text) * 6 * scale - scale
    x = cx - width // 2
    for ch in text:
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    cv.rect(x + rx * scale, cy + ry * scale,
                            x + rx * scale + scale - 1,
                            cy + ry * scale + scale - 1, c)
        x += 6 * scale


def puff(cv, cx, cy, r, rng):
    """One cloud of cushion stuffing: shaded rim, white lobes."""
    lobes = [(0, 0, 1.0), (-0.62, 0.18, 0.66), (0.62, 0.16, 0.7),
             (-0.3, -0.42, 0.62), (0.34, -0.4, 0.58), (0, 0.34, 0.72)]
    for dx, dy, s in lobes:
        cv.circle(cx + dx * r, cy + dy * r + r * 0.10, r * s, FLUFF_S)
    for dx, dy, s in lobes:
        cv.circle(cx + dx * r, cy + dy * r, r * s * 0.94, FLUFF)


def fluff_field(cv, rng):
    # airborne tufts drifting across the frame, kept off the dog's face
    placed = 0
    while placed < 40:
        x = rng.uniform(30, 994)
        y = rng.uniform(40, 860)
        if 350 < x < 680 and 180 < y < 480:
            continue
        puff(cv, x, y, rng.uniform(9, 28), rng)
        placed += 1
    # a settled drift along the floor
    for _ in range(30):
        x = rng.uniform(20, 1004)
        y = rng.uniform(800, 905)
        puff(cv, x, y, rng.uniform(16, 42), rng)


def draw_room(cv):
    cv.rect(0, 0, W - 1, 790, WALL)
    cv.rect(0, 790, W - 1, H - 1, FLOOR)
    for x in range(-200, 1200, 150):  # floorboards
        cv.line(x, 790, x - 90, 1024, 5, FLOOR_D)
    cv.line(0, 790, 1024, 790, 8, INK)
    # picture frame on the wall, knocked crooked by the blast
    cv.polygon([(96, 96), (300, 74), (318, 250), (114, 272)], INK)
    cv.polygon([(112, 112), (288, 92), (302, 234), (126, 254)], (186, 220, 224))
    cv.circle(205, 160, 34, CUSHION)                      # sun in the picture
    cv.polygon([(126, 254), (210, 180), (302, 234)], (96, 150, 96))
    # rug
    cv.ellipse(512, 905, 470, 105, INK)
    cv.ellipse(512, 900, 458, 96, RUG)
    cv.ellipse(512, 900, 380, 72, RUG_D)
    cv.ellipse(512, 900, 300, 52, RUG)


def draw_sofa(cv):
    # backrest
    cv.rounded(96, 330, 928, 640, 70, INK)
    cv.rounded(108, 342, 916, 628, 62, SOFA)
    # back cushions: left and right intact, middle one is the crime scene
    for x0 in (150, 640):
        cv.rounded(x0, 372, x0 + 230, 596, 42, INK)
        cv.rounded(x0 + 9, 381, x0 + 221, 587, 36, SOFA_L)
    # exploded middle back cushion: dark torn cavity with jagged mustard shell
    cv.rounded(402, 372, 622, 596, 42, INK)
    cv.rounded(411, 381, 613, 587, 36, (70, 44, 34))
    jag = [(411, 381), (470, 430), (440, 470), (500, 500), (455, 545),
           (411, 587), (411, 381)]
    cv.polygon(jag, CUSHION)
    cv.polyline(jag, 6, INK, close=True)
    jag2 = [(613, 381), (560, 440), (592, 482), (535, 515), (578, 552),
            (613, 587), (613, 381)]
    cv.polygon(jag2, CUSHION_D)
    cv.polyline(jag2, 6, INK, close=True)
    # seat base
    cv.rounded(120, 596, 904, 790, 46, INK)
    cv.rounded(132, 608, 892, 778, 40, SOFA_D)
    for x0 in (150, 640):  # intact seat cushions
        cv.rounded(x0, 606, x0 + 230, 700, 34, INK)
        cv.rounded(x0 + 8, 614, x0 + 222, 692, 28, SOFA)
    # arms
    for x0 in (62, 842):
        cv.rounded(x0, 470, x0 + 120, 806, 52, INK)
        cv.rounded(x0 + 10, 480, x0 + 110, 796, 44, SOFA)
        cv.ellipse(x0 + 60, 512, 48, 30, SOFA_L)
    # little wooden feet
    for x in (170, 820):
        cv.rect(x, 800, x + 34, 842, INK)


def draw_dog(cv, rng):
    cx = 512
    # burst cushion flaps flung open either side of him, seam stitches popped
    for flap, col in (
            ([(cx - 196, 452), (cx - 96, 500), (cx - 150, 548),
              (cx - 92, 596), (cx - 188, 640), (cx - 226, 540)], CUSHION),
            ([(cx + 196, 452), (cx + 96, 500), (cx + 150, 548),
              (cx + 92, 596), (cx + 188, 640), (cx + 226, 540)], CUSHION_D)):
        cv.polygon(flap, col)
        cv.polyline(flap, 7, INK, close=True)
    for sx, sy in ((cx - 188, 486), (cx - 172, 566), (cx + 188, 486),
                   (cx + 172, 566)):
        cv.line(sx - 12, sy - 12, sx + 12, sy + 12, 6, INK)
        cv.line(sx - 12, sy + 12, sx + 12, sy - 12, 6, INK)
    # feathered tail sweeping out to the right, mid innocent wag
    tail = [(cx + 104, 716), (cx + 196, 660), (cx + 286, 588),
            (cx + 306, 646), (cx + 238, 712), (cx + 160, 752)]
    cv.polygon(tail, GOLD)
    cv.polyline(tail, 7, INK, close=True)
    cv.polyline([(cx + 150, 716), (cx + 226, 656), (cx + 282, 612)],
                6, GOLD_D)
    # haunches planted wide and proud
    cv.outlined_ellipse(cx - 128, 700, 86, 96, GOLD)
    cv.outlined_ellipse(cx + 128, 700, 86, 96, GOLD)
    # body: upright, chest out
    cv.polygon([(cx - 118, 770), (cx - 96, 500), (cx - 40, 452),
                (cx + 40, 452), (cx + 96, 500), (cx + 118, 770)], INK)
    cv.polygon([(cx - 106, 762), (cx - 86, 508), (cx - 36, 464),
                (cx + 36, 464), (cx + 86, 508), (cx + 106, 762)], GOLD)
    # cream chest bib
    cv.polygon([(cx - 56, 760), (cx - 48, 520), (cx, 478),
                (cx + 48, 520), (cx + 56, 760)], CREAM)
    # front legs: ramrod straight, paws planted in the fluff
    for dx in (-64, 64):
        cv.rounded(cx + dx - 30, 600, cx + dx + 30, 782, 28, INK)
        cv.rounded(cx + dx - 21, 606, cx + dx + 21, 774, 22, GOLD_L)
        cv.outlined_ellipse(cx + dx, 788, 44, 24, CREAM, ow=6)
        for toe in (-16, 0, 16):
            cv.line(cx + dx + toe, 776, cx + dx + toe, 794, 5, INK)
    # ears first (behind the head), long and floppy
    cv.outlined_ellipse(cx - 128, 352, 52, 104, GOLD_D)
    cv.outlined_ellipse(cx + 128, 352, 52, 104, GOLD_D)
    # head held high
    cv.outlined_ellipse(cx, 330, 132, 118, GOLD, ow=8)
    cv.ellipse(cx, 268, 96, 58, GOLD_L)          # forehead sheen
    # muzzle
    cv.outlined_ellipse(cx, 398, 74, 52, CREAM, ow=6)
    cv.outlined_ellipse(cx, 368, 34, 24, NOSE, ow=4)
    cv.ellipse(cx - 12, 360, 11, 7, WHITE)       # nose shine
    # the smirk: one corner lifted, pure denial
    cv.line(cx, 392, cx, 414, 6, INK)
    cv.polyline([(cx - 38, 420), (cx - 8, 432), (cx + 34, 424),
                 (cx + 52, 406)], 7, INK)
    # half-lidded eyes sliding sideways, away from the evidence
    for dx in (-62, 62):
        cv.outlined_ellipse(cx + dx, 322, 27, 24, WHITE, ow=5)
        cv.circle(cx + dx + 13, 326, 11, NOSE)   # pupils parked far right
        cv.circle(cx + dx + 17, 322, 4, WHITE)
        cv.rect(cx + dx - 28, 296, cx + dx + 28, 314, GOLD)   # heavy lid
        cv.line(cx + dx - 28, 314, cx + dx + 28, 314, 7, INK)
    # one brow raised in theatrical innocence
    cv.polyline([(cx - 92, 278), (cx - 60, 262), (cx - 30, 274)], 9, INK)
    cv.polyline([(cx + 32, 282), (cx + 62, 276), (cx + 90, 284)], 9, INK)
    # collar + tag
    cv.polygon([(cx - 78, 446), (cx + 78, 446), (cx + 64, 482),
                (cx - 64, 482)], RED)
    cv.polyline([(cx - 78, 446), (cx + 78, 446), (cx + 64, 482),
                 (cx - 64, 482)], 6, INK, close=True)
    cv.outlined_ellipse(cx, 498, 20, 20, CUSHION, ow=5)
    # incriminating fluff: a tuft on the head, a speck on the nose,
    # one stuck to an ear -- evidence he has not noticed
    puff(cv, cx - 78, 218, 26, rng)
    puff(cv, cx + 38, 350, 10, rng)
    puff(cv, cx + 146, 438, 20, rng)
    puff(cv, cx - 100, 646, 18, rng)


def draw_caption(cv):
    cv.rect(0, 916, W - 1, H - 1, INK)
    draw_text(cv, "IT WAS LIKE THAT", 512, 928, 5, CREAM)
    draw_text(cv, "WHEN I GOT HERE.", 512, 972, 5, CREAM)


def main():
    rng = random.Random(1215)
    cv = Canvas(W, H, WALL)
    draw_room(cv)
    draw_sofa(cv)
    # the great drift of stuffing the dog is enthroned on
    for x, y, r in [(512, 700, 150), (392, 716, 96), (636, 716, 96),
                    (300, 660, 62), (724, 660, 62), (512, 620, 92),
                    (430, 560, 56), (596, 556, 56), (512, 486, 52)]:
        puff(cv, x, y, r, rng)
    draw_dog(cv, rng)
    # foreground fluff around (not over) the paws, spilling off the sofa
    for x, y, r in [(330, 806, 54), (694, 806, 54), (512, 848, 58),
                    (210, 760, 46), (814, 760, 46), (150, 640, 34),
                    (874, 640, 34), (262, 520, 30), (764, 512, 30)]:
        puff(cv, x, y, r, rng)
    fluff_field(cv, rng)
    # a torn cushion corner on the floor, still leaking
    cv.polygon([(120, 872), (226, 838), (252, 892), (150, 914)], CUSHION)
    cv.polyline([(120, 872), (226, 838), (252, 892), (150, 914)], 6, INK,
                close=True)
    puff(cv, 196, 858, 30, rng)
    draw_caption(cv)

    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = os.path.join("output", "entry.png")
        os.makedirs("output", exist_ok=True)
    size = cv.save_png(out)
    print(f"wrote {out} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
