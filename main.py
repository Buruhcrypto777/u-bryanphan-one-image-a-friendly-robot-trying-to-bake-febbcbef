#!/usr/bin/env python3
"""A friendly little kitchen robot proudly presents a lopsided sourdough.

Pure standard library. Renders at 2x supersampling and box-downsamples to a
1024x1024 PNG. The single comic idea: earnest effort, flour everywhere, and
one gloriously crooked loaf held up like a trophy.
"""
import math
import os
import struct
import zlib

SS = 2
OUT = 1024
W = H = OUT * SS
buf = bytearray(W * H * 3)


def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)


def fill_span(y, x0, x1, color, alpha=255):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(math.ceil(x0)))
    x1 = min(W - 1, int(math.floor(x1)))
    if x1 < x0:
        return
    base = (y * W + x0) * 3
    n = x1 - x0 + 1
    if alpha >= 255:
        buf[base:base + n * 3] = bytes(color) * n
    else:
        a = alpha / 255.0
        ia = 1.0 - a
        r, g, b = color
        for i in range(base, base + n * 3, 3):
            buf[i] = clamp(buf[i] * ia + r * a)
            buf[i + 1] = clamp(buf[i + 1] * ia + g * a)
            buf[i + 2] = clamp(buf[i + 2] * ia + b * a)


def fill_poly(points, color, alpha=255):
    ys = [p[1] for p in points]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(H - 1, int(math.ceil(max(ys))))
    edges = []
    m = len(points)
    for i in range(m):
        x_a, y_a = points[i]
        x_b, y_b = points[(i + 1) % m]
        if y_a != y_b:
            edges.append((x_a, y_a, x_b, y_b))
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for x_a, y_a, x_b, y_b in edges:
            if (y_a <= yc < y_b) or (y_b <= yc < y_a):
                t = (yc - y_a) / (y_b - y_a)
                xs.append(x_a + t * (x_b - x_a))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_span(y, xs[i], xs[i + 1], color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255, rot=0.0, n=56):
    cr, sr = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
    fill_poly(pts, color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha, n=40)


def rounded_rect(cx, cy, w, h, r, color, alpha=255):
    pts = []
    for ccx, ccy, a0 in ((cx + w/2 - r, cy - h/2 + r, -90),
                         (cx + w/2 - r, cy + h/2 - r, 0),
                         (cx - w/2 + r, cy + h/2 - r, 90),
                         (cx - w/2 + r, cy - h/2 + r, 180)):
        for i in range(13):
            a = math.radians(a0 + 90 * i / 12)
            pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
    fill_poly(pts, color, alpha)


def rect(x0, y0, x1, y1, color, alpha=255):
    fill_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color, alpha)


def capsule(x0, y0, x1, y1, r, color, alpha=255):
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length * r, dx / length * r
    fill_poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
               (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color, alpha)
    circle(x0, y0, r, color, alpha)
    circle(x1, y1, r, color, alpha)


def polyline(points, r, color, alpha=255):
    for a, b in zip(points, points[1:]):
        capsule(a[0], a[1], b[0], b[1], r, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, r, color, alpha=255, n=40):
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / n),
            cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    polyline(pts, r, color, alpha)


def sparkle(cx, cy, s, color, alpha=255):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rad = s if i % 2 == 0 else s * 0.28
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    fill_poly(pts, color, alpha)


def s(v):
    return v * SS


# Palette
CREAM = (255, 243, 220)
CREAM_SH = (232, 205, 168)
TEAL = (38, 150, 150)
TEAL_D = (24, 105, 112)
COPPER = (205, 125, 70)
FACE = (34, 48, 66)
EYE = (150, 235, 245)
PINK = (255, 150, 145)
CRUST = (196, 116, 48)
CRUST_L = (232, 164, 82)
CRUST_D = (145, 76, 34)
FLOUR = (255, 252, 244)


