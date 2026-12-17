"""Draws the profile banner: a pixel-art room at night, rain on the window, someone coding.

    python3 banner/make_banner.py        # writes assets/banner.svg

Everything is drawn on a 320x128 pixel grid and written as one <path> per colour.
The moving parts (rain, typing, lights, steam, the cat) are separate groups animated
with CSS, which GitHub plays inside SVG images.
"""
import math
import random
from pathlib import Path

W, H = 320, 128
random.seed(410)

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def bayer(x, y):
    return BAYER[y % 4][x % 4] / 16 - 0.5


class Grid:
    def __init__(self):
        self.p = [[None] * W for _ in range(H)]

    def px(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.p[y][x] = c

    def rect(self, x0, y0, x1, y1, c):  # inclusive corners
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def rows(self, spans, c):  # {y: (x0, x1) or [(x0, x1), ...]}
        for y, s in spans.items():
            for x0, x1 in (s if isinstance(s, list) else [s]):
                self.rect(x0, y, x1, y, c)

    def pts(self, pts, c):
        for x, y in pts:
            self.px(x, y, c)

    def paths(self, extra=""):
        """Greedy rectangle merge, one <path> per colour."""
        seen = [[False] * W for _ in range(H)]
        by_col = {}
        for y in range(H):
            for x in range(W):
                c = self.p[y][x]
                if c is None or seen[y][x]:
                    continue
                w = 1
                while x + w < W and self.p[y][x + w] == c and not seen[y][x + w]:
                    w += 1
                h = 1
                while y + h < H and all(self.p[y + h][x + i] == c and not seen[y + h][x + i] for i in range(w)):
                    h += 1
                for yy in range(y, y + h):
                    for xx in range(x, x + w):
                        seen[yy][xx] = True
                by_col.setdefault(c, []).append(f"M{x} {y}h{w}v{h}h-{w}z")
        return "".join(f'<path fill="{c}"{extra} d="{"".join(d)}"/>' for c, d in by_col.items())


# ---------------------------------------------------------------- fonts
F5 = {  # 5x7 title font (variable width)
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["111", "010", "010", "010", "010", "010", "111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    ",": ["00", "00", "00", "00", "00", "11", "11", "01", "10"],
    "'": ["11", "01", "10", "00", "00", "00", "00"],
    " ": ["000"] * 7,
}
F3 = {  # 3x5 subtitle font
    "U": ["101", "101", "101", "101", "111"], "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"], "S": ["011", "100", "010", "001", "110"],
    "I": ["111", "010", "010", "010", "111"], "L": ["100", "100", "100", "100", "111"],
    "D": ["110", "101", "101", "101", "110"], "E": ["111", "100", "110", "100", "111"],
    "R": ["110", "101", "110", "101", "101"], "V": ["101", "101", "101", "101", "010"],
    "A": ["010", "101", "111", "101", "101"], "N": ["1001", "1101", "1011", "1001", "1001"],
    "O": ["010", "101", "101", "101", "010"], "·": ["0", "0", "1", "0", "0"],
    " ": ["00"] * 5,
}


def text_width(s, font, scale=1):
    return (sum(len(font[ch][0]) for ch in s) + len(s) - 1) * scale


def draw_text(g, s, font, x0, y0, c, scale=1):
    x = x0
    for ch in s:
        rows = font[ch]
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    g.rect(x + rx * scale, y0 + ry * scale, x + rx * scale + scale - 1, y0 + ry * scale + scale - 1, c)
        x += (len(rows[0]) + 1) * scale


# ---------------------------------------------------------------- layout
GX0, GY0, GX1, GY1 = 15, 9, 165, 78          # window glass
GH = GY1 - GY0 + 1


def in_glass(x, y):
    return GX0 <= x <= GX1 and GY0 <= y <= GY1


SPOT = {}        # things drawn after the flip, by their pre-flip position
back = Grid()    # sky and city, seen through the glass
front = Grid()   # the room
anim = []        # (svg, layer) where layer is "sky" (under the room) or "top"
css = []


# ---------------------------------------------------------------- sky and city (back)
def sky():
    bands = [(20, "#0e1430"), (32, "#131b3b"), (46, "#192346"), (99, "#202d55")]
    for y in range(GY0, GY1 + 1):
        for x in range(GX0, GX1 + 1):
            yy = y + bayer(x, y) * 6
            back.px(x, y, next(c for lim, c in bands if yy < lim))
    for cx, cy, rw in [(40, 12, 18), (100, 14, 24), (150, 11, 14)]:     # low rain clouds
        for y in range(cy - 3, cy + 3):
            for x in range(cx - rw, cx + rw):
                if ((x - cx) / rw) ** 2 + ((y - cy) / 3.2) ** 2 + bayer(x, y) * 0.5 < 1 and in_glass(x, y):
                    back.px(x, y, "#0b1027")
    for x in range(GX0, GX1 + 1):                                       # North Shore mountains
        top = int(45 + 5 * math.sin(x / 17) + 3 * math.sin(x / 6.5 + 1))
        for y in range(top, GY1 + 1):
            back.px(x, y, "#18214a" if y > top else "#1f2a55")


def city():
    x = GX0 - 3
    while x < GX1:                                                      # far buildings
        w, top = random.randint(5, 11), random.randint(47, 60)
        for y in range(top, GY1 + 1):
            for xx in range(x, x + w):
                if in_glass(xx, y):
                    lit = xx % 2 == 0 and y % 3 == 0 and y > top + 1 and random.random() < 0.22
                    back.px(xx, y, "#36507f" if lit else "#1b2850")
        x += w + random.randint(0, 2)
    x, lit_windows, tall = GX0 - 4, [], []
    while x < GX1:                                                      # near buildings
        w, top = random.randint(9, 18), random.randint(30, 58)
        tall.append((top, x, w))
        for y in range(top, GY1 + 1):
            for xx in range(x, x + w):
                if not in_glass(xx, y):
                    continue
                back.px(xx, y, "#17213f" if xx == x else "#10172f")
                if (xx - x) % 3 == 1 and (y - top) % 3 == 2 and xx < x + w - 1 and random.random() < 0.32:
                    c = "#f3c46b" if random.random() < 0.7 else "#7fd6ff"
                    back.px(xx, y, c)
                    lit_windows.append((xx, y, c))
        x += w + random.randint(1, 4)
    for xx, y, c in random.sample(lit_windows, 7):                      # windows that flicker
        i = len(css)
        back.px(xx, y, "#10172f")
        anim.append((f'<rect class="fw{i}" x="{xx}" y="{y}" width="1" height="1" fill="{c}"/>', "sky"))
        d, a = random.uniform(3, 9), random.randint(10, 80)
        css.append(f".fw{i}{{animation:fw{i} {d:.1f}s steps(1) infinite}}"
                   f"@keyframes fw{i}{{0%,{a}%{{opacity:1}}{a + 1}%,{a + 12}%{{opacity:0}}{a + 13}%,100%{{opacity:1}}}}")
    top, x, w = min(t for t in tall if GX0 + 10 < t[1] < GX1 - 30)      # antenna on the tallest
    ax = x + w // 2
    back.rect(ax, top - 6, ax, top - 1, "#2a3560")
    anim.append((f'<rect class="blink" x="{ax}" y="{top - 7}" width="1" height="1" fill="#ff4d5e"/>', "sky"))
    signs = [t for t in tall if t[2] >= 13 and GX0 < t[1] and t[1] + t[2] < GX1 and t != (top, x, w)]
    t, sx, sw = max(signs, key=lambda s: -s[0])                         # neon </> sign
    ox, oy = sx + (sw - 11) // 2, t + 4
    back.rect(ox - 1, oy - 1, ox + 11, oy + 5, "#0b1126")
    SPOT["neon"] = (ox, oy)
    for _ in range(14):                                                 # drops sliding down the glass
        dx, dy = random.randint(GX0 + 1, GX1 - 1), random.randint(GY0 + 2, GY1 - 6)
        for k in range(random.randint(1, 4)):
            back.px(dx, dy + k, "#3b5089")


sky()
city()

# lightning: a faint flash every so often
anim.append((f'<rect class="flash" x="{GX0}" y="{GY0}" width="{GX1 - GX0 + 1}" height="{GH}" fill="#cfdcff"/>', "sky"))


# rain: a tile twice the glass height, slid down and a little left, clipped to the glass
def rain(name, n, length, color, opacity, dx, dur):
    drops = []
    for _ in range(n):
        x, y = random.randint(GX0, GX1 + dx), random.randint(0, GH - 1)
        drops += [(x, y), (x + dx, y - GH)]
    d = "".join(f"M{x} {GY0 + y}h1v{length}h-1z" for x, y in drops)
    anim.append((f'<g clip-path="url(#glass)"><path class="{name}" fill="{color}" fill-opacity="{opacity}" d="{d}"/></g>', "sky"))
    css.append(f".{name}{{animation:{name} {dur}s linear infinite}}"
               f"@keyframes {name}{{from{{transform:translate(0,0)}}to{{transform:translate(-{dx}px,{GH}px)}}}}")


rain("rf", 90, 2, "#6684c4", 0.5, 3, 1.15)
rain("rn", 46, 4, "#a8c4f4", 0.8, 6, 0.6)


# ---------------------------------------------------------------- the room (front)
def wall():
    lamp, screen = (207, 84), (94, 82)
    for y in range(H):
        for x in range(W):
            if in_glass(x, y):
                continue
            j = bayer(x, y) * 7
            d = math.dist((x, y), lamp) + j
            if d < 18:
                c = "#4a3a58"
            elif d < 30:
                c = "#392f52"
            elif d < 46:
                c = "#2a2546"
            else:
                ds = math.dist((x, y), screen) + j
                c = "#26304f" if ds < 16 else "#212542" if ds < 27 else "#1c1a36"
            front.px(x, y, c)
    front.rect(0, 0, W - 1, 1, "#141228")                               # ceiling shadow
    front.rect(0, 113, W - 1, 115, "#2b2442")                           # baseboard
    front.rect(0, 113, W - 1, 113, "#352d50")
    for y in range(116, H):                                             # floor
        for x in range(W):
            seam = y == 121 or (y < 121 and x % 29 == 7) or (y > 121 and x % 29 == 21)
            front.px(x, y, "#1a1424" if seam else "#231b30")
    for y in range(117, 125):                                           # rug
        for x in range(66, 156):
            edge = y in (117, 124) or x in (66, 155)
            dot = (x + y) % 6 == 0 and not edge
            front.px(x, y, "#62405e" if edge else "#7a5274" if dot else "#4c3049")
    for x in range(96, 134):                                            # chair shadow
        front.px(x, 116, "#170f1f")


def window():
    front.rect(0, 3, 175, 4, "#6b5a8a")                                 # curtain rod
    front.rect(0, 3, 175, 3, "#8a78a8")
    for y in range(5, 90):                                              # curtain
        sway = 1 if y > 70 else 0
        for x in range(1, 11 + sway):
            front.px(x, y, "#33264c" if x % 3 == 0 else "#40305e")
    front.rect(2, 60, 11, 61, "#c9a46a")                                # tie-back
    front.rect(12, 6, 168, 80, "#2f3560")
    front.rect(12, 6, 168, 6, "#1a1d38")
    front.rect(12, 6, 12, 80, "#1a1d38")
    front.rect(14, 8, 166, 8, "#3d4475")
    front.rect(14, 8, 14, 79, "#3d4475")
    for y in range(GY0, GY1 + 1):
        for x in range(GX0, GX1 + 1):
            front.p[y][x] = None
    front.rect(89, GY0, 91, GY1, "#2f3560")                             # mullions
    front.rect(90, GY0, 90, GY1, "#3d4475")
    front.rect(GX0, 43, GX1, 44, "#2f3560")
    front.rect(GX0, 43, GX1, 43, "#3d4475")
    front.rect(9, 81, 171, 83, "#383e6c")                               # sill
    front.rect(9, 81, 171, 81, "#555c94")
    front.rect(10, 84, 170, 84, "#15142a")


def right_wall():
    # shelf, books, cactus
    front.rect(236, 62, 306, 63, "#6a4a36")
    front.rect(236, 62, 306, 62, "#8a6246")
    for bx in (242, 300):
        front.rect(bx, 64, bx + 1, 66, "#3a271d")
    x = 240
    for c in ["#b8545a", "#4d79a8", "#d9a441", "#5c9a6a", "#8a5aa8", "#d07a4e", "#4d79a8", "#efe4c8"]:
        w, h = random.randint(2, 4), random.randint(7, 11)
        front.rect(x, 62 - h, x + w - 1, 61, c)
        front.rect(x, 62 - h + 2, x + w - 1, 62 - h + 2, "#e8dfc8")
        x += w + (1 if random.random() < 0.3 else 0)
    front.rect(x + 1, 55, x + 2, 61, "#b8545a")                         # a leaning book
    front.rect(x + 3, 53, x + 4, 59, "#b8545a")
    front.rect(285, 57, 291, 61, "#b8643f")
    front.rect(285, 57, 291, 57, "#d07a4e")
    front.rect(287, 50, 289, 56, "#5c9a6a")
    front.rect(285, 52, 286, 54, "#5c9a6a")
    front.rect(285, 51, 285, 52, "#5c9a6a")
    front.rect(290, 53, 291, 55, "#5c9a6a")
    front.pts([(288, 51), (287, 53), (289, 55)], "#8ccf9a")
    # string lights: wire now, bulbs are animated
    bulbs = []
    for x in range(176, 318):
        y = round(4 + 5 * (1 - ((x - 247) / 71) ** 2))
        front.px(x, y, "#4a4060")
        if (x - 178) % 9 == 0:
            bulbs.append((x, y + 1))
    cols = ["#ffd36e", "#ff8fb1", "#7fe0d0"]
    for k in (0, 1):
        d = "".join(f'<rect x="{x}" y="{y}" width="2" height="2" fill="{cols[i % 3]}"/>'
                    for i, (x, y) in enumerate(bulbs) if i % 2 == k)
        anim.append((f'<g class="bulb{k}">{d}</g>', "top"))


def lamp_and_bed():
    front.rows({80: (202, 211), 81: (201, 212), 82: (201, 212), 83: (200, 213), 84: (200, 213),
                85: (199, 214), 86: (199, 214), 87: (198, 215)}, "#eeb15f")
    front.rect(202, 80, 211, 80, "#d99a50")
    front.pts([(201, 81), (201, 82), (200, 83), (200, 84), (199, 85), (199, 86), (198, 87)], "#c98a45")
    front.rect(198, 87, 215, 87, "#ffe3a6")
    front.rect(206, 88, 207, 94, "#7a7488")
    front.rect(203, 95, 210, 96, "#8a849a")
    front.rect(202, 97, 211, 97, "#5e586e")
    front.rect(191, 98, 223, 99, "#6a4a36")                             # nightstand
    front.rect(191, 98, 223, 98, "#a87850")
    front.rect(193, 100, 221, 115, "#4a3428")
    front.rect(193, 106, 221, 106, "#3a271d")
    front.px(207, 103, "#c9a46a")
    front.px(207, 109, "#c9a46a")
    front.rect(213, 90, 220, 97, "#15121c")                             # Rubik's cube
    faces = ["#e84a4a", "#f7f7f2", "#3d7be0", "#f5d33f", "#3fbf5f", "#e84a4a", "#f08a2e", "#3d7be0", "#f7f7f2"]
    for k, c in enumerate(faces):
        fx, fy = 214 + (k % 3) * 2, 91 + (k // 3) * 2
        front.rect(fx, fy, fx + 1, fy + 1, c)
    front.rect(316, 76, 319, 115, "#4a3650")                            # bed
    front.rect(316, 76, 319, 76, "#5e4766")
    front.rect(230, 104, 315, 112, "#3b2b40")
    front.rect(232, 112, 234, 115, "#2b1f30")
    front.rect(311, 112, 313, 115, "#2b1f30")
    front.rect(298, 91, 315, 96, "#d8d5ea")
    front.rect(298, 96, 315, 96, "#a9a6c4")
    front.rect(298, 91, 298, 96, "#a9a6c4")
    front.rect(230, 96, 315, 105, "#34477c")
    front.rect(230, 96, 315, 96, "#4a62a0")
    front.rect(228, 97, 231, 109, "#2c3d6e")
    for k in range(6):
        front.pts([(240 + k * 12 + i, 99 + i // 2) for i in range(7)], "#283a68")
    # cat
    front.rows({90: (258, 268), 91: (256, 270), 92: (255, 272), 93: (255, 273), 94: (255, 273),
                95: (256, 273), 89: (270, 275), 88: [(270, 270), (275, 275)]}, "#141019")
    front.rect(269, 90, 276, 93, "#141019")
    front.rect(259, 90, 266, 90, "#2a2436")
    front.pts([(271, 91), (272, 91), (274, 91), (275, 91)], "#5a5470")
    front.rect(254, 96, 262, 96, "#141019")


def desk():
    front.rect(16, 91, 180, 93, "#6b4a36")
    front.rect(16, 91, 180, 91, "#8a6246")
    front.rect(70, 91, 118, 91, "#9a8494")                              # screen light on the desk
    front.rect(16, 94, 180, 97, "#4e3527")
    front.rect(16, 97, 180, 97, "#3a271d")
    for lx in (19, 174):
        front.rect(lx, 98, lx + 3, 115, "#3f2b20")
        front.rect(lx, 98, lx, 115, "#4e3527")
    # chess set: board edge-on, a few pieces each side
    for x in range(24, 48):
        front.px(x, 89, "#e8dcc0" if (x // 2) % 2 else "#5a3d2b")
    front.rect(24, 90, 47, 90, "#3a271d")
    pieces = {
        "pawn": ["010", "111", "010", "111"],
        "rook": ["101", "111", "010", "010", "111"],
        "king": ["010", "111", "010", "111", "010", "111"],
        "queen": ["101", "010", "111", "010", "010", "111"],
        "knight": ["0110", "1111", "0011", "0110", "1111"],
    }
    for name, x, c in [("pawn", 25, "#f1e8d4"), ("rook", 29, "#f1e8d4"), ("king", 33, "#f1e8d4"),
                       ("queen", 37, "#4a3d60"), ("knight", 41, "#4a3d60"), ("pawn", 45, "#4a3d60")]:
        rows = pieces[name]
        for ry, row in enumerate(rows):
            for rx, b in enumerate(row):
                if b == "1":
                    front.px(x + rx, 88 - len(rows) + 1 + ry, c)
    # mug
    front.rect(140, 85, 145, 90, "#e6dfcc")
    front.rect(145, 86, 145, 90, "#bdb5a2")
    front.rect(140, 85, 145, 85, "#f4efe2")
    front.rect(140, 88, 145, 88, "#c25b5b")
    front.pts([(146, 86), (147, 86), (147, 87), (147, 88), (146, 88)], "#e6dfcc")
    # plant
    front.rect(155, 84, 166, 84, "#d07a4e")
    front.rect(156, 85, 165, 90, "#b8643f")
    front.rect(165, 85, 165, 90, "#8f4b2f")
    for cx, cy, rx, ry in [(160, 80, 3, 4), (156, 77, 3, 2), (164, 76, 3, 2), (159, 73, 2, 3), (163, 81, 3, 2), (155, 81, 2, 2)]:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2 < 1:
                    hi = (x - cx) + (y - cy) < -1
                    front.px(x, y, "#67b97f" if hi else "#3f8a5a")
    front.pts([(160, 84), (159, 83), (161, 83), (157, 79), (163, 78)], "#2f6b47")
    # laptop
    front.rect(76, 62, 112, 87, "#2b2e40")
    front.rect(76, 62, 112, 62, "#3a3e54")
    front.rect(78, 64, 110, 85, "#0e1626")
    front.px(94, 63, "#44485e")
    front.rect(74, 88, 114, 88, "#9aa0b8")
    front.rect(73, 89, 115, 89, "#7a8098")
    front.rect(72, 90, 116, 90, "#5b6078")


def person():
    hoodie, shade, rim_l, rim_r = "#7c3a4c", "#5b2837", "#6b5a8a", "#9a4b5e"
    front.rows({81: (104, 124), 82: (101, 127), 83: (99, 129)}, hoodie)
    front.rect(97, 84, 131, 100, hoodie)
    front.rect(97, 84, 98, 100, rim_l)
    front.rect(129, 84, 131, 100, rim_r)
    front.rect(132, 86, 134, 92, shade)                                 # right elbow
    front.rows({84: (95, 98), 85: (93, 98), 86: (91, 97), 87: (90, 95), 88: (89, 93)}, hoodie)
    front.pts([(93, 85), (91, 86), (90, 87), (89, 88), (90, 88)], rim_l)
    front.rect(106, 81, 122, 86, "#6a3042")                             # hood
    front.rect(109, 82, 119, 83, "#4e2232")
    front.rect(108, 86, 120, 86, shade)
    front.rect(106, 87, 122, 87, shade)
    front.rect(111, 80, 117, 80, "#b97c62")                             # neck
    hair = "#16131d"
    front.rows({64: [(111, 112), (116, 117)], 65: (109, 118), 66: (108, 120), 67: (107, 121),
                78: (107, 121), 79: (108, 120)}, hair)
    front.rect(106, 68, 122, 77, hair)
    front.pts([(105, 70), (105, 71), (123, 69), (123, 70), (119, 63), (120, 64)], hair)
    front.rect(105, 73, 105, 75, "#e2a886")                             # ears
    front.rect(123, 73, 123, 75, "#e2a886")
    front.pts([(105, 74), (123, 74)], "#b97c62")
    front.pts([(110, 66), (111, 66), (112, 66), (113, 66), (109, 67), (110, 67), (111, 67), (108, 68), (109, 68),
               (115, 69), (116, 70), (113, 72), (118, 73), (111, 75), (116, 76), (119, 71)], "#2e2a3a")
    front.pts([(106, y) for y in range(68, 77)] + [(107, 67), (108, 66), (105, 70)], "#4d6fae")
    front.pts([(122, 69), (122, 70), (122, 72)], "#3a2f44")
    # chair, in front of him
    front.rows({86: (103, 125), 87: (102, 126)}, "#22233a")
    front.rect(101, 88, 127, 106, "#22233a")
    front.rect(103, 86, 125, 86, "#3a3c5c")
    front.rect(101, 88, 101, 106, "#3a3c5c")
    front.rect(127, 88, 127, 106, "#34304a")
    front.rect(114, 90, 114, 104, "#1a1b2e")
    front.rect(95, 104, 100, 107, "#2a2b44")
    front.rect(128, 104, 133, 107, "#2a2b44")
    front.rect(112, 107, 115, 112, "#2a2b44")
    front.rect(112, 107, 112, 112, "#3a3c5c")
    front.rect(101, 113, 127, 113, "#1d1e30")
    for wx in (100, 113, 127):
        front.rect(wx, 114, wx + 1, 115, "#0f1020")


wall()
window()
right_wall()
lamp_and_bed()
desk()
person()

# The room is drawn window-left; flip it so the title sits on the left.
for g in (back, front):
    g.p = [row[::-1] for row in g.p]
MIRROR = f'transform="matrix(-1 0 0 1 {W} 0)"'


def mx(x0, x1):
    """Left edge after the flip of a span drawn at x0..x1 before it."""
    return W - 1 - x1


# title: chunky rounded font, outlined, pink-to-lilac
T14 = {
    "H": ["111000111"] * 6 + ["111111111"] * 2 + ["111000111"] * 6,
    "I": ["111"] * 14,
    "M": ["11000000011", "11100000111", "11110001111", "11111011111", "11101110111", "11100100111"] + ["11100000111"] * 8,
    "A": ["001111100", "011111110"] + ["111000111"] * 5 + ["111111111"] * 2 + ["111000111"] * 5,
    "D": ["111111000", "111111100", "111001110"] + ["111000111"] * 8 + ["111001110", "111111100", "111111000"],
    ",": ["000"] * 10 + ["111", "111", "011", "011", "110"],
    "'": ["111", "111", "011", "110"] + ["000"] * 10,
    " ": ["0000"] * 14,
}
title = "HI, I'M ADAM"
tw = sum(len(T14[c][0]) for c in title) + 2 * (len(title) - 1)
tx, ty = 73 - tw // 2, 15
fill = set()
x = tx
for ch in title:
    for ry, row in enumerate(T14[ch]):
        for rx, b in enumerate(row):
            if b == "1":
                fill.add((x + rx, ty + ry))
    x += len(T14[ch][0]) + 2
outline = {(x + dx, y + dy) for x, y in fill for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - fill
for x, y in fill | outline:
    front.px(x + 2, y + 2, "#4b1f63")
front.pts(outline, "#1b1030")
for x, y in fill:
    r = y - ty
    front.px(x, y, "#fff4fb" if r < 4 else "#ffc6e4" if r < 9 else "#e9a8ff")
sub = "UBC CS \u00b7 BUILDER \u00b7 VANCOUVER"
draw_text(front, sub, F3, 73 - text_width(sub, F3) // 2, 36, "#9ad4ff")

# album poster: SOUR (a pixel nod, not the real cover). Everything stays inside the frame.
px0, py0, PW, PH = 112, 42, 28, 34
inner = lambda x, y: px0 + 1 <= x <= px0 + PW - 2 and py0 + 1 <= y <= py0 + PH - 2
front.rect(px0, py0, px0 + PW - 1, py0 + PH - 1, "#3a2c4e")            # frame
front.rect(px0 + 1, py0 + 1, px0 + PW - 2, py0 + PH - 2, "#9b7fd4")    # purple background
draw_text(front, "SOUR", F3, px0 + (PW - text_width("SOUR", F3)) // 2, py0 + 3, "#f7f2ff")
cx, hy = px0 + PW // 2, py0 + 19
hair, skin, skin_d, top = "#3a2622", "#f0c4a8", "#d8a088", "#2a1f3a"
for y in range(py0 + 10, py0 + 30):                                       # hair, long past the shoulders
    for x in range(cx - 8, cx + 8):
        head = ((x - cx + 0.5) / 7.5) ** 2 + ((y - hy) / 8.5) ** 2 < 1
        strands = (cx - 8 <= x <= cx - 5 or cx + 4 <= x <= cx + 7) and hy <= y <= py0 + 29
        if (head or strands) and inner(x, y):
            front.px(x, y, hair)
for y in range(py0 + 13, py0 + 25):                                       # face with a chin
    half = 4 if y < py0 + 23 else 3 if y == py0 + 23 else 2
    front.rect(cx - half, y, cx + half - 1, y, skin)
front.rect(cx - 4, py0 + 13, cx + 3, py0 + 13, hair)                      # fringe
front.pts([(cx - 4, py0 + 14), (cx + 3, py0 + 14)], hair)
front.rect(cx - 1, py0 + 25, cx, py0 + 26, skin_d)                        # neck
for y, half in [(py0 + 27, 5), (py0 + 28, 8), (py0 + 29, 10), (py0 + 30, 11), (py0 + 31, 11)]:
    for x in range(cx - half, cx + half):
        if inner(x, y):
            front.px(x, y, top)
front.pts([(cx - 2, py0 + 18), (cx + 1, py0 + 18)], "#3a2622")            # eyes
front.rect(cx - 1, py0 + 22, cx, py0 + 22, "#c76a72")                     # mouth
for (sx, sy), c in [((-4, 15), "#ff7ab8"), ((2, 15), "#7ed957"), ((-4, 20), "#5bc0ff"),
                    ((2, 20), "#ff5a5a"), ((-1, 23), "#f7f2ff")]:
    front.rect(cx + sx, py0 + sy, cx + sx + 1, py0 + sy + 1, c)          # stickers
front.pts([(cx, py0 + 15), (cx - 1, py0 + 16), (cx, py0 + 16), (cx + 1, py0 + 16), (cx, py0 + 17)], "#ffd84d")

# neon sign, so it still reads </>
nx, ny = SPOT["neon"]
nx = mx(nx, nx + 10)
neon = Grid()
for gx, gy in [(2, 0), (1, 1), (0, 2), (1, 3), (2, 4), (6, 0), (6, 1), (5, 2), (4, 3), (4, 4),
               (8, 0), (9, 1), (10, 2), (9, 3), (8, 4)]:
    neon.px(nx + gx, ny + gy, "#ff5fa2")
anim.append((f'<g class="neon">{neon.paths()}</g>', "skyU"))

# ---------------------------------------------------------------- animated bits on top
# code typing on the laptop
toks = ["#ff79c6", "#8be9fd", "#50fa7b", "#f1fa8c", "#bd93f9", "#c8cee0"]
lines, ends = [], []
indent = 0
for i in range(10):
    y = 65 + 2 * i
    x = 216 + indent * 3
    parts = []
    for _ in range(random.randint(2, 4)):
        w = random.randint(2, 6)
        if x + w > 240:
            break
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="1" fill="{random.choice(toks)}"/>')
        x += w + 1
    lines.append(f'<g class="ln{i}">{"".join(parts)}</g>')
    ends.append((x, y))
    indent = max(0, min(3, indent + random.choice([-1, 0, 1, 1])))
DUR = 12
for i in range(10):
    a = 4 + i * 8
    css.append(f".ln{i}{{animation:ln{i} {DUR}s steps(1) infinite}}"
               f"@keyframes ln{i}{{0%,{a - 0.1}%{{opacity:0}}{a}%,93%{{opacity:1}}94%,100%{{opacity:0}}}}")
cur = ["0%{transform:translate(216px,65px)}"] + [f"{4 + i * 8}%{{transform:translate({x}px,{y}px)}}" for i, (x, y) in enumerate(ends)]
cur.append("94%{transform:translate(216px,65px)}")
css.append(f".cur{{animation:cur {DUR}s step-end infinite}}@keyframes cur{{{''.join(cur)}}}"
           ".curb{animation:blink 1s steps(1) infinite}")
anim.append(("".join(lines) + '<g class="cur"><rect class="curb" x="0" y="0" width="2" height="1" fill="#e6edf7"/></g>', "topU"))

# typing hand
anim.append(('<g class="hand"><rect x="85" y="87" width="4" height="2" fill="#e2a886"/>'
             '<rect x="84" y="88" width="1" height="1" fill="#e2a886"/><rect x="88" y="88" width="1" height="1" fill="#b97c62"/></g>', "top"))
# steam from the mug
for k in range(3):
    anim.append((f'<rect class="steam s{k}" x="{141 + k * 2}" y="82" width="1" height="2" fill="#cfd6e6"/>', "top"))
# cat breathing and tail
anim.append(('<rect class="breath" x="259" y="89" width="8" height="1" fill="#141019"/>', "top"))
anim.append(('<g class="tailA"><rect x="252" y="96" width="2" height="1" fill="#141019"/></g>'
             '<g class="tailB"><rect x="252" y="95" width="1" height="1" fill="#141019"/><rect x="253" y="96" width="1" height="1" fill="#141019"/></g>', "top"))
# warm lamp glow that breathes
glow = Grid()
for y in range(52, 118):
    for x in range(170, 246):
        if math.dist((x, y), (207, 86)) < 30:
            glow.px(x, y, "#ffcf87")
anim.append((f'<g class="glow">{glow.paths(" fill-opacity=\"0.09\"")}</g>', "top"))

css.append("""
.blink{animation:blink 1.6s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.neon{animation:neon 6s steps(1) infinite}
@keyframes neon{0%,40%{opacity:1}41%{opacity:.25}42%{opacity:1}44%{opacity:.3}45%,100%{opacity:1}}
.flash{opacity:0;animation:flash 14s linear infinite}
@keyframes flash{0%,70%{opacity:0}70.5%{opacity:.32}71.5%{opacity:0}72.5%{opacity:.22}74%,100%{opacity:0}}
.bulb0{animation:tw 2.4s ease-in-out infinite alternate}
.bulb1{animation:tw 2.4s ease-in-out -1.2s infinite alternate}
@keyframes tw{from{opacity:1}to{opacity:.35}}
.hand{animation:type .32s steps(1) infinite}
@keyframes type{50%{transform:translate(1px,-1px)}}
.steam{opacity:0;animation:steam 3s linear infinite}
.s1{animation-delay:1s}.s2{animation-delay:2s}
@keyframes steam{0%{opacity:0;transform:translate(0,0)}20%{opacity:.7}100%{opacity:0;transform:translate(1px,-7px)}}
.breath{animation:breath 3.2s steps(1) infinite}
@keyframes breath{50%{opacity:0}}
.tailA{animation:tailA 5s steps(1) infinite}.tailB{animation:tailB 5s steps(1) infinite}
@keyframes tailA{0%,80%{opacity:1}81%,90%{opacity:0}91%,100%{opacity:1}}
@keyframes tailB{0%,80%{opacity:0}81%,90%{opacity:1}91%,100%{opacity:0}}
.glow{animation:glow 4s ease-in-out infinite alternate}
@keyframes glow{from{opacity:.6}to{opacity:1}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.flash,.steam{opacity:0}}
""")

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * 3}" height="{H * 3}" '
    f'shape-rendering="crispEdges" role="img" aria-label="Pixel-art banner: Adam coding on a laptop at night while it rains outside">'
    f'<title>Hi, I\'m Adam</title>'
    f'<defs><clipPath id="glass"><rect x="{GX0}" y="{GY0}" width="{GX1 - GX0 + 1}" height="{GH}"/></clipPath></defs>'
    f'<style>{"".join(css)}</style>'
    + back.paths()
    + f'<g {MIRROR}>' + "".join(s for s, layer in anim if layer == "sky") + "</g>"
    + "".join(s for s, layer in anim if layer == "skyU")
    + front.paths()
    + f'<g {MIRROR}>' + "".join(s for s, layer in anim if layer == "top") + "</g>"
    + "".join(s for s, layer in anim if layer == "topU")
    + "</svg>"
)
out = Path(__file__).resolve().parent.parent / "assets" / "banner.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(svg)
print(f"wrote {out} ({len(svg) // 1024} KB)")
