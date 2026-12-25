#!/usr/bin/env python3
"""One square picture: an orange cat sitting very calmly next to a mug it
definitely did not knock over. Drawn pixel by pixel with only the standard
library (a small PNG writer on zlib + struct, no image libraries), rendered
at double size and box-downscaled so the edges come out smooth.
"""
import os
import struct
import zlib
import math

W = 1024
SS = 2
CW, CH = W * SS, W * SS
buf = bytearray(CW * CH * 3)


def put(x, y, rgb):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = rgb


def blend(x, y, rgb, a):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        buf[i] = int(buf[i] * (1 - a) + rgb[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + rgb[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + rgb[2] * a)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * SS), int(y1 * SS)):
        for x in range(int(x0 * SS), int(x1 * SS)):
            put(x, y, rgb)


def ellipse(cx, cy, rx, ry, rgb, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for y in range(int((cy - R) * SS), int((cy + R) * SS) + 1):
        for x in range(int((cx - R) * SS), int((cx + R) * SS) + 1):
            dx, dy = x / SS - cx, y / SS - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                put(x, y, rgb)


def ellipse_blend(cx, cy, rx, ry, rgb, a, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for y in range(int((cy - R) * SS), int((cy + R) * SS) + 1):
        for x in range(int((cx - R) * SS), int((cx + R) * SS) + 1):
            dx, dy = x / SS - cx, y / SS - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                blend(x, y, rgb, a)


def polygon(points, rgb):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    n = len(points)
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        py = y / SS
        nodes = []
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= py < y1) or (y1 <= py < y0):
                nodes.append(x0 + (py - y0) / (y1 - y0) * (x1 - x0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i] * SS), int(nodes[i + 1] * SS) + 1):
                put(x, y, rgb)


def line(x0, y0, x1, y1, width, rgb):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * SS) + 1
    r = width / 2.0
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, rgb)


def curve(points, width, rgb):
    # quadratic-ish smoothing through control points (Catmull-Rom)
    pts = [points[0]] + list(points) + [points[-1]]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(24):
            t = s / 24.0
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            ellipse(x, y, width / 2, width / 2, rgb)


# palette
WALL = (246, 231, 205)
WALL_D = (238, 216, 182)
TABLE = (166, 116, 74)
TABLE_D = (146, 99, 60)
TABLE_L = (186, 136, 90)
ORANGE = (238, 145, 58)
ORANGE_D = (214, 112, 36)
ORANGE_L = (250, 178, 98)
CREAM = (255, 243, 222)
PINK = (244, 150, 160)
DARK = (52, 36, 28)
COFFEE = (92, 52, 28)
COFFEE_L = (126, 78, 42)
MUG = (46, 128, 160)
MUG_D = (34, 100, 130)
MUG_L = (96, 176, 204)