def background():
    # Warm kitchen wall, gentle vertical gradient.
    top = (255, 226, 185)
    bot = (250, 196, 150)
    for y in range(H):
        t = y / H
        c = tuple(clamp(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        fill_span(y, 0, W - 1, c)
    # Big soft halo behind the hero, like a stage light.
    circle(s(512), s(470), s(405), (255, 237, 198))
    circle(s(512), s(470), s(330), (255, 244, 214))
    # Arched window hint, kept quiet on the left.
    rounded_rect(s(150), s(285), s(190), s(330), s(90), (252, 216, 172))
    rounded_rect(s(150), s(285), s(158), s(298), s(76), (255, 240, 210))
    capsule(s(150), s(145), s(150), s(425), s(6), (238, 190, 140))
    capsule(s(78), s(285), s(222), s(285), s(6), (238, 190, 140))
    # A small shelf with two jars on the right, low contrast.
    rect(s(790), s(300), s(985), s(316), (212, 160, 112))
    rounded_rect(s(845), s(252), s(66), s(92), s(16), (255, 248, 232))
    rounded_rect(s(845), s(212), s(52), s(20), s(8), TEAL)
    ellipse(s(845), s(272), s(24), s(20), FLOUR)
    rounded_rect(s(935), s(262), s(54), s(72), s(14), (255, 248, 232))
    rounded_rect(s(935), s(230), s(44), s(18), s(8), COPPER)
    ellipse(s(935), s(278), s(18), s(15), (240, 200, 140))
    # Floor band low in frame; the robot stands on it.
    rect(0, s(868), W, H, (176, 112, 74))
    rect(0, s(868), W, s(888), (205, 142, 92))
    for x in (110, 760):
        capsule(s(x), s(938), s(x + 110), s(938), s(4), (150, 92, 58))
    # Spilled flour on the floor (feet will stand in it).
    ellipse(s(512), s(918), s(265), s(30), (250, 238, 218))
    ellipse(s(268), s(892), s(78), s(16), (250, 238, 218))
    ellipse(s(766), s(894), s(72), s(15), (250, 238, 218))
    ellipse(s(442), s(916), s(76), s(15), (196, 140, 96))
    ellipse(s(582), s(916), s(76), s(15), (196, 140, 96))


def flour_puff(cx, cy, scale, alpha=200):
    for dx, dy, r in ((-34, 8, 30), (0, -12, 40), (36, 10, 30), (8, 16, 34)):
        circle(s(cx + dx * scale), s(cy + dy * scale), s(r * scale), FLOUR, alpha)


def splat(cx, cy, rx, ry):
    """Irregular flour splat: alternating-radius blob, never a neat oval."""
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        k = 1.0 + 0.13 * math.sin(3 * a + cx * 0.01) + 0.07 * math.sin(5 * a + cy * 0.01)
        pts.append((s(cx + rx * k * math.cos(a)), s(cy + ry * k * math.sin(a))))
    fill_poly(pts, FLOUR)


def robot():
    # Feet and stubby legs, standing in the spilled flour.
    capsule(s(452), s(838), s(452), s(884), s(23), TEAL_D)
    capsule(s(572), s(838), s(572), s(884), s(23), TEAL_D)
    ellipse(s(442), s(902), s(64), s(25), TEAL)
    ellipse(s(582), s(902), s(64), s(25), TEAL)
    ellipse(s(432), s(893), s(42), s(14), (74, 184, 178))
    ellipse(s(572), s(893), s(42), s(14), (74, 184, 178))

    # Body: a plump rounded can, outlined so it reads against the halo.
    rounded_rect(s(512), s(692), s(338), s(318), s(122), CREAM_SH)
    rounded_rect(s(512), s(688), s(326), s(310), s(118), CREAM)
    ellipse(s(618), s(700), s(58), s(132), (246, 228, 196))
    ellipse(s(414), s(612), s(44), s(96), (255, 252, 240))
    # Apron below the tray line.
    rounded_rect(s(512), s(748), s(224), s(190), s(72), (196, 228, 222))
    capsule(s(436), s(672), s(588), s(672), s(9), TEAL)
    # Apron pocket with a tiny wheat sprig.
    rounded_rect(s(512), s(798), s(118), s(68), s(22), (168, 208, 200))
    capsule(s(512), s(826), s(512), s(776), s(5), (196, 150, 70))
    for dy in (0, 15, 30):
        capsule(s(512), s(816 - dy), s(489), s(799 - dy), s(5), (216, 170, 84))
        capsule(s(512), s(816 - dy), s(535), s(799 - dy), s(5), (216, 170, 84))

    # Neck.
    rect(s(484), s(492), s(540), s(540), TEAL_D)
    ellipse(s(512), s(532), s(54), s(15), TEAL)

    # Ear dials, clear of the head silhouette.
    circle(s(318), s(348), s(47), TEAL)
    circle(s(706), s(348), s(47), TEAL)
    circle(s(318), s(348), s(28), COPPER)
    circle(s(706), s(348), s(28), COPPER)
    circle(s(318), s(348), s(11), (255, 220, 160))
    circle(s(706), s(348), s(11), (255, 220, 160))

    # Antenna first so its stem tucks behind the head outline.
    capsule(s(512), s(210), s(512), s(140), s(9), TEAL_D)
    # Head with a warm outline against the pale halo.
    rounded_rect(s(512), s(346), s(380), s(316), s(142), CREAM_SH)
    rounded_rect(s(512), s(342), s(368), s(308), s(138), CREAM)
    ellipse(s(632), s(396), s(56), s(112), (246, 228, 196))
    ellipse(s(408), s(262), s(62), s(44), (255, 253, 244))
    circle(s(512), s(122), s(28), (255, 190, 80))
    circle(s(502), s(112), s(10), (255, 240, 190))
    sparkle(s(564), s(102), s(19), (255, 205, 95))

    # Face screen.
    rounded_rect(s(512), s(362), s(292), s(220), s(94), FACE)
    ellipse(s(432), s(296), s(72), s(30), (72, 96, 124))

    # Raised earnest eyebrows.
    arc(s(442), s(310), s(42), s(25), math.radians(205), math.radians(330), s(8), EYE)
    arc(s(582), s(310), s(42), s(25), math.radians(210), math.radians(335), s(8), EYE)
    # Big eyes glancing down at the loaf: proud check, is it still perfect?
    ellipse(s(442), s(366), s(40), s(52), (245, 253, 255))
    ellipse(s(582), s(366), s(40), s(52), (245, 253, 255))
    circle(s(446), s(382), s(23), (24, 34, 52))
    circle(s(586), s(382), s(23), (24, 34, 52))
    circle(s(454), s(373), s(8), (255, 255, 255))
    circle(s(594), s(373), s(8), (255, 255, 255))
    circle(s(437), s(392), s(4), EYE)
    circle(s(577), s(392), s(4), EYE)
    # Rosy cheeks and a small proud smile, fully clear of the loaf.
    ellipse(s(400), s(430), s(30), s(17), PINK)
    ellipse(s(624), s(430), s(30), s(17), PINK)
    arc(s(512), s(420), s(33), s(27), math.radians(25), math.radians(155), s(8), EYE)


def arms_and_loaf():
    # Arms swing wide, elbows out, presenting the tray from underneath.
    capsule(s(366), s(632), s(272), s(722), s(33), TEAL)
    capsule(s(658), s(632), s(752), s(722), s(33), TEAL)
    capsule(s(272), s(722), s(306), s(676), s(29), TEAL)
    capsule(s(752), s(722), s(718), s(676), s(29), TEAL)
    circle(s(366), s(632), s(41), COPPER)
    circle(s(658), s(632), s(41), COPPER)
    circle(s(366), s(632), s(16), (255, 205, 140))
    circle(s(658), s(632), s(16), (255, 205, 140))

    # Tray, lower than the chin so face and apron both read.
    ellipse(s(512), s(688), s(244), s(40), (112, 120, 134))
    ellipse(s(512), s(677), s(244), s(40), (176, 186, 196))
    ellipse(s(512), s(673), s(212), s(31), (206, 215, 223))
    ellipse(s(408), s(676), s(80), s(14), FLOUR)
    ellipse(s(622), s(680), s(66), s(12), FLOUR)

    # THE LOAF: gloriously lopsided. High proud dome on the left,
    # sagging shoulder on the right, flat base on the tray.
    ellipse(s(512), s(648), s(200), s(40), (166, 94, 42))
    ellipse(s(448), s(588), s(152), s(92), CRUST, rot=math.radians(-10))
    ellipse(s(604), s(618), s(112), s(58), CRUST, rot=math.radians(-3))
    # Scoring: three short pale slashes following the slope, no dark core.
    for cx, cy in ((402, 550), (488, 568), (570, 594)):
        fill_poly([(s(cx - 36), s(cy + 13)), (s(cx - 8), s(cy - 7)),
                   (s(cx + 36), s(cy - 15)), (s(cx + 8), s(cy + 4))],
                  (255, 240, 210))
    # Flour dusting on the crust.
    for x, y, r in ((412, 514, 8), (438, 508, 6), (392, 524, 6),
                    (548, 546, 7), (570, 554, 5), (652, 608, 6),
                    (364, 586, 5), (500, 522, 4), (616, 576, 4)):
        circle(s(x), s(y), s(r), (248, 230, 198))
    # A tiny bubble-ear on the high side: extra comedy.
    circle(s(322), s(540), s(27), CRUST_L)
    circle(s(315), s(531), s(11), (248, 205, 135))
    ellipse(s(318), s(528), s(14), s(7), FLOUR, rot=math.radians(-20))

    # Oven mitts gripping the tray ends, drawn last so they read in front.
    ellipse(s(296), s(674), s(50), s(40), (226, 92, 82), rot=math.radians(-22))
    ellipse(s(728), s(674), s(50), s(40), (226, 92, 82), rot=math.radians(22))
    ellipse(s(284), s(657), s(28), s(18), (248, 140, 126), rot=math.radians(-22))
    ellipse(s(740), s(657), s(28), s(18), (248, 140, 126), rot=math.radians(22))
    circle(s(330), s(646), s(17), (226, 92, 82))
    circle(s(694), s(646), s(17), (226, 92, 82))
    ellipse(s(288), s(656), s(16), s(9), FLOUR, rot=math.radians(-22))
    ellipse(s(736), s(656), s(16), s(9), FLOUR, rot=math.radians(22))
    circle(s(312), s(686), s(7), FLOUR)
    circle(s(712), s(686), s(7), FLOUR)



def flour_everywhere():
    # Splats on the head, clear of the antenna stem.
    splat(428, 220, 36, 16)
    splat(606, 224, 28, 14)
    circle(s(662), s(282), s(12), FLOUR)
    circle(s(362), s(282), s(10), FLOUR)
    # A dab on the chin edge of the screen.
    circle(s(612), s(464), s(9), FLOUR)
    circle(s(414), s(468), s(7), FLOUR)
    # Apron splats.
    for x, y, rx, ry in ((448, 744, 46, 24), (582, 790, 40, 21),
                         (496, 840, 48, 20), (600, 720, 30, 16)):
        splat(x, y, rx, ry)
    # Puffs still hanging in the air.
    flour_puff(216, 566, 0.8, 190)
    flour_puff(812, 552, 0.7, 180)
    flour_puff(742, 398, 0.45, 160)
    # Sparkles of pride around the loaf.
    sparkle(s(250), s(468), s(23), (255, 205, 95))
    sparkle(s(780), s(474), s(20), (255, 205, 95))
    sparkle(s(742), s(612), s(15), (255, 220, 140))


def downsample():
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        row0 = (2 * y) * W * 3
        row1 = (2 * y + 1) * W * 3
        orow = y * OUT * 3
        for x in range(OUT):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            o = orow + 3 * x
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) >> 2
    return bytes(out)


def write_png(path, pixels):
    raw = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    background()
    robot()
    arms_and_loaf()
    flour_everywhere()
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, downsample())
    print(f"wrote {path} ({size} bytes, {OUT}x{OUT})")


if __name__ == "__main__":
    main()
