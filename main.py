import math
import os
import struct
import zlib

W = 1024
H = 1024
INK = (58, 42, 54)
CREAM = (255, 243, 214)
WALL_TOP = (255, 214, 165)
WALL_BOT = (255, 238, 205)
FLOOR = (196, 132, 92)
FLOOR_DARK = (166, 104, 72)
TEAL = (38, 166, 154)
TEAL_DARK = (24, 118, 112)
RED = (232, 76, 76)
RED_DARK = (178, 44, 54)
GOLD = (250, 190, 64)
GOLD_DARK = (214, 144, 32)
ORANGE = (244, 141, 52)
ORANGE_DARK = (205, 102, 34)
ORANGE_LIGHT = (255, 178, 92)
PINK = (250, 150, 160)
WHITE = (255, 252, 245)
SKY = (168, 220, 240)
PURPLE = (126, 96, 180)

px = bytearray(W * H * 3)


def blend(old, new, a):
    return tuple(int(old[i] * (1 - a) + new[i] * a) for i in range(3))


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = color[0]
        px[i + 1] = color[1]
        px[i + 2] = color[2]


def get(x, y):
    i = (y * W + x) * 3
    return (px[i], px[i + 1], px[i + 2])


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            px[i] = color[0]
            px[i + 1] = color[1]
            px[i + 2] = color[2]


def ellipse(cx, cy, rx, ry, color, rot=0.0, outline=0):
    if outline:
        ellipse(cx, cy, rx + outline, ry + outline, INK, rot, 0)
    ca = math.cos(rot)
    sa = math.sin(rot)
    reach = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - reach), int(cy + reach + 1)):
        if y < 0 or y >= H:
            continue
        dy = y - cy
        for x in range(int(cx - reach), int(cx + reach + 1)):
            if x < 0 or x >= W:
                continue
            dx = x - cx
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                put(x, y, color)


def circle(cx, cy, r, color, outline=0):
    ellipse(cx, cy, r, r, color, 0.0, outline)


def polygon(points, color, outline=0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, color)
    if outline:
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            line(x1, y1, x2, y2, outline, INK)


def line(x1, y1, x2, y2, width, color):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    r = width / 2.0
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * r))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2.0, color)


def ellipse_arc(cx, cy, rx, ry, a0, a1, width, color, rot=0.0):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry)))
    ca = math.cos(rot)
    sa = math.sin(rot)
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        u = rx * math.cos(a)
        v = ry * math.sin(a)
        circle(cx + u * ca - v * sa, cy + u * sa + v * ca, width / 2.0, color)


def drop(cx, cy, size, color):
    polygon(((cx, cy - size), (cx - size * 0.62, cy + size * 0.35),
             (cx + size * 0.62, cy + size * 0.35)), color)
    circle(cx, cy + size * 0.35, size * 0.62, color)


def heart(cx, cy, size, color):
    circle(cx - size * 0.45, cy - size * 0.25, size * 0.52, color)
    circle(cx + size * 0.45, cy - size * 0.25, size * 0.52, color)
    polygon(((cx - size * 0.92, cy - size * 0.05),
             (cx + size * 0.92, cy - size * 0.05),
             (cx, cy + size)), color)


def background():
    for y in range(780):
        t = y / 780.0
        rect(0, y, W, y + 1, blend(WALL_TOP, WALL_BOT, t))
    rect(0, 780, W, H, FLOOR)
    for y in (824, 876, 932, 988):
        rect(0, y, W, y + 5, FLOOR_DARK)
    for x in (140, 420, 700, 920):
        rect(x, 780, x + 5, 824, FLOOR_DARK)
        rect(x + 90, 876, x + 95, 932, FLOOR_DARK)
    rect(0, 768, W, 782, (150, 96, 70))
    # round window with morning sun, top right
    circle(852, 168, 128, SKY, 10)
    circle(852, 168, 112, blend(SKY, WHITE, 0.25))
    circle(806, 126, 42, GOLD)
    for k in range(8):
        a = k * math.pi / 4.0
        line(806 + 52 * math.cos(a), 126 + 52 * math.sin(a),
             806 + 68 * math.cos(a), 126 + 68 * math.sin(a), 9, GOLD_DARK)
    ellipse(900, 205, 62, 24, WHITE)
    ellipse(862, 190, 44, 22, WHITE)
    line(852, 44, 852, 292, 12, (150, 96, 70))
    line(728, 168, 976, 168, 12, (150, 96, 70))
    # picture frame with a fish silhouette, top left
    rect(66, 70, 252, 216, (150, 96, 70))
    rect(82, 86, 236, 200, (255, 246, 224))
    ellipse(150, 143, 52, 26, TEAL)
    polygon(((196, 143), (228, 116), (228, 170)), TEAL_DARK)
    circle(126, 136, 6, WHITE)
    # rug
    ellipse(560, 858, 440, 118, TEAL_DARK)
    ellipse(560, 850, 428, 108, TEAL)
    ellipse(560, 850, 340, 78, blend(TEAL, WHITE, 0.22))
    ellipse(560, 850, 250, 52, blend(TEAL, WHITE, 0.38))


