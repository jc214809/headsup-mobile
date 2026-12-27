"""
Original pictures drawn in code for the Animals and Act It Out packs. Shapes are placed on a grid of about
56 x 56 cells and read off one cell at a time, so they come out as pixel art like the rest of the deck.

DRAWN is {pack: {name: function}}; cells(pack, name) is {(x, y): rgb}, what tools/build_deck.py wants.
"""
import math

from PIL import Image, ImageDraw

SIZE, K = 72, 8  # cells each way (with 8 spare round the edge), and the pixels each is drawn at
INK, WHITE = (44, 34, 52), (255, 255, 255)
RED, ORANGE, YELLOW, GREEN = (226, 62, 62), (244, 142, 48), (250, 206, 66), (92, 184, 92)
BLUE, SKY, PURPLE, PINK = (62, 118, 214), (134, 204, 244), (150, 104, 206), (246, 156, 184)
BROWN, TAN, GREY, CREAM = (146, 94, 58), (222, 178, 124), (152, 160, 176), (255, 238, 208)


class Pen:
    def __init__(self):
        self.im = Image.new("RGBA", (SIZE * K, SIZE * K))
        self.d = ImageDraw.Draw(self.im)

    def _stroke(self, pts, width, rgb, closed=False):
        pts = [((x + 8) * K, (y + 8) * K) for x, y in pts]
        r = width * K / 2
        for a, b in zip(pts, pts[1:] + (pts[:1] if closed else [])):
            self.d.line([a, b], fill=rgb, width=round(width * K))
        for x, y in pts:
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=rgb)

    def shape(self, pts, rgb, edge=1):
        """A filled polygon with an ink edge that many cells thick."""
        if edge:
            self._stroke(pts, edge * 2, INK, closed=True)
        self.d.polygon([((x + 8) * K, (y + 8) * K) for x, y in pts], fill=rgb)

    def oval(self, x, y, rx, ry, rgb, edge=1, turn=0):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        ring = [(rx * math.cos(a / 24 * math.pi), ry * math.sin(a / 24 * math.pi)) for a in range(48)]
        self.shape([(x + u * c - v * s, y + u * s + v * c) for u, v in ring], rgb, edge)

    def line(self, pts, width, rgb, edge=1):
        if edge:
            self._stroke(pts, width + edge * 2, INK)
        self._stroke(pts, width, rgb)

    def box(self, x, y, w, h, rgb, edge=1):
        self.shape([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, edge)

    def curve(self, x, y, w, h, rgb=INK, width=1.2):
        """A smile w wide and h deep; h below 0 is a frown."""
        self.line([(x - w / 2 + w * i / 10, y + h * math.sin(math.pi * i / 10)) for i in range(11)], width, rgb, 0)

    def eyes(self, x, y, gap, r=1.8):
        for side in (-1, 1):
            self.oval(x + side * gap, y, r, r * 1.2, INK, 0)
            self.box(x + side * gap - .9, y - 1.4, 1, 1, WHITE, 0)

    def cells(self):
        out = {}
        for y in range(SIZE):
            for x in range(SIZE):
                r, g, b, a = self.im.getpixel((x * K + K // 2, y * K + K // 2))
                if a:
                    out[(x, y)] = (r, g, b)
        return out


# ---- Animals ----

def feet(p, rgb, y=50, gap=8):
    for side in (-1, 1):
        p.oval(28 + side * gap, y, 5, 3, rgb)


def lion(p):
    p.line([(40, 44), (49, 42), (50, 34)], 2, YELLOW)
    p.oval(50, 32, 3, 3, BROWN)
    p.oval(28, 42, 11, 9, YELLOW)
    feet(p, YELLOW)
    for a in range(12):
        p.oval(28 + 14 * math.cos(a * math.pi / 6), 20 + 14 * math.sin(a * math.pi / 6), 5, 5, ORANGE)
    p.oval(28, 20, 15, 15, ORANGE, 0)
    p.oval(18, 10, 3, 3, YELLOW)
    p.oval(38, 10, 3, 3, YELLOW)
    p.oval(28, 21, 11, 11, YELLOW)
    p.oval(28, 26, 6, 4, CREAM, 0)
    p.eyes(28, 19, 5)
    p.oval(28, 23.5, 2, 1.4, BROWN, 0)
    p.curve(28, 26.5, 7, 2)


def elephant(p):
    p.oval(28, 40, 13, 10, GREY)
    for x in (19, 37):
        p.box(x - 4, 42, 8, 9, GREY)
        p.line([(x - 2, 50), (x + 2, 50)], 1, WHITE, 0)
    p.oval(11, 20, 10, 12, GREY)
    p.oval(45, 20, 10, 12, GREY)
    p.oval(11, 21, 6, 8, PINK, 0)
    p.oval(45, 21, 6, 8, PINK, 0)
    p.oval(28, 19, 12, 13, GREY)
    p.eyes(28, 17, 6)
    p.line([(28, 24), (28, 33), (30, 38), (35, 39)], 5, GREY)
    for y in (27, 31, 35):
        p.line([(27, y), (30, y)], .8, (112, 120, 138), 0)


def frog(p):
    for side in (-1, 1):
        p.oval(28 + side * 15, 40, 7, 9, GREEN, turn=side * -20)
        p.oval(28 + side * 17, 49, 7, 2.5, GREEN)
    p.oval(28, 36, 14, 13, GREEN)
    p.oval(28, 40, 9, 8, (206, 236, 158), 0)
    for side in (-1, 1):
        p.oval(28 + side * 9, 13, 6, 6, GREEN)
    p.oval(28, 22, 16, 10, GREEN)
    for side in (-1, 1):
        p.oval(28 + side * 9, 13, 4, 4, WHITE, 0)
        p.oval(28 + side * 9, 13, 2, 2.4, INK, 0)
        p.oval(28 + side * 12, 24, 2, 1.4, PINK, 0)
        p.oval(28 + side * 8, 50, 5, 2, GREEN)
    p.curve(28, 23, 17, 5)


def penguin(p):
    navy = (52, 62, 98)
    p.oval(12, 34, 4, 11, navy, turn=20)
    p.oval(44, 34, 4, 11, navy, turn=-20)
    feet(p, ORANGE, 51, 6)
    p.oval(28, 30, 15, 20, navy)
    p.oval(28, 36, 10, 13, WHITE, 0)
    p.oval(23, 20, 6, 6, WHITE, 0)
    p.oval(33, 20, 6, 6, WHITE, 0)
    p.eyes(28, 20, 5)
    p.shape([(25, 24), (31, 24), (28, 28)], ORANGE)


def dog(p):
    p.line([(39, 44), (47, 38), (48, 33)], 3, TAN)
    p.oval(28, 42, 12, 10, TAN)
    p.oval(28, 44, 7, 7, CREAM, 0)
    feet(p, TAN)
    p.oval(28, 20, 14, 13, TAN)
    p.oval(35, 18, 5, 6, BROWN, 0)
    p.oval(13, 21, 5, 10, BROWN, turn=12)
    p.oval(43, 21, 5, 10, BROWN, turn=-12)
    p.oval(28, 26, 8, 6, CREAM, 0)
    p.eyes(28, 18, 6)
    p.oval(28, 23, 3, 2, INK, 0)
    p.oval(28, 30, 2.4, 3, PINK)
    p.curve(28, 26, 9, 2)
    p.line([(20, 34), (36, 34)], 2, RED)
    p.oval(28, 36, 2, 2, YELLOW)


def cat(p):
    p.line([(39, 46), (49, 44), (50, 34), (47, 29)], 3, ORANGE)
    p.oval(28, 42, 11, 10, ORANGE)
    feet(p, WHITE)
    for side in (-1, 1):
        p.shape([(28 + side * 14, 4), (28 + side * 3, 10), (28 + side * 14, 19)], ORANGE)
        p.shape([(28 + side * 12, 8), (28 + side * 7, 11), (28 + side * 12, 15)], PINK, 0)
    p.oval(28, 21, 14, 12, ORANGE)
    for x in (24, 28, 32):
        p.line([(x, 10), (x, 13)], 1.4, (196, 96, 28), 0)
    for side in (-1, 1):
        p.oval(28 + side * 3, 26, 4, 3, WHITE, 0)
        p.line([(28 + side * 9, 25), (28 + side * 19, 23)], .9, INK, 0)
        p.line([(28 + side * 9, 27.5), (28 + side * 19, 29)], .9, INK, 0)
        p.curve(28 + side * 2.3, 26, 5, 2)
    p.eyes(28, 20, 6)
    p.shape([(26, 23.5), (30, 23.5), (28, 25.5)], PINK, 0)


def bunny(p):
    for side in (-1, 1):
        p.oval(28 + side * 7, 9, 4, 12, WHITE, turn=side * 10)
        p.oval(28 + side * 7, 9, 2, 8, PINK, 0, turn=side * 10)
    p.oval(28, 43, 11, 9, WHITE)
    feet(p, WHITE, 51, 7)
    p.oval(28, 27, 12, 11, WHITE)
    p.eyes(28, 25, 5)
    for side in (-1, 1):
        p.oval(28 + side * 8, 30, 2, 1.4, PINK, 0)
        p.curve(28 + side * 2, 31, 4, 1.6)
    p.oval(28, 29.5, 1.8, 1.3, PINK, 0)
    p.box(26.5, 32.5, 3, 3, WHITE, .7)
    p.line([(28, 45), (28, 40)], 3, ORANGE)
    p.line([(26, 37), (28, 39), (30, 37)], 1.5, GREEN, .5)


def bear(p):
    for side in (-1, 1):
        p.oval(28 + side * 11, 9, 5, 5, BROWN)
        p.oval(28 + side * 11, 9, 2.6, 2.6, TAN, 0)
        p.oval(28 + side * 13, 39, 4, 7, BROWN, turn=side * -25)
    p.oval(28, 41, 13, 11, BROWN)
    p.oval(28, 42, 8, 8, TAN, 0)
    feet(p, BROWN)
    p.oval(28, 19, 14, 13, BROWN)
    p.oval(28, 24, 7, 5.5, TAN, 0)
    p.eyes(28, 17, 6)
    p.oval(28, 21.5, 2.6, 1.8, INK, 0)
    p.curve(28, 25, 7, 2)


def pig(p):
    dark = (226, 116, 152)
    p.line([(40, 40), (46, 38), (44, 34), (48, 33)], 1.6, PINK)
    p.oval(28, 41, 14, 11, PINK)
    feet(p, dark, 51)
    for side in (-1, 1):
        p.shape([(28 + side * 14, 5), (28 + side * 4, 9), (28 + side * 13, 17)], dark)
    p.oval(28, 21, 14, 13, PINK)
    p.eyes(28, 17, 7)
    p.oval(28, 24, 6, 4.5, dark)
    p.oval(26, 24, 1, 1.8, INK, 0)
    p.oval(30, 24, 1, 1.8, INK, 0)
    p.curve(28, 30, 7, 1.6)


def cow(p):
    p.oval(28, 41, 14, 11, WHITE)
    p.oval(20, 38, 5, 5, INK, 0)
    p.oval(36, 45, 4, 4, INK, 0)
    feet(p, BROWN, 51)
    for side in (-1, 1):
        p.line([(28 + side * 8, 10), (28 + side * 12, 5)], 3, CREAM)
        p.oval(28 + side * 17, 16, 6, 3.5, WHITE, turn=side * 15)
    p.oval(28, 19, 13, 13, WHITE)
    p.oval(35, 14, 5, 6, INK, 0)
    p.oval(28, 27, 10, 6, PINK)
    p.eyes(28, 16, 6)
    p.box(33.5, 14, 1.6, 1.6, WHITE, 0)
    p.oval(24, 25.5, 1.3, 1.7, INK, 0)
    p.oval(32, 25.5, 1.3, 1.7, INK, 0)
    p.curve(28, 28.5, 7, 1.8)


def duck(p):
    p.line([(24, 46), (24, 51), (28, 51)], 2, ORANGE)
    p.line([(33, 46), (33, 51), (37, 51)], 2, ORANGE)
    p.shape([(6, 26), (18, 32), (12, 40)], YELLOW)
    p.oval(27, 37, 17, 11, YELLOW)
    p.oval(37, 17, 11, 11, YELLOW)
    p.line([(35, 25), (33, 31)], 9, YELLOW, 0)
    p.oval(23, 37, 9, 6, (232, 170, 40))
    p.shape([(46, 15), (56, 18), (46, 22)], ORANGE)
    p.oval(40, 15, 1.8, 2.2, INK, 0)
    p.box(39.5, 13.4, 1, 1, WHITE, 0)
    p.line([(35, 6), (37, 2)], 1.6, YELLOW)


def monkey(p):
    p.line([(38, 44), (50, 46), (52, 36), (46, 33)], 2.4, BROWN)
    p.line([(18, 38), (8, 34), (7, 25)], 4, BROWN)
    p.line([(38, 38), (43, 44)], 4, BROWN)
    p.oval(28, 41, 11, 10, BROWN)
    p.oval(28, 42, 7, 7, TAN, 0)
    feet(p, TAN, 51)
    for side in (-1, 1):
        p.oval(28 + side * 14, 19, 5, 5, BROWN)
        p.oval(28 + side * 14, 19, 2.6, 2.6, TAN, 0)
    p.oval(28, 18, 13, 13, BROWN)
    p.oval(23.5, 17, 5.5, 6, TAN, 0)
    p.oval(32.5, 17, 5.5, 6, TAN, 0)
    p.oval(28, 24, 9, 6, TAN, 0)
    p.eyes(28, 17, 4.5)
    p.oval(28, 21.5, 1.6, 1, BROWN, 0)
    p.curve(28, 24, 10, 3)


def giraffe(p):
    for x in (15, 22, 32, 38):
        p.line([(x, 38), (x, 51)], 3, YELLOW)
        p.line([(x, 51), (x, 52)], 3, BROWN, 0)
    p.line([(11, 34), (6, 40)], 1.5, BROWN)
    p.oval(26, 35, 16, 7, YELLOW)
    p.shape([(32, 36), (35, 12), (42, 12), (41, 36)], YELLOW)
    p.oval(30, 35, 11, 6, YELLOW, 0)
    for x, y in ((16, 33), (23, 37), (28, 32), (38, 29), (37, 21), (34, 37), (39, 15)):
        p.oval(x, y, 2.4, 2.2, (206, 130, 50), 0)
    for x in (37, 42):
        p.line([(x, 6), (x, 1)], 1.4, BROWN)
    p.oval(33, 7, 4, 2, YELLOW, turn=-20)
    p.oval(42, 10, 8, 5.5, YELLOW, turn=12)
    p.oval(47, 12, 3.5, 3.2, CREAM, 0)
    p.oval(41, 8, 1.6, 2, INK, 0)
    p.curve(47, 13, 5, 1.2, width=1)


def snake(p):
    p.line([(4, 46), (12, 50), (24, 50), (40, 49), (45, 43), (39, 37), (22, 37), (15, 31), (20, 24), (32, 22), (36, 15)],
           7, GREEN)
    for x, y in ((12, 50), (22, 50), (32, 50), (42, 47), (42, 40), (32, 37), (22, 37), (17, 30), (24, 23)):
        p.oval(x, y, 1.8, 1.8, YELLOW, 0)
    p.line([(43, 14), (50, 16), (53, 13)], 1, RED, .5)
    p.line([(50, 16), (53, 18)], 1, RED, .5)
    p.oval(36, 11, 9, 7, GREEN)
    p.eyes(37, 9, 4)
    p.curve(38, 13, 8, 1.6)


def turtle(p):
    p.shape([(4, 42), (12, 38), (12, 44)], GREEN)
    for x in (16, 34):
        p.oval(x, 46, 5, 5, GREEN)
    p.line([(38, 38), (45, 30)], 6, GREEN)
    p.oval(46, 25, 8, 8, GREEN)
    p.shape([(8, 42), (9, 32), (15, 22), (25, 18), (35, 22), (41, 32), (42, 42)], (176, 118, 62))
    for x, y in ((18, 34), (25, 26), (32, 34)):
        p.oval(x, y, 4.4, 4.2, (226, 174, 96), .7)
    p.line([(8, 42), (42, 42)], 2, (226, 174, 96))
    p.oval(48, 23, 1.7, 2.1, INK, 0)
    p.curve(49, 27, 6, 1.6)


def fish(p):
    p.shape([(14, 28), (2, 16), (5, 28), (2, 40)], PURPLE)
    p.shape([(22, 18), (30, 7), (38, 18)], PURPLE)
    p.shape([(26, 38), (32, 47), (36, 37)], PURPLE)
    p.oval(31, 28, 20, 13, SKY)
    for x in (18, 25):
        p.line([(x, 20), (x + 3, 28), (x, 36)], 2, BLUE, 0)
    p.oval(42, 24, 4, 4, WHITE, .7)
    p.oval(43, 24, 2, 2.2, INK, 0)
    p.curve(46, 31, 6, 2)
    p.shape([(30, 28), (24, 24), (24, 33)], PURPLE)


def octopus(p):
    coral = (240, 118, 104)
    for x0, x1, x2 in ((18, 8, 4), (22, 16, 12), (34, 40, 44), (38, 48, 52)):
        p.line([(x0, 32), (x1, 42), (x2, 48 - abs(x0 - 28) * .6)], 4, coral)
    p.line([(26, 34), (24, 50)], 4, coral)
    p.line([(31, 34), (33, 50)], 4, coral)
    p.oval(28, 21, 16, 17, coral)
    for x, y in ((20, 10), (25, 7), (17, 15)):
        p.oval(x, y, 1.6, 1.6, (255, 176, 156), 0)
    p.eyes(28, 22, 6, 2.2)
    for side in (-1, 1):
        p.oval(28 + side * 10, 27, 2, 1.4, (255, 176, 156), 0)
    p.curve(28, 27, 8, 3)


def butterfly(p):
    for side in (-1, 1):
        p.oval(28 + side * 13, 18, 12, 11, PURPLE, turn=side * -25)
        p.oval(28 + side * 11, 38, 9, 9, PINK)
        p.oval(28 + side * 15, 16, 5, 5, YELLOW, 0)
        p.oval(28 + side * 12, 39, 4, 4, WHITE, 0)
        p.line([(28 + side * 2, 9), (28 + side * 7, 2)], 1, INK, 0)
        p.oval(28 + side * 7, 2, 1.4, 1.4, INK, 0)
    p.oval(28, 30, 3.4, 16, BROWN)
    p.oval(28, 13, 5, 5, BROWN)
    p.eyes(28, 12, 2.2, 1.2)
    p.curve(28, 15, 4, 1.2, WHITE, 1)


def bee(p):
    p.oval(20, 13, 7, 11, (214, 238, 255), turn=-20)
    p.oval(32, 13, 7, 11, (214, 238, 255), turn=20)
    p.shape([(4, 32), (12, 28), (12, 36)], INK, 0)
    p.oval(26, 32, 17, 13, YELLOW)
    for x, h in ((16, 9), (24, 12)):
        p.line([(x, 32 - h), (x, 32 + h)], 3.6, INK, 0)
    p.oval(41, 28, 10, 10, YELLOW)
    for x in (38, 44):
        p.line([(x, 19), (x + 2, 12)], 1, INK, 0)
        p.oval(x + 2, 11, 1.5, 1.5, INK, 0)
    p.eyes(43, 27, 3.6, 1.6)
    p.curve(43, 31, 6, 2)


def owl(p):
    for side in (-1, 1):
        p.shape([(28 + side * 14, 4), (28 + side * 3, 9), (28 + side * 13, 18)], BROWN)
    p.oval(28, 31, 16, 19, BROWN)
    p.oval(28, 38, 10, 11, TAN, 0)
    for y in (35, 40, 45):
        for x in (23, 28, 33):
            p.curve(x, y, 4, 1.4, BROWN, 1)
    for side in (-1, 1):
        p.oval(28 + side * 15, 34, 4, 10, (112, 70, 42), turn=side * -8)
        p.oval(28 + side * 7, 19, 7, 7, WHITE)
        p.oval(28 + side * 6, 19, 3, 3.4, INK, 0)
        p.box(28 + side * 6 - 1.4, 17, 1.4, 1.4, WHITE, 0)
        p.line([(28 + side * 5, 50), (28 + side * 5, 52)], 4, ORANGE)
    p.shape([(25.5, 23), (30.5, 23), (28, 28)], ORANGE)


def crab(p):
    for side in (-1, 1):
        for y, out in ((36, 20), (40, 19), (44, 16)):
            p.line([(28 + side * 10, y - 3), (28 + side * out, y), (28 + side * (out + 2), y + 6)], 2, RED)
        p.line([(28 + side * 13, 30), (28 + side * 20, 24)], 3, RED)
        p.oval(28 + side * 21, 17, 6.5, 7, RED)
        p.shape([(28 + side * 20, 17), (28 + side * 17, 8), (28 + side * 22, 8)], INK, 0)
        p.line([(28 + side * 6, 26), (28 + side * 6, 17)], 1.6, RED)
        p.oval(28 + side * 6, 15, 3.4, 3.4, WHITE)
        p.oval(28 + side * 6, 15, 1.6, 1.8, INK, 0)
    p.oval(28, 34, 16, 11, RED)
    p.curve(28, 34, 11, 4)


def snail(p):
    p.line([(6, 46), (44, 46)], 7, TAN)
    p.line([(42, 44), (45, 30)], 7, TAN)
    for x in (42, 49):
        p.line([(x, 26), (x + 1, 16)], 1.4, TAN)
        p.oval(x + 1, 15, 2.2, 2.2, INK, 0)
    p.oval(46, 29, 6, 5.5, TAN)
    p.curve(47, 30, 6, 2)
    p.oval(22, 28, 16, 16, PURPLE)
    swirl = [(22 + a / 40 * 11 * math.cos(a / 5), 28 + a / 40 * 11 * math.sin(a / 5)) for a in range(8, 44)]
    p.line(swirl, 2, YELLOW, 0)


def whale(p):
    p.line([(26, 14), (26, 7), (20, 4)], 2.4, SKY)
    p.line([(26, 7), (32, 4)], 2.4, SKY)
    p.shape([(44, 32), (46, 20), (39, 14), (48, 15), (56, 10), (55, 20), (52, 36)], BLUE)
    p.oval(26, 32, 23, 16, BLUE)
    p.oval(24, 40, 17, 7.5, (206, 230, 250), 0)
    for x in (18, 24, 30):
        p.line([(x, 41), (x, 45)], 1, BLUE, 0)
    p.oval(12, 29, 2, 2.4, INK, 0)
    p.box(11, 27.4, 1.2, 1.2, WHITE, 0)
    p.curve(12, 34, 10, 2.4)
    p.oval(33, 40, 7, 3.4, BLUE, turn=35)


def sheep(p):
    for x in (18, 25, 33, 40):
        p.line([(x, 40), (x, 51)], 3, INK, 0)
    wool = [(14, 32), (17, 24), (25, 20), (34, 20), (42, 24), (45, 32), (41, 39), (32, 42), (23, 42), (16, 39)]
    for x, y in wool:
        p.oval(x, y, 6, 6, WHITE)
    p.oval(29, 31, 15, 11, WHITE, 0)
    face = (92, 80, 100)
    for side in (-1, 1):
        p.oval(16 + side * 9, 20, 4.5, 2.4, face, turn=side * 20)
    p.oval(16, 24, 7, 9, face)
    for side in (-1, 1):
        p.oval(16 + side * 3, 22, 2, 2.2, WHITE, 0)
        p.oval(16 + side * 3, 22.4, 1, 1.2, INK, 0)
        p.oval(16 + side * 3.4, 14, 3.6, 3.4, WHITE)
    p.oval(16, 14, 4, 3, WHITE, 0)
    p.curve(16, 27, 5, 1.8, PINK)


# ---- Act It Out: the same few children, posed by their joints ----

KIDS = [  # skin, hair, shirt, trousers, hair style
    ((246, 204, 168), (120, 70, 40), RED, BLUE, "short"),
    ((150, 98, 66), (48, 34, 38), YELLOW, PURPLE, "puffs"),
    ((222, 168, 122), (40, 32, 44), GREEN, (92, 98, 128), "long"),
    ((104, 68, 50), (36, 28, 32), ORANGE, (52, 128, 140), "curly"),
    ((255, 218, 190), (238, 172, 70), PURPLE, PINK, "bun"),
]
SHOE = (70, 74, 96)


def head(p, kid, x, y, face="smile", tilt=0):
    skin, hair, _, _, style = KIDS[kid]
    if style == "long":
        p.oval(x, y + 3, 12, 13, hair)
    if style == "puffs":
        for side in (-1, 1):
            p.oval(x + side * 9, y - 8, 5, 5, hair)
    if style == "bun":
        p.oval(x, y - 12, 4.5, 4, hair)
    if style == "curly":
        for a in range(7):
            p.oval(x + 10 * math.cos(math.pi * (1 + a / 6)), y - 2 + 9 * math.sin(math.pi * (1 + a / 6)), 4, 4, hair)
    p.oval(x, y - 1, 10.6, 10.4, hair)
    p.oval(x, y + 1, 9.6, 8.8, skin, 0)
    p.oval(x + 1, y - 7, 8, 3.4, hair, 0, turn=8)
    x += tilt
    if face in ("sleep", "laugh", "sneeze"):
        for side in (-1, 1):
            p.curve(x + side * 4, y + (1 if face == "laugh" else 0), 4.4, -1.6 if face == "laugh" else 1.6)
    else:
        p.eyes(x, y, 4, 1.4)
    for side in (-1, 1):
        p.oval(x + side * 6.6, y + 4, 1.6, 1, (240, 140, 130), 0)
    if face == "smile":
        p.curve(x, y + 4, 6, 2)
    elif face == "laugh":
        p.shape([(x - 4, y + 3.6), (x + 4, y + 3.6), (x + 2, y + 7.4), (x - 2, y + 7.4)], (150, 40, 50), 0)
    elif face == "sad":
        p.curve(x, y + 7, 6, -2)
    elif face == "sleep":
        p.curve(x, y + 5, 4, 1)
    elif face in ("open", "sneeze"):
        p.oval(x, y + 5.4, 2.2, 2.4, (150, 40, 50), 0)


def limb(p, pts, first, second, width=3.4):
    p.line(pts, width, second)
    p.line(pts[:2], width, first, 0)


def child(p, kid, at=(28, 15), arms=(), legs=(), face="smile", tilt=0, behind=()):
    """One child with their head at `at`. Each arm is (elbow, hand) and each leg (knee, foot), as offsets
    from the head; behind lists arms drawn behind the body."""
    skin, _, shirt, trousers, _ = KIDS[kid]
    x, y = at

    def arm(side, joints):
        limb(p, [(x + side * 5, y + 13)] + [(x + a, y + b) for a, b in joints], shirt, skin)
        a, b = joints[-1]
        p.oval(x + a, y + b, 2.2, 2.2, skin)
    for side, joints in behind:
        arm(side, joints)
    for side, joints in zip((-1, 1), legs):
        pts = [(x + side * 3, y + 23)] + [(x + a, y + b) for a, b in joints]
        p.line(pts, 4, trousers)
        p.oval(pts[-1][0] + side * 1.2, pts[-1][1] + 1, 3.4, 2, SHOE)
    p.shape([(x - 5, y + 9), (x + 5, y + 9), (x + 6.4, y + 24), (x - 6.4, y + 24)], shirt)
    head(p, kid, x, y, face, tilt)
    for side, joints in arms:
        arm(side, joints)


STAND = (((-4, 29), (-4, 35)), ((4, 29), (4, 35)))
L_DOWN, R_DOWN = (-1, ((-10, 18), (-10, 23))), (1, ((10, 18), (10, 23)))


def note(p, x, y, rgb):
    p.line([(x, y), (x, y - 8), (x + 4, y - 7)], 1.4, rgb, .7)
    p.oval(x - 1, y, 2, 1.6, rgb, .7)


def drop(p, x, y, r=1.6):
    p.shape([(x, y - r * 2), (x + r, y), (x, y + r), (x - r, y)], SKY, .7)


def sleeping(p):
    p.box(2, 22, 4, 28, BROWN)
    p.box(50, 34, 4, 16, BROWN)
    p.box(5, 38, 46, 7, CREAM)
    p.oval(14, 33, 9, 6, WHITE)
    head(p, 0, 17, 28, "sleep")
    p.shape([(20, 38), (25, 31), (44, 30), (51, 36), (51, 44), (20, 44)], BLUE)
    for x, y in ((29, 36), (37, 40), (44, 35)):
        p.oval(x, y, 1.6, 1.6, YELLOW, 0)
    for x, y, s in ((31, 20, 4), (38, 13, 5), (46, 4, 6)):
        p.line([(x, y), (x + s, y), (x, y + s), (x + s, y + s)], 1.4, PURPLE, .7)


def brushing_teeth(p):
    child(p, 1, arms=[L_DOWN], legs=STAND, face="none")
    p.oval(28, 21, 5, 3, WHITE, .8)
    p.line([(24.5, 21), (31.5, 21)], .8, GREY, 0)
    p.line([(33, 21), (50, 21)], 2, SKY)
    p.box(29, 17.4, 5, 2.4, WHITE, .8)
    limb(p, [(33, 28), (44, 31), (47, 23)], YELLOW, KIDS[1][0])
    p.oval(47, 22, 2.4, 2.4, KIDS[1][0])
    for x, y, r in ((47, 9, 2.6), (52, 14, 2), (42, 5, 1.8)):
        p.oval(x, y, r, r, WHITE, .8)


def jumping(p):
    child(p, 2, at=(28, 14), arms=[(-1, ((-12, 7), (-16, -4))), (1, ((12, 7), (16, -4)))],
          legs=(((-9, 24), (-13, 29)), ((9, 24), (13, 29))), face="laugh")
    for x in (18, 28, 38):
        p.line([(x, 49), (x, 52)], 1.6, SKY, .7)


def swimming(p):
    skin = KIDS[0][0]
    limb(p, [(34, 30), (44, 18), (52, 26)], RED, skin)
    p.oval(52, 26, 2.2, 2.2, skin)
    p.oval(18, 35, 14, 6, RED)
    p.oval(4, 32, 4, 2.4, skin)
    head(p, 0, 34, 24, "open")
    for side in (-1, 1):
        p.oval(34 + side * 4, 24, 3.2, 2.8, SKY, .8)
        p.oval(34 + side * 4, 24, 1, 1.3, INK, 0)
    waves = [(x, 38 + 2 * math.sin(x / 2.6)) for x in range(-3, 60)]
    p.shape(waves + [(59, 50), (-3, 50)], (74, 162, 232))
    p.line([(x, 44 + 1.4 * math.sin(x / 2.6)) for x in range(2, 24)], 1.2, WHITE, 0)
    p.line([(x, 46 + 1.4 * math.sin(x / 2.6)) for x in range(32, 54)], 1.2, WHITE, 0)
    for x, y in ((50, 34), (56, 31), (47, 31)):
        drop(p, x, y)


def eating(p):
    head(p, 3, 28, 16, "open")
    skin = KIDS[3][0]
    p.shape([(20, 27), (36, 27), (38, 42), (18, 42)], ORANGE)
    p.box(4, 42, 48, 5, BROWN)
    p.box(8, 47, 4, 6, BROWN)
    p.box(44, 47, 4, 6, BROWN)
    p.oval(28, 39, 9, 4, WHITE)
    p.oval(28, 36.5, 7, 3, RED)
    for x in (24, 28, 32):
        p.line([(x - 2, 36), (x + 1, 34)], 1.2, YELLOW, 0)
    limb(p, [(36, 30), (45, 34), (42, 24)], ORANGE, skin)
    p.line([(42, 24), (34, 22)], 1.4, GREY)
    p.oval(32, 21.5, 2.6, 2, RED)
    limb(p, [(20, 30), (11, 35), (15, 40)], ORANGE, skin)


def drinking(p):
    child(p, 4, arms=[L_DOWN], legs=STAND)
    p.shape([(23, 21), (33, 21), (32, 34), (24, 34)], (214, 238, 255))
    p.shape([(23.6, 26), (32.4, 26), (32, 33.4), (24, 33.4)], ORANGE, 0)
    p.line([(28, 27), (28, 19)], 1.2, RED, .6)
    limb(p, [(33, 28), (42, 34), (34, 30)], PURPLE, KIDS[4][0])
    p.oval(33, 30, 2.4, 2.2, KIDS[4][0])


def dancing(p):
    child(p, 1, arms=[(1, ((12, 9), (15, -3)))], behind=[(-1, ((-13, 14), (-8, 22)))],
          legs=(((-5, 29), (-6, 35)), ((11, 26), (9, 34))), face="laugh")
    note(p, 5, 18, PURPLE)
    note(p, 50, 34, RED)
    note(p, 10, 6, BLUE)


def running(p):
    child(p, 0, at=(32, 14), arms=[(1, ((10, 20), (16, 13)))], behind=[(-1, ((-13, 14), (-13, 22)))],
          legs=(((-9, 28), (-18, 27)), ((11, 25), (11, 34))))
    for y, w in ((14, 9), (22, 7), (30, 9)):
        p.line([(4, y), (4 + w, y)], 1.6, SKY, .7)


def crying(p):
    child(p, 2, arms=[L_DOWN, R_DOWN], legs=STAND, face="sad")
    for side in (-1, 1):
        p.line([(28 + side * 5, 18), (28 + side * 8, 23), (28 + side * 13, 25)], 1.8, SKY, .7)
        drop(p, 28 + side * 15, 30)
        drop(p, 28 + side * 18, 36)
    p.oval(28, 53, 20, 2.4, SKY)


def laughing(p):
    child(p, 3, arms=[(-1, ((-12, 19), (-3, 20))), (1, ((12, 19), (3, 20)))], legs=STAND, face="laugh")
    for side in (-1, 1):
        for y, w in ((3, 5), (11, 6), (19, 5)):
            p.line([(28 + side * 18, y), (28 + side * (18 + w), y - 3 + (y > 5) * 3 + (y > 15) * 3)], 1.8, YELLOW, .7)


def reading(p):
    child(p, 4, legs=(((-13, 27), (-3, 31)), ((13, 27), (3, 31))))
    p.shape([(12, 27), (28, 30), (28, 43), (12, 40)], RED)
    p.shape([(44, 27), (28, 30), (28, 43), (44, 40)], RED)
    p.oval(20, 34, 3, 3, YELLOW, 0)
    p.oval(36, 34, 3, 3, YELLOW, 0)
    for x in (12, 44):
        p.oval(x, 35, 2.4, 2.4, KIDS[4][0])


def bath(p):
    head(p, 1, 27, 17, "smile")
    for x, y, r in ((17, 7, 4), (24, 4, 5), (32, 5, 4.4), (37, 9, 3)):
        p.oval(x, y, r, r, WHITE)
    p.line([(47, 34), (47, 22), (41, 22), (41, 25)], 2, GREY)
    p.shape([(3, 32), (53, 32), (48, 47), (8, 47)], SKY)
    p.oval(12, 50, 3, 3, GREY)
    p.oval(44, 50, 3, 3, GREY)
    p.line([(2, 32), (54, 32)], 3, WHITE)
    for x, y, r in ((9, 29, 3.4), (15, 27, 4), (22, 29, 3.6), (32, 29, 4), (39, 30, 3)):
        p.oval(x, y, r, r, WHITE)
    drop(p, 41, 30)


def driving(p):
    p.shape([(13, 28), (18, 8), (42, 8), (47, 28)], (214, 238, 255))
    head(p, 3, 30, 19)
    p.shape([(1, 28), (53, 28), (56, 34), (56, 44), (1, 44)], RED)
    p.line([(18, 7), (42, 7)], 3, RED)
    p.line([(38, 34), (43, 24)], 1.8, INK, 0)
    p.line([(33, 29), (41, 27)], 3, KIDS[3][0])
    p.box(20, 32, 16, 9, (196, 44, 48), .7)
    p.oval(55, 36, 2, 2.4, YELLOW)
    for x in (13, 44):
        p.oval(x, 45, 6.4, 6.4, SHOE)
        p.oval(x, 45, 2.8, 2.8, GREY, 0)


def kicking(p):
    child(p, 2, at=(22, 14), arms=[(1, ((11, 15), (17, 11)))], behind=[(-1, ((-12, 14), (-16, 19)))],
          legs=(((-3, 29), (-5, 35)), ((11, 24), (19, 28))))
    p.oval(50, 34, 6, 6, WHITE)
    p.oval(50, 34, 2.2, 2.2, INK, 0)
    for a in range(5):
        p.oval(50 + 5.6 * math.cos(a * 1.257), 34 + 5.6 * math.sin(a * 1.257), 1.2, 1.2, INK, 0)


def bike(p):
    for x in (11, 45):
        p.oval(x, 43, 9, 9, SHOE)
        p.oval(x, 43, 6.4, 6.4, (226, 236, 248), 0)
        p.oval(x, 43, 1.4, 1.4, INK, 0)
    p.line([(11, 43), (20, 32), (39, 30), (27, 43), (11, 43)], 1.8, GREEN)
    p.line([(27, 43), (19, 30)], 1.8, GREEN)
    p.line([(45, 43), (38, 25), (43, 24)], 1.8, GREEN)
    p.line([(15, 29), (22, 29)], 2.4, INK, 0)
    skin, _, shirt, trousers, _ = KIDS[4]
    p.line([(20, 27), (30, 33), (27, 42)], 4, trousers)
    p.oval(29, 44, 3.4, 2, SHOE)
    p.shape([(16, 27), (24, 15), (30, 19), (23, 29)], shirt)
    limb(p, [(27, 19), (34, 24), (42, 23)], shirt, skin)
    head(p, 4, 29, 10)
    p.shape([(18, 6), (21, -1), (29, -4), (37, -1), (40, 6)], RED)


def singing(p):
    child(p, 3, arms=[(1, ((11, 17), (5, 11)))], behind=[(-1, ((-13, 13), (-16, 4)))], legs=STAND, face="open")
    p.line([(33, 26), (31, 30)], 2, SHOE)
    p.oval(33.5, 23.5, 2.8, 2.8, GREY)
    note(p, 45, 14, PURPLE)
    note(p, 51, 25, RED)
    note(p, 5, 10, BLUE)


def painting(p):
    p.line([(38, 14), (34, 52)], 2, BROWN)
    p.line([(48, 14), (52, 52)], 2, BROWN)
    p.box(32, 10, 23, 26, WHITE)
    p.oval(47, 17, 3.4, 3.4, YELLOW, 0)
    p.shape([(33, 35), (33, 29), (39, 24), (46, 30), (54, 27), (54, 35)], GREEN, 0)
    child(p, 0, at=(14, 15), arms=[(1, ((13, 16), (17, 11)))], legs=STAND, behind=[(-1, ((-9, 18), (-8, 22)))], tilt=1)
    p.line([(31, 26), (37, 22)], 1.6, BROWN)
    p.oval(38, 21, 1.8, 1.8, RED, .7)
    p.oval(8, 38, 5.6, 4, TAN)
    for x, y, c in ((5, 37, RED), (8, 36, BLUE), (11, 38, YELLOW)):
        p.oval(x, y, 1.2, 1.2, c, 0)


def sneezing(p):
    child(p, 4, at=(22, 15), arms=[(1, ((11, 17), (5, 9)))], behind=[(-1, ((-10, 18), (-10, 23)))],
          legs=STAND, face="sneeze", tilt=2)
    p.shape([(23, 18), (31, 17), (33, 26), (24, 27)], WHITE)
    p.oval(28, 25, 2.2, 2.2, KIDS[4][0])
    for x, y in ((40, 14), (45, 20), (41, 27), (50, 13), (51, 27)):
        drop(p, x, y)
    for y0, y1 in ((9, 5), (33, 37)):
        p.line([(38, y0), (46, y1)], 1.6, SKY, .7)


def kite(p):
    p.line([(26, 24), (36, 20), (45, 14)], .9, INK, 0)
    p.shape([(46, -5), (55, 5), (46, 17), (38, 5)], RED)
    p.shape([(46, -5), (55, 5), (46, 5)], YELLOW, 0)
    p.shape([(46, 17), (38, 5), (46, 5)], BLUE, 0)
    p.line([(46, 17), (50, 22), (46, 27), (50, 32)], 1, INK, 0)
    for x, y in ((50, 22), (46, 27), (50, 32)):
        p.oval(x, y, 2, 1.4, PINK, .7)
    child(p, 2, at=(15, 16), arms=[(1, ((9, 14), (12, 8)))], behind=[(-1, ((-10, 18), (-10, 23)))], legs=STAND)


def hugging(p):
    child(p, 0, at=(28, 13), legs=STAND, face="sleep")
    fur = (190, 130, 80)
    for side in (-1, 1):
        p.oval(28 + side * 6, 45, 3.4, 3, fur)
    p.oval(28, 40, 8, 7, fur)
    for side in (-1, 1):
        p.oval(28 + side * 6, 24, 2.8, 2.8, fur)
    p.oval(28, 29, 8, 6.6, fur)
    p.oval(28, 31.6, 4, 2.8, CREAM, 0)
    p.eyes(28, 28, 3.4, 1.2)
    p.oval(28, 31, 1.6, 1.1, INK, 0)
    p.curve(28, 32.4, 4, 1.2)
    for side in (-1, 1):
        limb(p, [(28 + side * 8, 27), (28 + side * 15, 34), (28 + side * 4, 40)], RED, KIDS[0][0])
        p.oval(28 + side * 3, 40, 2.4, 2.2, KIDS[0][0])
    for x, y in ((6, 14), (50, 12)):
        p.shape([(x, y + 5), (x - 5, y), (x - 4, y - 3), (x - 1.6, y - 3), (x, y - 1.4), (x + 1.6, y - 3), (x + 4, y - 3),
                 (x + 5, y)], RED)


def bubbles(p):
    child(p, 3, at=(17, 15), arms=[(1, ((11, 16), (14, 9)))], behind=[(-1, ((-10, 18), (-10, 23)))],
          legs=STAND, face="open", tilt=2)
    p.line([(31, 27), (31, 21)], 1.4, PURPLE, .7)
    p.oval(31, 18, 3, 3, PURPLE, .7)
    p.oval(31, 18, 1.8, 1.8, (214, 238, 255), 0)
    for x, y, r in ((40, 13, 4), (50, 20, 5), (44, 30, 3.4), (49, 5, 3.6), (53, 34, 2.4)):
        p.oval(x, y, r, r, (200, 232, 255), .8)
        p.oval(x - r * .35, y - r * .35, r * .3, r * .3, WHITE, 0)


def waving(p):
    child(p, 0, arms=[(1, ((13, 9), (17, -3)))], behind=[L_DOWN], legs=STAND, face="laugh")
    skin = KIDS[0][0]
    for dx, dy in ((-3, -4), (0, -5.4), (3, -4)):
        p.line([(45, 12), (45 + dx, 12 + dy)], 1.5, skin)
    p.oval(45, 12, 2.8, 2.8, skin, 0)
    p.line([(52, 5), (54, 10), (52, 15)], 1.4, SKY, .7)
    p.line([(38, 2), (36, 5)], 1.4, SKY, .7)


def climbing(p):
    for x in (10, 46):
        p.line([(x, -4), (x, 54)], 2.4, BROWN)
    for y in (0, 10, 20, 30, 40, 50):
        p.line([(10, y), (46, y)], 2, TAN)
    child(p, 4, at=(28, 16), arms=[(-1, ((-14, 6), (-13, -6))), (1, ((14, 13), (14, 4)))],
          legs=(((-10, 22), (-8, 32)), ((6, 28), (7, 33))))


def sweeping(p):
    p.line([(47, 6), (36, 42)], 2, BROWN)
    p.shape([(32, 40), (40, 42), (41, 52), (25, 50)], YELLOW)
    for x in (30, 34, 38):
        p.line([(x + 1, 44), (x - 1, 50)], .9, (206, 152, 40), 0)
    child(p, 2, at=(20, 14), arms=[(1, ((14, 12), (23, 7))), (-1, ((-5, 21), (17, 22)))], legs=STAND)
    for x, y in ((48, 49), (53, 45), (46, 42)):
        p.oval(x, y, 2.4, 2, (214, 208, 214), .7)


DRAWN = {
    "Animals": {
        "Lion": lion, "Elephant": elephant, "Frog": frog, "Penguin": penguin, "Dog": dog, "Cat": cat,
        "Bunny Rabbit": bunny, "Bear": bear, "Pig": pig, "Cow": cow, "Duck": duck, "Monkey": monkey,
        "Giraffe": giraffe, "Snake": snake, "Turtle": turtle, "Fish": fish, "Octopus": octopus,
        "Butterfly": butterfly, "Bee": bee, "Owl": owl, "Crab": crab, "Snail": snail, "Whale": whale, "Sheep": sheep,
    },
    "Act It Out": {
        "Sleeping": sleeping, "Brushing Teeth": brushing_teeth, "Jumping": jumping, "Swimming": swimming,
        "Eating": eating, "Drinking": drinking, "Dancing": dancing, "Running": running, "Crying": crying,
        "Laughing": laughing, "Reading": reading, "Taking a Bath": bath, "Driving": driving,
        "Kicking a Ball": kicking, "Riding a Bike": bike, "Singing": singing, "Painting": painting,
        "Sneezing": sneezing, "Flying a Kite": kite, "Hugging": hugging, "Blowing Bubbles": bubbles,
        "Waving": waving, "Climbing": climbing, "Sweeping": sweeping,
    },
}


def cells(pack, name):
    pen = Pen()
    DRAWN[pack][name](pen)
    return pen.cells()