def draw():
    # wall with a soft vignette feel: bands
    rect(0, 0, W, 660, WALL)
    rect(0, 560, W, 660, WALL_D)
    # window light patch on the wall, upper right
    polygon([(640, 40), (960, 40), (900, 420), (600, 420)], (252, 241, 214))
    rect(668, 60, 932, 400, (214, 234, 240))
    rect(668, 60, 932, 400, (214, 234, 240))
    polygon([(668, 400), (800, 250), (932, 400)], (188, 216, 198))
    ellipse(858, 130, 42, 42, (255, 220, 120))
    rect(790, 60, 810, 400, (250, 248, 240))
    rect(668, 220, 932, 238, (250, 248, 240))
    for (x0, y0, x1, y1) in [(660, 52, 940, 68), (660, 392, 940, 408),
                             (660, 52, 676, 408), (924, 52, 940, 408)]:
        rect(x0, y0, x1, y1, (250, 248, 240))
    # little shelf with a plant, upper left
    rect(70, 250, 330, 266, TABLE_D)
    polygon([(150, 250), (170, 196), (230, 196), (250, 250)], (196, 96, 70))
    for (cx, cy, rx, ry, rot) in [(200, 160, 26, 52, 0.0), (158, 178, 22, 44, -0.7),
                                   (242, 178, 22, 44, 0.7), (178, 140, 20, 40, -0.35),
                                   (224, 140, 20, 40, 0.35)]:
        ellipse(cx, cy, rx, ry, (86, 150, 84), rot)

    # table top
    rect(0, 660, W, W, TABLE)
    rect(0, 660, W, 676, TABLE_L)
    for i, y in enumerate([730, 812, 896, 972]):
        rect(0, y, W, y + 5, TABLE_D)
    for x in (180, 520, 860):
        rect(x, 676, x + 3, W, (156, 108, 66))

    # soft shadows
    ellipse_blend(400, 928, 265, 42, (90, 58, 34), 0.35)
    ellipse_blend(800, 892, 190, 34, (90, 58, 34), 0.30)

    # coffee spill first (under mug, reaching toward the cat)
    ellipse(782, 884, 215, 52, COFFEE)
    ellipse(700, 862, 130, 38, COFFEE)
    ellipse(880, 858, 110, 34, COFFEE)
    ellipse(618, 892, 74, 24, COFFEE)
    ellipse(760, 872, 150, 30, COFFEE_L)
    ellipse(700, 856, 70, 14, (160, 108, 64))
    for (cx, cy, r) in [(560, 862, 10), (596, 920, 8), (946, 908, 11),
                        (918, 824, 7), (660, 934, 7), (540, 906, 6)]:
        ellipse(cx, cy, r, r * 0.62, COFFEE)

    # paw prints in the coffee, walking away from the mug to the cat
    def paw(cx, cy, s, rot):
        ellipse(cx, cy, 17 * s, 13 * s, (58, 32, 16), rot)
        for dx, dy in [(-20, -16), (-7, -22), (7, -22), (20, -16)]:
            cr, sr = math.cos(rot), math.sin(rot)
            ellipse(cx + (dx * cr - dy * sr) * s, cy + (dx * sr + dy * cr) * s,
                    7 * s, 9 * s, (58, 32, 16), rot)
    paw(756, 922, 0.95, -0.4)
    paw(664, 944, 0.9, 0.3)
    paw(580, 922, 0.85, -0.3)

    # ----- the cat, sitting up straight like it pays rent -----
    # tail curled around the side
    curve([(560, 900), (660, 930), (640, 850), (575, 830)], 44, ORANGE)
    curve([(620, 902), (648, 884), (640, 852)], 46, ORANGE_D)
    ellipse(575, 828, 26, 26, ORANGE_L)
    # body
    ellipse(400, 760, 175, 185, ORANGE)
    ellipse(400, 800, 118, 140, CREAM)
    # haunches
    ellipse(262, 872, 82, 66, ORANGE, 0.35)
    ellipse(538, 872, 82, 66, ORANGE, -0.35)
    ellipse(262, 886, 52, 36, ORANGE_L, 0.35)
    ellipse(538, 886, 52, 36, ORANGE_L, -0.35)
    # front legs, paws neatly together
    rect(348, 780, 392, 922, ORANGE)
    rect(408, 780, 452, 922, ORANGE)
    ellipse(370, 786, 22, 16, ORANGE)
    ellipse(430, 786, 22, 16, ORANGE)
    ellipse(370, 926, 34, 20, CREAM)
    ellipse(430, 926, 34, 20, CREAM)
    line(358, 918, 358, 934, 4, ORANGE_D)
    line(382, 918, 382, 934, 4, ORANGE_D)
    line(418, 918, 418, 934, 4, ORANGE_D)
    line(442, 918, 442, 934, 4, ORANGE_D)
    # one front paw is suspiciously coffee-stained
    ellipse_blend(430, 924, 30, 16, COFFEE, 0.55)
    # body stripes
    for (cx, cy, rot) in [(268, 700, 0.5), (258, 770, 0.25), (532, 700, -0.5),
                          (542, 770, -0.25)]:
        ellipse(cx, cy, 42, 13, ORANGE_D, rot)

    # ears, tall and alert
    polygon([(272, 430), (252, 252), (392, 352)], ORANGE)
    polygon([(528, 430), (548, 252), (408, 352)], ORANGE)
    polygon([(292, 398), (282, 300), (362, 358)], PINK)
    polygon([(508, 398), (518, 300), (438, 358)], PINK)
    # head
    ellipse(400, 470, 178, 158, ORANGE)
    ellipse(400, 528, 122, 92, CREAM)
    # forehead stripes
    for (cx, cy, rot) in [(400, 338, 0.0), (348, 348, -0.35), (452, 348, 0.35)]:
        ellipse(cx, cy, 13, 34, ORANGE_D, rot)
    # cheek stripes
    for (cx, cy, rot) in [(248, 500, 0.25), (552, 500, -0.25),
                          (258, 552, 0.45), (542, 552, -0.45)]:
        ellipse(cx, cy, 38, 11, ORANGE_D, rot)

    # huge innocent eyes, staring straight at the viewer
    for cx in (322, 478):
        ellipse(cx, 462, 47, 55, (255, 255, 255))
        ellipse(cx, 466, 36, 45, (74, 140, 74))
        ellipse(cx, 468, 20, 34, DARK)
        ellipse(cx - 13, 442, 11, 11, (255, 255, 255))
        ellipse(cx + 12, 486, 6, 6, (255, 255, 255))
        # raised brows sell the act
        curve([(cx - 42, 392), (cx, 376), (cx + 42, 392)], 9, ORANGE_D)
    # nose and tiny mouth
    polygon([(382, 532), (418, 532), (400, 554)], PINK)
    curve([(400, 554), (400, 568), (382, 576)], 6, DARK)
    curve([(400, 554), (400, 568), (418, 576)], 6, DARK)
    # whiskers
    for (x0, y0, x1, y1) in [(300, 540, 176, 516), (300, 562, 182, 566),
                             (302, 584, 200, 618), (500, 540, 624, 516),
                             (500, 562, 618, 566), (498, 584, 600, 618)]:
        line(x0, y0, x1, y1, 5, (255, 252, 244))
    # blush, because of course
    ellipse_blend(282, 556, 34, 18, PINK, 0.45)
    ellipse_blend(518, 556, 34, 18, PINK, 0.45)

    # ----- the mug, on its side, still dripping -----
    # handle behind
    ellipse(906, 742, 58, 66, MUG_D)
    ellipse(906, 742, 36, 44, WALL_D)
    # body lying sideways (opening to the left, toward the spill)
    polygon([(700, 668), (896, 700), (896, 826), (700, 856)], MUG)
    polygon([(700, 668), (896, 700), (896, 736), (700, 708)], MUG_L)
    polygon([(700, 812), (896, 788), (896, 826), (700, 856)], MUG_D)
    # rim / opening
    ellipse(700, 762, 34, 96, MUG_D)
    ellipse(700, 762, 24, 82, (70, 44, 30))
    ellipse(694, 762, 15, 64, COFFEE)
    # drip running out of the opening
    curve([(688, 820), (672, 856), (664, 884)], 15, COFFEE)
    ellipse(662, 892, 12, 8, COFFEE)
    # a paw print stamped on the mug itself
    paw(806, 762, 1.05, 0.5)
    # one faint steam curl rising off the spill, clear of the mug
    curve([(640, 842), (626, 806), (650, 772), (638, 738)],
          7, (252, 248, 238))


def downscale():
    out = bytearray(W * W * 3)
    for y in range(W):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            o = (y * W + x) * 3
            n = SS * SS
            out[o], out[o + 1], out[o + 2] = r // n, g // n, b // n
    return bytes(out)


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(W):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    pixels = downscale()
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, pixels)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, W))


if __name__ == "__main__":
    main()