def cat():
    # tail curling up at the far right, striped
    arc(918, 596, 92, -2.45, 0.75, 58, ORANGE)
    for a in (-2.05, -1.45, -0.85, -0.25):
        x = 918 + 92 * math.cos(a)
        y = 596 + 92 * math.sin(a)
        line(x - 17 * math.cos(a), y - 17 * math.sin(a),
             x + 17 * math.cos(a), y + 17 * math.sin(a), 16, ORANGE_DARK)
    circle(918 + 92 * math.cos(-2.45), 596 + 92 * math.sin(-2.45), 32, ORANGE_LIGHT, 6)
    # plump body sprawled on its side
    ellipse(672, 688, 292, 168, ORANGE, -0.06, 9)
    ellipse(700, 742, 205, 104, CREAM, -0.05)
    for x, y, r in ((790, 590, 0.5), (852, 640, 0.9), (724, 566, 0.25)):
        line(x, y, x + 34 * math.sin(r), y + 58, 20, ORANGE_DARK)
    # hind leg kicked up in the air, toe beans to the sky
    ellipse(858, 760, 104, 58, ORANGE, -0.55, 8)
    ellipse(930, 700, 58, 72, ORANGE_LIGHT, -0.3, 8)
    ellipse(930, 716, 30, 36, PINK, -0.3)
    for dx, dy in ((-38, -34), (-13, -48), (14, -48), (38, -32)):
        ellipse(930 + dx, 700 + dy, 13, 17, PINK, -0.3)
    # front leg draped over a plush fish it hugs
    ellipse(612, 806, 118, 46, ORANGE, 0.18, 8)
    ellipse(648, 812, 34, 30, ORANGE_LIGHT, 0.2, 6)
    ellipse(560, 838, 84, 42, PURPLE, -0.12, 7)
    polygon(((626, 838), (686, 798), (686, 874)), PURPLE)
    circle(522, 826, 9, WHITE)
    circle(522, 826, 4, INK)
    arc(548, 838, 22, -1.1, 1.1, 7, blend(PURPLE, WHITE, 0.45))
    # head, turned toward the clock, utterly asleep
    polygon(((392, 452), (420, 338), (492, 420)), ORANGE, 8)
    polygon(((412, 432), (428, 372), (468, 416)), PINK)
    polygon(((548, 408), (622, 330), (630, 452)), ORANGE, 8)
    polygon(((566, 408), (606, 366), (610, 432)), PINK)
    circle(512, 548, 152, ORANGE, 9)
    ellipse(500, 622, 104, 72, CREAM)
    for x in (452, 512, 572):
        line(x, 408, x + 6, 452, 18, ORANGE_DARK)
    # one paw clamped over the ear nearest the noise
    ellipse(392, 500, 74, 44, ORANGE, 0.65, 8)
    ellipse(356, 452, 40, 34, ORANGE_LIGHT, 0.6, 7)
    for dx in (-18, 0, 18):
        line(356 + dx, 428, 356 + dx, 446, 6, ORANGE_DARK)
    # blissful closed eyes, tiny tongue, drool bubble
    arc(442, 540, 34, 0.25, math.pi - 0.25, 11, INK)
    arc(582, 540, 34, 0.25, math.pi - 0.25, 11, INK)
    ellipse(512, 592, 20, 14, PINK, 0, 5)
    arc(486, 606, 27, 0.15, 1.75, 9, INK)
    arc(538, 606, 27, 1.4, 3.0, 9, INK)
    ellipse(512, 648, 22, 30, PINK, 0, 5)
    line(512, 626, 512, 664, 6, RED_DARK)
    circle(452, 664, 30, blend(SKY, WHITE, 0.55), 5)
    circle(440, 652, 9, WHITE)
    for x1, y1, x2, y2 in ((404, 596, 318, 578), (404, 622, 322, 626),
                           (620, 596, 706, 578), (620, 622, 702, 626)):
        line(x1, y1, x2, y2, 7, INK)
    ellipse(408, 606, 30, 17, blend(PINK, ORANGE_LIGHT, 0.4))
    ellipse(616, 606, 30, 17, blend(PINK, ORANGE_LIGHT, 0.4))
    # sleep bubbles drifting up, bigger as they rise
    for cx, cy, r in ((430, 330, 16), (478, 268, 24), (540, 192, 34)):
        circle(cx, cy, r, blend(SKY, WHITE, 0.6), 5)
        circle(cx - r * 0.35, cy - r * 0.35, r * 0.28, WHITE)


