"""Billboards: the panel block, and the animations a screen shows when nobody has given it pictures of their own.
Each animation is drawn here, frame by frame, as a grid of frames on one texture, with a small JSON beside it that
client/BillboardAds reads (assets/<ns>/billboards/<name>.json). Every brand and slogan is made up for this mod.

A picture's shape picks its screens: wide ones (2:1) for boards along a wall, square ones, and tall ones (2:3) for
blades. Nothing here flashes: a change of the whole picture's brightness is never faster than PLAN.md's limit
(three a second), and "steady lights" holds every screen on its first frame, so frame 0 of each is a good still.
"""
import math
import os
import random

from PIL import Image

import fire_escape

MODID = "cityworld_cyberpunk"
FACINGS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))

PINK, CYAN, AMBER, GREEN, PURPLE, RED, WHITE, BLUE = ((255, 60, 170), (40, 235, 255), (255, 170, 40), (70, 255, 110),
                                                      (170, 70, 255), (255, 50, 50), (235, 240, 255), (60, 110, 255))
FONT = {  # three wide, five high
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110",
    "E": "111100110100111", "F": "111100110100100", "G": "011100101101011", "H": "101101111101101",
    "I": "111010010010111", "J": "001001001101010", "K": "101101110101101", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100",
    "Q": "010101101111011", "R": "110101110101101", "S": "011100010001110", "T": "111010010010010",
    "U": "101101101101111", "V": "101101101101010", "W": "101101101111101", "X": "101101010101101",
    "Y": "101101010010010", "Z": "111001010100111", "0": "111101101101111", "1": "010110010010111",
    "2": "110001010100111", "3": "110001010001110", "4": "101101111001001", "5": "111100110001110",
    "6": "011100110101010", "7": "111001010010010", "8": "010101010101010", "9": "010101011001110",
    " ": "000000000000000", "*": "000101010101000", "-": "000000111000000", "%": "101001010100101",
    "!": "010010010000010", ".": "000000000000010", "/": "001001010100100", "+": "000010111010000",
    ":": "000010000010000",
}