def clock():
    # legs mid-stomp
    line(150, 716, 116, 806, 30, INK)
    line(252, 716, 292, 792, 30, INK)
    ellipse(104, 818, 46, 20, RED_DARK, -0.15, 6)
    ellipse(306, 804, 46, 20, RED_DARK, 0.2, 6)
    # left arm hoisting a huge mallet
    line(112, 600, 64, 452, 34, TEAL_DARK)
    line(64, 452, 104, 318, 24, (150, 96, 70))
    circle(64, 452, 26, GOLD, 6)
    ellipse(128, 268, 88, 56, RED, 0.65, 8)
    ellipse_arc(128, 268, 63, 36, 0, 6.29, 10, CREAM, 0.65)
    # bells shaking, hammer between them
    ellipse(112, 392, 72, 52, GOLD, -0.6, 8)
    ellipse(300, 392, 72, 52, GOLD, 0.6, 8)
    circle(82, 352, 15, GOLD_DARK)
    circle(330, 352, 15, GOLD_DARK)
    line(206, 438, 206, 372, 16, INK)
    circle(206, 362, 24, RED, 6)
    arc(96, 392, 108, 2.35, 3.95, 11, TEAL_DARK)
    arc(96, 392, 136, 2.6, 3.7, 11, TEAL)
    arc(316, 392, 108, -0.8, 0.8, 11, TEAL_DARK)
    # body and face
    circle(206, 592, 148, TEAL, 10)
    circle(206, 592, 122, CREAM, 7)
    for k in range(12):
        a = k * math.pi / 6.0
        r1 = 100 if k % 3 else 92
        line(206 + r1 * math.cos(a), 592 + r1 * math.sin(a),
             206 + 110 * math.cos(a), 592 + 110 * math.sin(a), 8, TEAL_DARK)
    line(206, 592, 206, 506, 13, INK)
    line(206, 592, 272, 640, 13, INK)
    circle(206, 592, 13, RED, 5)
    # desperate eyes locked on the cat, shouting mouth
    circle(160, 548, 27, WHITE, 6)
    circle(240, 548, 27, WHITE, 6)
    circle(172, 552, 11, INK)
    circle(252, 552, 11, INK)
    line(132, 506, 182, 524, 11, INK)
    line(268, 506, 218, 524, 11, INK)
    ellipse(202, 664, 34, 42, RED_DARK, 0, 6)
    ellipse(202, 690, 22, 16, PINK)
    ellipse(118, 620, 24, 14, blend(PINK, CREAM, 0.35))
    ellipse(292, 620, 24, 14, blend(PINK, CREAM, 0.35))
    # sweat flying off
    for cx, cy, s in ((66, 520, 26), (352, 500, 30), (322, 428, 22), (92, 440, 20)):
        drop(cx, cy, s, SKY)
    # right arm ramming a megaphone at the paw clamped over the ear
    line(322, 636, 330, 548, 34, TEAL_DARK)
    circle(330, 542, 24, GOLD, 6)
    polygon(((330, 516), (330, 570), (286, 556), (286, 532)), RED_DARK, 6)
    polygon(((330, 516), (402, 466), (402, 620), (330, 570)), RED, 8)
    polygon(((366, 492), (402, 466), (402, 620), (366, 596)), WHITE)
    ellipse(402, 543, 21, 77, RED_DARK, 0, 7)
    ellipse(402, 543, 10, 55, INK)
    # sound waves bouncing off the paw and the sleeping head
    for r in (38, 70, 102):
        arc(420, 543, r, -0.62, 0.62, 12, GOLD_DARK)


def props():
    # tipped empty bucket and its puddle: already tried that
    ellipse(150, 918, 128, 30, blend(SKY, WHITE, 0.3))
    polygon(((58, 852), (168, 826), (196, 902), (86, 928)), PURPLE, 7)
    ellipse(182, 864, 26, 44, blend(PURPLE, INK, 0.35), -0.25, 6)
    arc(112, 838, 62, 3.4, 5.6, 9, INK)
    for cx, cy in ((238, 896), (272, 922), (214, 934)):
        drop(cx, cy, 15, SKY)
    # a feather that tickled nothing, dropped by the paw
    ellipse(742, 910, 78, 24, WHITE, -0.35, 6)
    line(676, 934, 812, 884, 8, GOLD_DARK)
    for t in (0.25, 0.45, 0.65, 0.82):
        x = 676 + 136 * t
        y = 934 - 50 * t
        line(x, y, x + 16, y - 26, 6, blend(SKY, WHITE, 0.4))
    # snapped drumstick on the rug
    line(392, 928, 478, 896, 15, (150, 96, 70))
    circle(392, 928, 19, CREAM, 6)
    line(478, 896, 516, 918, 13, (150, 96, 70))
    circle(520, 920, 16, CREAM, 6)


def save(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    background()
    props()
    cat()
    clock()
    save(os.environ.get("ENTRY_OUT", "/output/entry.png"))


if __name__ == "__main__":
    main()