class Frame:
    def __init__(self, w, h, bg=(6, 8, 14)):
        self.w, self.h = w, h
        self.px = [[bg] * w for _ in range(h)]

    def put(self, x, y, c, a=1.0):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self.px[y][x]
            self.px[y][x] = c if a >= 1 else tuple(int(o[i] + (c[i] - o[i]) * a) for i in range(3))

    def rect(self, x0, y0, x1, y1, c, a=1.0):
        for y in range(int(y0), int(y1)):
            for x in range(int(x0), int(x1)):
                self.put(x, y, c, a)

    def line(self, x0, y0, x1, y1, c, a=1.0):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / max(1, n)
            self.put(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c, a)

    def disc(self, cx, cy, r, c, a=1.0, ry=None):
        ry = r if ry is None else ry
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if ((x - cx) / max(0.5, r)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1:
                    self.put(x, y, c, a)

    def ring(self, cx, cy, r, c, ry=None):
        ry = r if ry is None else ry
        for i in range(int(r * 8) + 8):
            a = i / (r * 8 + 8) * math.tau
            self.put(round(cx + math.cos(a) * r), round(cy + math.sin(a) * ry), c)

    def text(self, x, y, s, c, scale=1, a=1.0):
        for ch in s.upper():
            g = FONT.get(ch, FONT[" "])
            for i, bit in enumerate(g):
                if bit == "1":
                    self.rect(x + (i % 3) * scale, y + (i // 3) * scale, x + (i % 3 + 1) * scale, y + (i // 3 + 1) * scale, c, a)
            x += 4 * scale
        return x

    def glow(self, strength=0.35):
        """A soft bloom: each lit pixel bleeds a little into its neighbours."""
        src = [row[:] for row in self.px]
        for y in range(self.h):
            for x in range(self.w):
                acc = [0, 0, 0]
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < self.w and 0 <= yy < self.h:
                        for i in range(3):
                            acc[i] += src[yy][xx][i]
                self.px[y][x] = tuple(min(255, int(src[y][x][i] + acc[i] / 4 * strength)) for i in range(3))

    def scanlines(self, dim=0.82):
        for y in range(0, self.h, 2):
            for x in range(self.w):
                self.px[y][x] = tuple(int(v * dim) for v in self.px[y][x])


def text_width(s, scale=1):
    return len(s) * 4 * scale - scale


def mixc(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------------------------------------------------------
# the animations: each returns (frame width, frame height, frame milliseconds, [frames])


def noodles():
    frames = []
    for f in range(16):
        fr = Frame(64, 32, (8, 14, 20))
        for y in range(32):  # a warm wash behind the bowl
            fr.rect(0, y, 26, y + 1, (40, 14, 10), 0.5 * (1 - abs(y - 18) / 20))
        fr.disc(13, 21, 10, (190, 60, 40), ry=5)  # the bowl
        fr.rect(3, 21, 24, 22, (240, 220, 190))
        fr.disc(13, 21, 9, (236, 200, 120), ry=2)  # the broth
        for k in range(3):  # noodles
            fr.line(7 + k * 4, 20, 9 + k * 4, 21, (250, 236, 180))
        fr.line(16, 8, 24, 20, (220, 190, 140))  # chopsticks
        fr.line(19, 8, 25, 19, (220, 190, 140))
        for k in range(3):  # steam, rising and swaying
            for s in range(9):
                y = 17 - s - (f % 16) * 0.0
                x = 8 + k * 5 + math.sin((s + f * 0.8 + k * 2) * 0.7) * 1.6
                fr.put(x, y - 1, (210, 230, 240), 0.55 * (1 - s / 9) * (0.6 + 0.4 * math.sin(f / 16 * math.tau + k)))
        fr.text(29, 5, "NOODLE", AMBER, 1)
        fr.text(29, 5 + 7, "HOUSE", AMBER, 1)
        fr.rect(29, 19, 61, 20, PINK)
        fr.text(29, 23, "OPEN", GREEN if (f // 8) % 2 == 0 else mixc(GREEN, (8, 14, 20), 0.55), 1)
        fr.text(48, 23, "24H", WHITE, 1)
        fr.glow()
        frames.append(fr)
    return 64, 32, 120, frames


def ticker():
    frames, line = [], "BETTER LIVING * BETTER YOU * ZENITH BIOTEK * "
    period = text_width(line) + 1
    for f in range(32):
        fr = Frame(64, 32, (4, 10, 22))
        cx, cy = 8, 11  # a hexagon mark, slowly turning its inner triangle
        pts = [(cx + math.cos(a * math.pi / 3 + math.pi / 6) * 7, cy + math.sin(a * math.pi / 3 + math.pi / 6) * 7) for a in range(7)]
        for a, b in zip(pts, pts[1:]):
            fr.line(a[0], a[1], b[0], b[1], CYAN)
        t = f / 32 * math.tau / 3
        tri = [(cx + math.cos(t + a * math.tau / 3) * 4, cy + math.sin(t + a * math.tau / 3) * 4) for a in range(4)]
        for a, b in zip(tri, tri[1:]):
            fr.line(a[0], a[1], b[0], b[1], WHITE)
        fr.text(17, 4, "ZENITH", WHITE, 2)
        fr.text(17, 15, "BIOTEK", CYAN, 1)
        fr.rect(0, 22, 64, 23, (30, 60, 90))
        off = -(f * period // 32)
        x = off
        while x < 64:
            fr.text(x, 25, line, AMBER, 1)
            x += period
        fr.glow(0.3)
        frames.append(fr)
    return 64, 32, 100, frames


def glitch():
    frames, rnd = [], random.Random("glitch")
    for f in range(24):
        fr = Frame(64, 32, (10, 4, 16))
        burst = f in (9, 10, 19)
        shift = rnd.choice((-2, -1, 1, 2)) if burst else 0
        x0 = (64 - text_width("NEXUS", 3)) // 2
        fr.text(x0 - 1 - shift, 6, "NEXUS", RED, 3, 0.8)
        fr.text(x0 + 1 + shift, 6, "NEXUS", CYAN, 3, 0.8)
        fr.text(x0, 6, "NEXUS", WHITE, 3)
        fr.text(2, 24, "MEMORY IS CHEAP", PURPLE, 1)
        if burst:  # a few rows slip sideways
            for _ in range(3):
                y = rnd.randrange(4, 22)
                row = fr.px[y]
                d = rnd.choice((-5, -3, 3, 5))
                fr.px[y] = [row[(x - d) % 64] for x in range(64)]
        sweep = (f * 3) % 40 - 4  # a soft bar drifting down
        fr.rect(0, sweep, 64, sweep + 2, (255, 255, 255), 0.06)
        fr.scanlines()
        fr.glow(0.25)
        frames.append(fr)
    return 64, 32, 90, frames


def wire():
    frames = []
    verts = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    edges = [(a, b) for a in range(8) for b in range(a + 1, 8) if sum(verts[a][i] != verts[b][i] for i in range(3)) == 1]
    for f in range(24):
        fr = Frame(64, 32, (4, 6, 16))
        horizon = 20
        for k in range(1, 7):  # a floor grid running to the horizon
            y = horizon + int(12 * (k / 6) ** 2 + ((f % 4) / 4) * (12 * ((k + 1) / 6) ** 2 - 12 * (k / 6) ** 2) * 0)
            fr.rect(0, y, 64, y + 1, PURPLE, 0.5)
        for k in range(-6, 7):
            fr.line(32 + k * 3, horizon, 32 + k * 14, 32, PURPLE, 0.5)
        a = f / 24 * math.tau / 4
        pts = []
        for (x, y, z) in verts:
            x, z = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)
            y, z = y * math.cos(0.5) - z * math.sin(0.5), y * math.sin(0.5) + z * math.cos(0.5)
            s = 7 / (3.2 + z * 0.5) * 3
            pts.append((11 + x * s * 0.36 * 3, 11 + y * s * 0.36 * 3))
        for i, j in edges:
            fr.line(pts[i][0], pts[i][1], pts[j][0], pts[j][1], CYAN)
        fr.text(24, 3, "SYNTH", PINK, 2)
        fr.text(24, 14, "ESTATES", WHITE, 1)
        fr.text(24, 22, "LIVE UP", AMBER, 1)
        fr.glow(0.3)
        frames.append(fr)
    return 64, 32, 100, frames


def sale():
    frames = []
    for f in range(16):
        fr = Frame(64, 32, (16, 6, 10))
        for x in range(-32, 64, 8):  # slanted bands sliding along, slowly
            for y in range(32):
                xx = x + y // 2 + f // 2
                fr.rect(xx, y, xx + 4, y + 1, (60, 10, 26))
        fr.text(4, 4, "SALE", AMBER, 3)
        fr.text(4, 22, "CHROME 50% OFF", WHITE, 1)
        fr.rect(51, 4, 62, 19, PINK, 0.3)
        fr.text(53, 6, "50", WHITE, 1)
        fr.text(53, 12, "50", WHITE, 1)
        frames.append(fr)
        fr.glow(0.25)
    return 64, 32, 250, frames


def eye():
    frames = []
    for f in range(20):
        fr = Frame(48, 48, (6, 6, 12))
        blink = {8: 0.5, 9: 0.1, 10: 0.5}.get(f, 1.0)
        look = math.sin(f / 20 * math.tau) * 5
        cx, cy = 24, 20
        for i in range(140):  # the lids
            a = i / 140 * math.tau
            fr.put(cx + math.cos(a) * 17, cy + math.sin(a) * 9 * blink, CYAN)
        if blink > 0.3:
            fr.disc(cx + look, cy, 6 * min(1, blink + 0.2), (30, 150, 190), ry=6 * blink)
            fr.disc(cx + look, cy, 2.5, (4, 6, 10), ry=2.5 * blink)
            fr.put(cx + look - 2, cy - 2, WHITE)
        for k in range(6):  # lashes of light
            a = math.pi + (k + 0.5) / 6 * math.pi
            fr.line(cx + math.cos(a) * 18, cy + math.sin(a) * 10, cx + math.cos(a) * 21, cy + math.sin(a) * 13, PURPLE)
        w = text_width("WE SEE YOU")
        fr.text((48 - w) // 2, 35, "WE SEE YOU", WHITE, 1)
        fr.text((48 - text_width("CIVIC WATCH")) // 2, 42, "CIVIC WATCH", PINK, 1)
        fr.scanlines(0.88)
        fr.glow(0.3)
        frames.append(fr)
    return 48, 48, 110, frames


def equaliser():
    frames, rnd = [], random.Random("eq")
    base = [rnd.random() * math.tau for _ in range(10)]
    for f in range(16):
        fr = Frame(48, 48, (10, 4, 18))
        for k in range(10):
            h = int(6 + 14 * (0.5 + 0.5 * math.sin(f / 16 * math.tau * (1 + k % 3) + base[k])))
            for y in range(h):
                c = mixc(GREEN, PINK, y / 22)
                fr.rect(4 + k * 4, 30 - y, 4 + k * 4 + 3, 31 - y, c, 1 if y % 2 == 0 else 0.35)
        fr.rect(4, 32, 44, 33, PURPLE)
        fr.text((48 - text_width("CLUB", 2)) // 2, 35, "CLUB", WHITE, 2)
        fr.text(2, 2, "404", CYAN, 1)
        fr.text(48 - text_width("LIVE") - 2, 2, "LIVE", RED if (f // 8) % 2 == 0 else mixc(RED, (10, 4, 18), 0.6), 1)
        fr.glow(0.3)
        frames.append(fr)
    return 48, 48, 110, frames


def rain():
    frames, rnd = [], random.Random("rain")
    cols = [(rnd.randrange(24), rnd.choice((1, 1, 2)), rnd.randrange(4, 9)) for _ in range(11)]
    marks = [[rnd.randrange(32) for _ in range(24)] for _ in range(11)]
    for f in range(24):
        fr = Frame(32, 48, (4, 4, 10))
        for k, (start, speed, length) in enumerate(cols):
            head = (start + f * speed) % 24
            for s in range(length):
                row = (head - s) % 24
                m = marks[k][row]
                c = WHITE if s == 0 else mixc(PINK, (4, 4, 10), s / length)
                for bit in range(3):  # a two-by-three mark, not any alphabet
                    if (m >> bit) & 1:
                        fr.put(k * 3, row * 2 + (bit % 2), c)
                    if (m >> (bit + 2)) & 1:
                        fr.put(k * 3 + 1, row * 2 + (bit % 2), c)
        fr.rect(9, 1, 23, 47, (4, 4, 10), 0.86)
        for i, ch in enumerate("STAY"):
            fr.text(13, 3 + i * 11, ch, CYAN, 2)
        fr.glow(0.25)
        frames.append(fr)
    return 32, 48, 100, frames


def soda():
    frames, rnd = [], random.Random("soda")
    bubbles = [(rnd.randrange(4, 28), rnd.randrange(48), rnd.choice((1, 2))) for _ in range(14)]
    for f in range(16):
        fr = Frame(32, 48, (4, 16, 26))
        for (x, y, speed) in bubbles:
            yy = (y - f * speed * 3) % 48
            fr.put(x + math.sin((f + y) * 0.8), yy, (150, 220, 240), 0.8)
        fr.rect(10, 10, 22, 34, (220, 40, 70))  # the can
        fr.rect(10, 10, 22, 12, (200, 204, 210))
        fr.rect(10, 32, 22, 34, (200, 204, 210))
        fr.rect(10, 10, 12, 34, (255, 255, 255), 0.25)
        fr.rect(10, 18, 22, 25, WHITE)
        fr.text(11, 19, "POP", (220, 40, 70), 1)
        tilt = math.sin(f / 16 * math.tau) * 1.5  # a star that turns
        for k in range(4):
            a = k * math.pi / 2 + tilt * 0.3
            fr.line(26, 8, 26 + math.cos(a) * 3, 8 + math.sin(a) * 3, AMBER)
        fr.text((32 - text_width("FIZZ", 2)) // 2, 37, "FIZZ", AMBER, 2)
        fr.glow(0.3)
        frames.append(fr)
    return 32, 48, 130, frames


def transit():
    frames = []
    for f in range(20):
        fr = Frame(32, 48, (6, 10, 8))
        fr.text(2, 2, "METRO", GREEN, 1)
        fr.text(24, 2, "7", WHITE, 1)
        fr.rect(2, 9, 30, 10, GREEN)
        for k, (stop, eta) in enumerate((("DOCKS", 2), ("SPIRE", 5), ("OLD TN", 9))):
            y = 13 + k * 9
            fr.text(2, y, stop, AMBER, 1)
            fr.text(26, y, str(eta), WHITE, 1)
            fr.rect(2, y + 6, 30, y + 7, (20, 40, 26))
        x = 2 + (f * 28 // 20)  # a train's mark along the foot
        fr.rect(2, 43, 30, 44, (20, 60, 34))
        fr.rect(x, 42, x + 4, 45, GREEN)
        fr.scanlines(0.9)
        fr.glow(0.25)
        frames.append(fr)
    return 32, 48, 150, frames


def weather():
    frames = []
    for f in range(24):
        fr = Frame(64, 32, (6, 10, 18))
        fr.text(2, 2, "CITY WEATHER", CYAN, 1)
        fr.rect(0, 8, 64, 9, (30, 60, 90))
        fr.disc(11, 17, 5, (70, 78, 92), ry=3)  # a cloud
        fr.disc(16, 16, 4, (86, 94, 108), ry=3)
        for k in range(5):  # rain falling from it, slanting
            y = (f + k * 3) % 9
            fr.put(7 + k * 3 - y * 0.3, 20 + y, GREEN, 0.9)
            fr.put(7 + k * 3 - y * 0.3, 21 + y, GREEN, 0.4)
        fr.text(26, 11, "31C", AMBER, 2)
        fr.text(52, 11, "PM", WHITE, 1)
        fr.text(26, 23, "ACID RAIN", GREEN if (f // 12) % 2 == 0 else mixc(GREEN, (6, 10, 18), 0.5), 1)
        fr.glow(0.3)
        frames.append(fr)
    return 64, 32, 130, frames


def orbital():
    frames, rnd = [], random.Random("stars")
    stars = [(rnd.randrange(64), rnd.randrange(32), rnd.random()) for _ in range(34)]
    for f in range(24):
        fr = Frame(64, 32, (2, 2, 10))
        for (x, y, b) in stars:  # stars drifting down as the ship climbs
            fr.put(x, (y + f * (1 + (b > 0.6))) % 32, mixc((60, 70, 110), WHITE, b))
        fr.disc(54, 40, 16, (40, 90, 160), ry=14)  # the world's limb
        fr.ring(54, 40, 16, (120, 190, 255), ry=14)
        wob = math.sin(f / 24 * math.tau) * 0.6
        fr.rect(49, 8 + wob, 53, 19 + wob, (220, 224, 230))  # the ship
        fr.line(49, 8 + wob, 51, 4 + wob, (220, 224, 230))
        fr.line(52, 8 + wob, 51, 4 + wob, (220, 224, 230))
        fr.rect(47, 16 + wob, 49, 20 + wob, RED)
        fr.rect(53, 16 + wob, 55, 20 + wob, RED)
        for k in range(4):  # its flame
            fr.put(50 + (f + k) % 2, 20 + wob + k, AMBER if k < 2 else RED, 1 - k * 0.2)
        fr.text(2, 4, "ORBITAL", WHITE, 2)
        fr.text(2, 16, "LEAVE THE", PURPLE, 1)
        fr.text(2, 23, "RAIN BEHIND", PURPLE, 1)
        fr.glow(0.3)
        frames.append(fr)
    return 64, 32, 110, frames


def sushi():
    frames = []
    for f in range(24):
        fr = Frame(64, 32, (16, 8, 8))
        fr.text((64 - text_width("BELT SUSHI", 1)) // 2, 2, "BELT SUSHI", AMBER, 1)
        fr.rect(0, 22, 64, 26, (70, 72, 78))  # the belt, its links sliding along
        for x in range(-8, 64, 4):
            fr.rect(x + (f % 4), 22, x + (f % 4) + 1, 26, (40, 42, 46))
        for k in range(4):  # plates riding it
            x = (k * 20 + f * 20 // 24 * 1 + f) % 80 - 10
            fr.disc(x + 5, 20, 6, (230, 232, 236), ry=2)
            c = ((250, 120, 90), (250, 250, 240), (90, 200, 120), (250, 200, 80))[k]
            fr.rect(x + 2, 15, x + 9, 19, (250, 250, 240))
            fr.rect(x + 2, 14, x + 9, 16, c)
        fr.text(2, 27, "ALL YOU CAN EAT", (250, 250, 240), 1)
        fr.glow(0.25)
        frames.append(fr)
    return 64, 32, 110, frames


def nosignal():
    frames = []
    bars = [(200, 200, 200), (200, 200, 40), (40, 200, 200), (40, 200, 40), (200, 40, 200), (200, 40, 40), (40, 40, 200)]
    w = text_width("NO SIGNAL") + 6
    x, y, dx, dy = 5.0, 4.0, 1.5, 1.0
    for f in range(48):
        fr = Frame(64, 32, (4, 4, 6))
        for k, c in enumerate(bars):  # a test card's bars, dim
            fr.rect(k * 64 // 7, 0, (k + 1) * 64 // 7, 32, c, 0.22)
        fr.rect(x, y, x + w, y + 11, (10, 10, 14))  # the box that wanders and bounces
        fr.rect(x, y, x + w, y + 1, WHITE)
        fr.rect(x, y + 10, x + w, y + 11, WHITE)
        fr.text(x + 3, y + 3, "NO SIGNAL", WHITE, 1)
        x, y = x + dx, y + dy
        if x <= 0 or x + w >= 64:
            dx = -dx
        if y <= 0 or y + 11 >= 32:
            dy = -dy
        fr.scanlines(0.86)
        frames.append(fr)
    return 64, 32, 100, frames


ADS = {"weather": weather, "orbital": orbital, "sushi": sushi, "nosignal": nosignal, "noodles": noodles, "ticker": ticker, "glitch": glitch, "wire": wire, "sale": sale, "eye": eye,
       "equaliser": equaliser, "rain": rain, "soda": soda, "transit": transit}


def billboards(lang, write, assets, data):
    tex = os.path.join(assets, "textures/billboard")
    os.makedirs(tex, exist_ok=True)
    for name, make in ADS.items():
        w, h, ms, frames = make()
        columns = min(len(frames), 512 // w)
        rows = (len(frames) + columns - 1) // columns
        img = Image.new("RGBA", (columns * w, rows * h), (0, 0, 0, 255))
        for i, fr in enumerate(frames):
            for y in range(h):
                for x in range(w):
                    img.putpixel(((i % columns) * w + x, (i // columns) * h + y), tuple(fr.px[y][x]) + (255,))
        img.save(os.path.join(tex, name + ".png"))
        write(os.path.join(assets, "billboards", name + ".json"), {
            "texture": f"{MODID}:textures/billboard/{name}.png", "frame_width": w, "frame_height": h,
            "columns": columns, "frames": len(frames), "frame_ms": ms})
    # ...and the adverts someone drew (art/billboards/*.png, each at its own size: 128 x 64, 96 x 96 or 64 x 96).
    # One whose name ends _2 is the second frame of the one without: the screen flips between them.
    import glob
    drawn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "billboards")
    for path in sorted(glob.glob(os.path.join(drawn, "*.png"))):
        name = os.path.basename(path)[:-4]
        if name.endswith("_2"):
            continue
        frames = [Image.open(path).convert("RGBA")]
        if os.path.exists(path[:-4] + "_2.png"):
            frames.append(Image.open(path[:-4] + "_2.png").convert("RGBA"))
        w, h = frames[0].size
        img = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 255))
        for i, fr in enumerate(frames):
            img.paste(fr, (i * w, 0))
        img.save(os.path.join(tex, name + ".png"))
        write(os.path.join(assets, "billboards", name + ".json"), {
            "texture": f"{MODID}:textures/billboard/{name}.png", "frame_width": w, "frame_height": h,
            "columns": len(frames), "frames": len(frames), "frame_ms": 1400})
    # the panel: a thin dark screen against the back of its cell (drawn facing north: its back at z 13..16)
    rnd = random.Random("screen")
    for kind, base in (("billboard_back", (40, 42, 48)), ("billboard_screen", (10, 12, 18))):
        img = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                c = tuple(max(0, v + rnd.randint(-3, 3)) for v in base)
                if kind == "billboard_screen" and y % 2 == 0:
                    c = tuple(int(v * 1.25) for v in c)
                if kind == "billboard_back" and (x in (0, 15) or y in (0, 15)):
                    c = (26, 28, 32)
                img.putpixel((x, y), c + (255,))
        img.save(os.path.join(assets, "textures/block/clutter", kind + ".png"))
    c = lambda k: f"{MODID}:block/clutter/{k}"
    write(os.path.join(assets, "models/block", "billboard.json"), {
        "parent": "minecraft:block/block",
        "textures": {"back": c("billboard_back"), "screen": c("billboard_screen"), "particle": c("billboard_back")},
        "elements": [{"from": [0, 0, 13], "to": [16, 16, 16], "faces": {
            "north": {"texture": "#screen"}, "south": {"texture": "#back"}, "west": {"texture": "#back"},
            "east": {"texture": "#back"}, "up": {"texture": "#back"}, "down": {"texture": "#back"}}},
            # its fixing: a stub out of the back, reaching the frame's member (or lost in the wall) behind it
            {"from": [6.5, 6.5, 16], "to": [9.5, 9.5, 20.5], "faces": {
                f: {"texture": "#back", "uv": [0, 0, 3, 3]} for f in ("west", "east", "up", "down", "south")}}]})
    variants = {}
    for facing, rot in FACINGS:
        v = {"model": f"{MODID}:block/billboard"}
        if rot:
            v["y"] = rot
        variants[f"facing={facing}"] = v
    write(os.path.join(assets, "blockstates", "billboard.json"), {"variants": variants})
    write(os.path.join(assets, "items", "billboard.json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:block/billboard"}})
    write(os.path.join(data, MODID, "loot_table/blocks", "billboard.json"), {
        "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:billboard"}],
                                              "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    # a billboard on legs, for a roof (CityWorld 7.4 stands a template at a roof spot): panels over two trusses
    import gzip
    out = os.path.join(data, MODID, "structure/billboard")
    os.makedirs(out, exist_ok=True)
    panel = f"{MODID}:billboard[facing=north]"
    post, rail = f"{MODID}:light_truss[axis=y]", f"{MODID}:light_truss[axis=x]"
    # The board hangs on a light frame that stands behind it (owner, 2026-11-26: "attached to it, not stood on
    # it"): uprights from the roof to the board's top at each end (and the middle of a wide one), a rail behind
    # every row of panels between them. The template's front row is the panels', its back row the frame's.
    for name, wide, high, legs in (("roof_4x2", 4, 2, 2), ("roof_6x3", 6, 3, 2), ("roof_3x3", 3, 3, 1)):
        cells = {}
        ups = {0, wide - 1} | ({2, 3} if wide >= 6 else set())
        for x in range(wide):
            for y in range(legs + high):
                if x in ups:
                    cells[(x, y, 1)] = post
                elif y >= legs:
                    cells[(x, y, 1)] = rail
            for y in range(high):
                cells[(x, legs + y, 0)] = panel
        with gzip.GzipFile(os.path.join(out, name + ".nbt"), "wb", mtime=0) as f:
            f.write(fire_escape.template(cells, (wide, legs + high, 2)))
    # the lattice itself: half a block square, its bracing cut out of the texture
    rnd = random.Random("lattice")
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(4, 12):
            edge = x in (4, 11)
            brace = (x - 4) == (y % 8) or (11 - x) == (y % 8)
            if edge or brace or y in (0, 15):
                c = 150 + rnd.randint(-8, 8) if edge else 118 + rnd.randint(-8, 8)
                img.putpixel((x, y), (c - 6, c, c + 8, 255))
    img.save(os.path.join(assets, "textures/block", "light_truss.png"))
    end = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(4, 12):
        for x in range(4, 12):
            if x in (4, 11) or y in (4, 11) or x - 4 == y - 4 or 11 - x == y - 4:
                end.putpixel((x, y), (140, 146, 154, 255))
    end.save(os.path.join(assets, "textures/block", "light_truss_end.png"))
    t = f"{MODID}:block/light_truss"
    write(os.path.join(assets, "models/block", "light_truss.json"), {
        "parent": "minecraft:block/block", "render_type": "minecraft:cutout",
        "textures": {"side": t, "end": t + "_end", "particle": t},
        "elements": [{"from": [4, 0, 4], "to": [12, 16, 12], "faces": {
            "north": {"texture": "#side", "uv": [4, 0, 12, 16]}, "south": {"texture": "#side", "uv": [4, 0, 12, 16]},
            "west": {"texture": "#side", "uv": [4, 0, 12, 16]}, "east": {"texture": "#side", "uv": [4, 0, 12, 16]},
            "up": {"texture": "#end", "uv": [4, 4, 12, 12]}, "down": {"texture": "#end", "uv": [4, 4, 12, 12]}}}]})
    # a stub to each side a member runs into (block/LatticeBlock): from the member's face to the cell's
    stubs = {"north": (4, 4, 0, 12, 12, 4), "south": (4, 4, 12, 12, 12, 16), "west": (0, 4, 4, 4, 12, 12),
             "east": (12, 4, 4, 16, 12, 12), "down": (4, 0, 4, 12, 4, 12), "up": (4, 12, 4, 12, 16, 12)}
    multipart = [{"when": {"axis": "y"}, "apply": {"model": t}}, {"when": {"axis": "z"}, "apply": {"model": t, "x": 90}},
                 {"when": {"axis": "x"}, "apply": {"model": t, "x": 90, "y": 90}}]
    # Each stub wears the next four rows of the member's own bracing, turned to run the way the stub does (the
    # texture's eight across the stub, its rows along it): a face whose own "u" runs along the stub is turned a
    # quarter. (Owner, 2026-11-26: "connects, but looks a bit weird/squished": every stub face wore the same
    # eight-by-four patch unturned, so the ones four wide and eight tall showed it squashed and on its side.)
    turned = {"north": ("west", "east"), "south": ("west", "east"), "west": ("north", "south", "up", "down"),
              "east": ("north", "south", "up", "down"), "up": (), "down": ()}
    opposite = {"north": "south", "south": "north", "west": "east", "east": "west", "up": "down", "down": "up"}
    for way, (x0, y0, z0, x1, y1, z1) in stubs.items():
        faces = {}
        for f in ("north", "south", "west", "east", "up", "down"):
            if f in (way, opposite[way]):
                continue
            faces[f] = {"texture": "#side", "uv": [4, 1, 12, 5]}
            if f in turned[way]:
                faces[f]["rotation"] = 90
        write(os.path.join(assets, "models/block", f"light_truss_stub_{way}.json"), {
            "parent": "minecraft:block/block", "render_type": "minecraft:cutout",
            "textures": {"side": t, "particle": t},
            "elements": [{"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": faces}]})
        own = {"north": "z", "south": "z", "west": "x", "east": "x", "up": "y", "down": "y"}[way]
        # (never along the member itself: LatticeBlock.meets)
        multipart.append({"when": {way: "true", "axis": "|".join(a for a in "xyz" if a != own)},
                          "apply": {"model": f"{t}_stub_{way}"}})
    write(os.path.join(assets, "blockstates", "light_truss.json"), {"multipart": multipart})
    write(os.path.join(assets, "items", "light_truss.json"), {"model": {"type": "minecraft:model", "model": t}})
    write(os.path.join(data, MODID, "loot_table/blocks", "light_truss.json"), {
        "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:light_truss"}],
                                              "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    lang[f"block.{MODID}.light_truss"] = "Light Truss"
    lang[f"block.{MODID}.billboard"] = "Billboard Panel"
    lang[f"{MODID}.configuration.steadyLights"] = "Steady lights"
    lang[f"{MODID}.configuration.steadyLights.tooltip"] = ("No flickering tubes, blinking lamps or faulty screens, and "
                                                           "billboards hold one frame. For anyone a flashing light troubles.")
    lang[f"{MODID}.configuration.title"] = "CityWorld: Cyberpunk"
    return ["billboard", "light_truss"]


def sheet(path, scale=3):
    """Every animation's first, middle and three-quarter frames on one sheet, for looking at without the game."""
    shots = []
    for name, make in ADS.items():
        w, h, ms, frames = make()
        for i in (0, len(frames) // 2, len(frames) * 3 // 4):
            img = Image.new("RGB", (w, h))
            for y in range(h):
                for x in range(w):
                    img.putpixel((x, y), tuple(frames[i].px[y][x]))
            shots.append(img.resize((w * scale, h * scale), Image.NEAREST))
    width = sum(s.width + 4 for s in shots[:6])
    rows, x, y, rowh = [], 0, 0, 0
    out = Image.new("RGB", (1200, 900), (30, 30, 34))
    for s in shots:
        if x + s.width > out.width:
            x, y, rowh = 0, y + rowh + 4, 0
        out.paste(s, (x, y))
        x += s.width + 4
        rowh = max(rowh, s.height)
    out.crop((0, 0, out.width, y + rowh)).save(path)


if __name__ == "__main__":
    import sys
    sheet(sys.argv[1] if len(sys.argv) > 1 else "billboards.png")
