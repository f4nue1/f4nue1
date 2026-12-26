"""Draws the pixel art used in README.md. Run: python3 tools/build.py

Every picture is an SVG made of whole "art pixels", so it stays sharp at any size.
Change the colours in C, the text in SCREEN and STATS, or a sprite below, then run it again.
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
NAME = "FANUEAL"
SCREEN = [                       # typed on the monitor, line by line
    ("> WHOAMI", "mint"), ("CS STUDENT", "white"),
    ("> LS PROJECTS", "mint"), ("PASSMATRIC", "sand"), ("LINK SENTINEL", "peach"),
    ("FRAUD DETECTOR", "sky"),
]
STATS = [("500+", "USERS"), ("3,000+", "VISITORS"), ("8,100+", "QUESTIONS"), ("5,000+", "FLASHCARDS")]

C = dict(
    ink="#1d1433", night="#2b1d52", indigo="#432a7a", violet="#6b3fa8",
    orchid="#a24fb5", rose="#e0688f", peach="#ffa27a", sand="#ffd79a",
    white="#fff6e6", chrome="#cbc3dc", light="#ece7f5", shade="#9388b0",
    mint="#57d3a5", sky="#5db7f0",
    wall="#33235f", wall2="#3b2a6c", wood="#8a4b4f", wood2="#6b3547", wood3="#b56a5c",
    leaf="#2f9e7d", cat="#f0955f", cat2="#c96a4a",
)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

# 5-pixel-high lettering for labels
FONT = {k: v.split("/") for k, v in {
    "A": ".##./#..#/####/#..#/#..#", "B": "###./#..#/###./#..#/###.",
    "C": ".###/#.../#.../#.../.###", "D": "###./#..#/#..#/#..#/###.",
    "E": "####/#.../###./#.../####", "F": "####/#.../###./#.../#...",
    "G": ".###/#.../#.##/#..#/.###", "H": "#..#/#..#/####/#..#/#..#",
    "I": "###/.#./.#./.#./###", "J": "..##/...#/...#/#..#/.##.",
    "K": "#..#/#.#./##../#.#./#..#", "L": "#.../#.../#.../#.../####",
    "M": "#...#/##.##/#.#.#/#...#/#...#", "N": "#..#/##.#/#.##/#..#/#..#",
    "O": ".##./#..#/#..#/#..#/.##.", "P": "###./#..#/###./#.../#...",
    "Q": ".##./#..#/#..#/#.#./.#.#", "R": "###./#..#/###./#.#./#..#",
    "S": ".###/#.../.##./...#/###.", "T": "###/.#./.#./.#./.#.",
    "U": "#..#/#..#/#..#/#..#/####", "V": "#.#/#.#/#.#/#.#/.#.",
    "W": "#...#/#...#/#.#.#/##.##/#...#", "X": "#.#/#.#/.#./#.#/#.#",
    "Y": "#.#/#.#/.#./.#./.#.", "Z": "####/...#/.##./#.../####",
    "0": ".##./#..#/#..#/#..#/.##.", "1": ".#/##/.#/.#/.#",
    "2": "###./...#/.##./#.../####", "3": "###./...#/.##./...#/###.",
    "4": "#..#/#..#/####/...#/...#", "5": "####/#.../###./...#/###.", "6": ".##./#.../###./#..#/.##.",
    "7": "####/...#/..#./.#../.#..", ">": "#../.#./..#/.#./#..", ",": "../../../.#/#.",
    "/": "..#/..#/.#./#../#..", "8": ".##./#..#/.##./#..#/.##.",
    "9": ".##./#..#/.###/...#/.##.", "+": ".../.#./###/.#./...", ".": "././././#",
    ":": "./#/./#/.", "%": "#..#/..#./.##./.#../#..#", " ": "../../../../..",
}.items()}

# Big title letters, 5x7 cells; each cell becomes a 4x4 block
BIG = {k: v.split("/") for k, v in {
    "F": "#####/##.../##.../####./##.../##.../##...",
    "A": ".###./##.##/##.##/#####/##.##/##.##/##.##",
    "N": "##..##/###.##/######/##.###/##..##/##..##/##..##",
    "U": "##..##/##..##/##..##/##..##/##..##/######/######",
    "E": "#####/##.../##.../####./##.../##.../#####",
    "L": "##.../##.../##.../##.../##.../#####/#####",
}.items()}


class Grid:
    """A sparse pixel canvas that turns into compact SVG paths."""

    def __init__(self):
        self.px = {}

    def dot(self, x, y, c):
        self.px[(x, y)] = C.get(c, c)

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, c)

    def box(self, x, y, w, h, fill, edge="ink"):
        self.rect(x, y, w, h, edge)
        self.rect(x + 1, y + 1, w - 2, h - 2, fill)

    def bevel(self, x, y, w, h, fill="chrome", down=False):
        a, b = ("shade", "light") if down else ("light", "shade")
        self.rect(x, y, w, h, fill)
        self.rect(x, y, w, 1, a)
        self.rect(x, y, 1, h, a)
        self.rect(x, y + h - 1, w, 1, b)
        self.rect(x + w - 1, y, 1, h, b)

    def art(self, x, y, rows, key):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in key:
                    self.dot(x + i, y + j, key[ch])

    def text(self, x, y, s, c="ink"):
        for ch in s:
            self.art(x, y, FONT[ch], {"#": c})
            x += len(FONT[ch][0]) + 1
        return x

    def svg(self):
        by = {}
        for (x, y), c in self.px.items():
            by.setdefault(c, {}).setdefault(y, []).append(x)
        out = []
        for c, rows in by.items():
            d = []
            for y in sorted(rows):
                xs = sorted(rows[y])
                start = prev = xs[0]
                for x in xs[1:] + [None]:
                    if x is None or x != prev + 1:
                        n = prev - start + 1
                        d.append(f"M{start} {y}h{n}v1h-{n}z")
                        start = x
                    prev = x
            out.append(f'<path fill="{c}" d="{"".join(d)}"/>')
        return "".join(out)


def save(name, w, h, scale, body, title, css=""):
    style = f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if css else ""
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*scale}" height="{h*scale}" '
        f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges" role="img">'
        f"<title>{title}</title>{style}{body}</svg>\n")


# ------------------------------------------------------------------ the room
def width(t):
    return sum(len(FONT[c][0]) + 1 for c in t) - 1


def room():
    W, H, FLOOR = 280, 146, 116
    g = Grid()
    for x in range(0, W, 10):                       # striped wallpaper
        g.rect(x, 0, 10, FLOOR, "wall" if x // 10 % 2 else "wall2")
    g.rect(0, FLOOR - 5, W, 5, "indigo"); g.rect(0, FLOOR - 5, W, 1, "violet")
    g.rect(0, FLOOR, W, H - FLOOR, "wood2")         # floorboards
    for k, y in enumerate(range(FLOOR, H, 6)):
        g.rect(0, y, W, 1, "night")
        for x in range(18 + k * 23 % 50, W, 56):
            g.rect(x, y, 1, 6, "night")

    # window onto a violet dusk
    wx, wy, ww, wh = 14, 15, 62, 56
    g.box(wx - 3, wy - 3, ww + 6, wh + 6, "wood3")
    stops = ["indigo", "violet", "orchid", "rose", "peach"]
    for y in range(wh):
        t = y / wh * (len(stops) - 1)
        for x in range(ww):
            g.dot(wx + x, wy + y, stops[min(int(t + (BAYER[y % 4][x % 4] + .5) / 16), 4)])
    for y in range(-9, 10):
        for x in range(-9, 10):
            if x * x + y * y < 84:
                g.dot(wx + 45 + x, wy + 36 + y, "white" if y < 2 else "sand")
    for x in range(ww):
        a = round(44 + 4 * math.sin(x / 9 + 1)); b = round(49 + 3 * math.sin(x / 13 + 4))
        g.rect(wx + x, wy + a, 1, wh - a, "violet"); g.rect(wx + x, wy + b, 1, wh - b, "night")
    g.rect(wx + ww // 2 - 1, wy, 3, wh, "wood3"); g.rect(wx, wy + 25, ww, 3, "wood3")
    g.rect(wx + ww // 2 + 2, wy, 1, wh, "ink"); g.rect(wx, wy + 28, ww, 1, "ink")
    g.box(wx - 6, wy + wh + 2, ww + 12, 5, "wood3")

    # name sign, hung from two cords
    sw = sum(len(BIG[c][0]) for c in NAME) * 2 + (len(NAME) - 1) * 2 + 14
    sx = 141 - sw // 2
    for x in (sx + 12, sx + sw - 13):
        g.rect(x, 0, 1, 7, "shade")
    g.box(sx, 7, sw, 24, "sand"); g.rect(sx + 1, 8, sw - 2, 1, "white"); g.rect(sx + 1, 28, sw - 2, 2, "peach")
    x = sx + 7
    for ch in NAME:
        for j, row in enumerate(BIG[ch]):
            for i, c in enumerate(row):
                if c == "#":
                    g.rect(x + i * 2, 12 + j * 2, 2, 2, "ink")
        x += len(BIG[ch][0]) * 2 + 2

    # clock
    for y in range(-9, 10):
        for x in range(-9, 10):
            d = x * x + y * y
            if d < 84:
                g.dot(210 + x, 20 + y, "ink" if d > 64 else "white")
    g.rect(210, 14, 1, 7, "ink"); g.rect(210, 20, 5, 1, "rose")

    # shelves: books above, a trophy and a small cactus below
    for y in (59, 86):
        g.box(200, y, 72, 4, "wood3"); g.rect(207, y + 4, 2, 4, "ink"); g.rect(263, y + 4, 2, 4, "ink")
    x = 204
    for w, h, c in [(7, 20, "sky"), (6, 17, "sand"), (8, 22, "rose"), (6, 18, "mint"), (7, 20, "peach"), (6, 16, "orchid")]:
        g.box(x, 60 - h, w, h, c); g.rect(x + 1, 63 - h, w - 2, 1, "white"); g.rect(x + 1, 56, w - 2, 1, "ink")
        x += w - 1
    g.box(249, 50, 17, 5, "mint"); g.box(247, 54, 20, 6, "violet")
    g.art(206, 73, [".#########.", "##wyyyyyp##", "#.#yyyyp#.#", "##.#yyp#.##", ".###yyp###.", "....#p#....",
                    "....#p#....", "..#######..", "..#vvvvv#..", "..#######..", "..#vvvvv#..", "..#######..", "..#######.."],
          {"#": "ink", "w": "white", "y": "sand", "p": "peach", "v": "violet"})
    g.box(243, 70, 7, 10, "leaf"); g.box(239, 72, 5, 5, "leaf"); g.box(249, 70, 5, 5, "leaf")
    g.dot(246, 69, "rose"); g.box(241, 79, 11, 8, "peach")

    # desk
    g.rect(92, 126, 100, 3, "night")
    for x in (94, 182):
        g.box(x, 101, 7, 27, "wood")
    g.box(155, 101, 28, 18, "wood"); g.rect(156, 109, 26, 1, "ink"); g.rect(167, 105, 4, 1, "sand"); g.rect(167, 113, 4, 1, "sand")
    g.box(88, 95, 107, 7, "wood3"); g.rect(89, 96, 105, 1, "peach")

    # monitor, keyboard, mug, lamp
    mx, my, mw, mh = 98, 37, 84, 50
    g.box(mx + 36, my + mh - 1, 12, 8, "shade"); g.box(mx + 27, 92, 30, 4, "chrome")
    g.box(mx, my, mw, mh, "chrome"); g.box(mx + 3, my + 3, mw - 6, mh - 7, "ink")
    g.rect(mx + mw - 8, my + mh - 3, 3, 1, "mint")
    g.box(183, 87, 8, 9, "rose"); g.box(190, 89, 4, 5, "wall"); g.rect(184, 88, 6, 1, "white")

    # potted plant on the floor
    g.rect(48, 79, 1, 34, "leaf")
    for y in (87, 92, 98, 104, 107):
        g.rect(44, y, 10, 1, "leaf")
    for dx, dy, w, h in [(-1, -34, 3, 28), (-11, -25, 9, 5), (3, -31, 10, 5), (-9, -37, 8, 5), (2, -41, 8, 6), (-13, -16, 11, 5), (3, -19, 12, 5), (-4, -46, 7, 7)]:
        g.box(48 + dx, 121 + dy, w, h, "leaf")
        if w > 4:
            g.rect(49 + dx, 122 + dy, w - 2, 1, "mint")
    g.box(38, 112, 21, 5, "peach"); g.box(40, 116, 17, 14, "peach"); g.rect(52, 117, 4, 12, "rose")
    g.rect(36, 130, 26, 1, "night")

    # sleeping cat on a rug
    g.rect(203, 125, 68, 11, "ink"); g.rect(204, 126, 66, 9, "violet"); g.rect(207, 132, 60, 1, "orchid")
    g.art(217, 118, [
        "...........##########.......", ".#...#...##cccccccccc##.....", ".##.##.##ccccdccdccccccc#...",
        ".#c#c###ccccccdccdcccccc#...", "#cccccc#cccccdccdcccccccc#..", "#ckccck#cccccccccccccccccc#.",
        "#cccrcc#cccccccccccccccccc#.", "#cwwwwc#cccccccccccccccccc#.", ".#cccc#ccccccccccccccccccc#.",
        "..#####wwcccccccccccccccc#..", "....#wwwwwcccccccccccccc#...", ".....###################....",
    ], {"#": "ink", "c": "cat", "d": "cat2", "k": "ink", "r": "rose", "w": "white"})

    # moving parts: typed lines, cursor, steam, tail, stars
    out = ""
    for i, (t, c) in enumerate(SCREEN):
        assert width(t) <= mw - 12, t
        q = Grid(); q.text(mx + 6, my + 6 + i * 6, t, c)
        out += f'<g class="t" style="animation-delay:{.5 + i * .55:.2f}s">{q.svg()}</g>'
    q = Grid(); q.rect(mx + 8 + width(SCREEN[-1][0]), my + 6 + (len(SCREEN) - 1) * 6, 3, 5, "white")
    out += f'<g class="c">{q.svg()}</g>'
    for k, pts in enumerate([[(186, 84), (187, 83), (186, 82), (187, 81)], [(187, 84), (186, 83), (187, 82), (186, 81)]]):
        q = Grid()
        for a, b in pts:
            q.dot(a, b, "light")
        out += f'<g class="w{k}">{q.svg()}</g>'
    for k, rows in enumerate([["..###.", ".#cc#.", "#cc#..", "#c#...", "##...."], ["......", ".####.", "#cccc#", "#c###.", "##...."]]):
        q = Grid(); q.art(243, 121, rows, {"#": "ink", "c": "cat"})
        out += f'<g class="w{k}">{q.svg()}</g>'
    for k, (a, b) in enumerate([(20, 20), (29, 27), (38, 18), (52, 24), (63, 19), (70, 30), (24, 35)]):
        out += f'<path class="s" style="animation-delay:-{k * .7:.1f}s" fill="{C["white"]}" d="M{a} {b}h1v1h-1z"/>'
    css = ("@keyframes t{from{opacity:0}}.t{animation:t .01s both}"
           "@keyframes c{50%{opacity:0}}.c{animation:t .01s 3.3s both,c 1s 3.4s step-end infinite}"
           "@keyframes a{50%{opacity:0}}@keyframes z{0%{opacity:0}50%{opacity:1}}"
           ".w0{animation:a 2.4s step-end infinite}.w1{opacity:0;animation:z 2.4s step-end infinite}"
           "@keyframes s{50%{opacity:.2}}.s{animation:s 4s steps(3) infinite}")
    save("room.svg", W, H, 3, g.svg() + out, f"Pixel art room with a sign reading {NAME.title()}, a desk and monitor, a dusk window, bookshelves and a sleeping cat", css)


def stats():
    W, H = 280, 35
    g = Grid()
    g.box(0, 0, W, H, "wall")
    g.rect(1, 1, W - 2, 1, "violet")
    for i, (n, label) in enumerate(STATS):
        x = i * 70
        if i:
            g.rect(x, 6, 1, H - 12, "violet")
        big = Grid(); big.text(0, 0, n, "sand")
        x0 = x + (70 - width(n) * 2) // 2
        for (a, b), c in big.px.items():
            g.rect(x0 + a * 2, 7 + b * 2, 2, 2, c)
        g.text(x + (70 - width(label)) // 2, 23, label, "white")
    save("stats.svg", W, H, 3, g.svg(), "PassMatric: " + ", ".join(f"{n} {l.lower()}" for n, l in STATS))


# --------------------------------------------------------------- project tiles
def tile(name, title, draw):
    g = Grid()
    g.box(0, 0, 32, 32, "light")
    for y in range(1, 31):
        for x in range(1, 31):
            if ((x - 1) // 5 + (y - 1) // 5) % 2:
                g.dot(x, y, "chrome")
    draw(g)
    save(name, 32, 32, 3, g.svg(), title)


def book(g):
    g.box(4, 9, 12, 16, "white"); g.box(15, 9, 13, 16, "white")
    g.rect(4, 24, 24, 3, "ink"); g.rect(5, 25, 22, 1, "violet")
    for y in (12, 15, 18, 21):
        g.rect(7, y, 6, 1, "shade")
    g.art(18, 13, [".......#", "......##", "#....##.", "##..##..", ".####...", "..##...."], {"#": "mint"})
    g.rect(21, 5, 5, 6, "ink"); g.rect(22, 5, 3, 5, "rose")


def card(g):
    g.box(3, 8, 24, 16, "violet")
    g.rect(4, 9, 22, 1, "orchid"); g.rect(4, 12, 22, 3, "ink")
    g.rect(6, 18, 5, 3, "sand"); g.rect(13, 19, 6, 1, "light")
    for i in range(11):
        w = 1 + i // 2 * 2 if i % 2 == 0 else 2 + i // 2 * 2 - 1
        g.rect(23 - w // 2 - 1, 17 + i, w + 2, 1, "ink")
        if i: g.rect(23 - w // 2, 17 + i, w, 1, "rose")
    g.rect(16, 28, 15, 1, "ink"); g.rect(23, 20, 1, 4, "white"); g.dot(23, 26, "white")


def calendar(g):
    g.box(4, 6, 24, 22, "white"); g.rect(5, 7, 22, 5, "sky"); g.rect(4, 12, 24, 1, "ink")
    for x in (9, 21):
        g.rect(x, 4, 2, 5, "ink")
    for i in range(12):
        x, y = 6 + i % 4 * 5, 14 + i // 4 * 4
        g.rect(x, y, 4, 3, "mint" if i in (0, 5, 10) else "peach" if i in (3, 8) else "chrome")
    g.box(19, 19, 11, 11, "white"); g.rect(23, 21, 3, 7, "rose"); g.rect(21, 23, 7, 3, "rose")


def link(g):
    def ring(x, y, c, d):
        g.rect(x + 1, y, 12, 8, "ink"); g.rect(x, y + 1, 14, 6, "ink")
        g.rect(x + 1, y + 1, 12, 6, c); g.rect(x + 1, y + 6, 12, 1, d)
        g.rect(x + 3, y + 3, 8, 2, "ink")
    ring(2, 13, "mint", "sky"); ring(16, 13, "rose", "orchid")
    g.rect(13, 16, 6, 2, "ink")
    for x, y in [(15, 6), (15, 7), (15, 8), (10, 7), (11, 8), (12, 9), (20, 7), (19, 8), (18, 9),
                 (15, 24), (15, 25), (15, 26), (10, 26), (11, 25), (12, 24), (20, 26), (19, 25), (18, 24)]:
        g.dot(x, y, "ink")


def lock(g):
    g.rect(9, 5, 14, 10, "ink"); g.rect(10, 6, 12, 9, "shade"); g.rect(10, 6, 12, 1, "light")
    g.rect(12, 8, 8, 7, "ink")
    for y in range(9, 15):
        for x in range(13, 19):
            g.dot(x, y, "chrome")
    g.box(6, 14, 20, 14, "sand"); g.rect(7, 15, 18, 1, "white"); g.rect(7, 25, 18, 2, "peach")
    g.rect(14, 18, 4, 4, "ink"); g.rect(15, 21, 2, 4, "ink")


def code(g):
    g.box(3, 6, 26, 20, "night"); g.rect(4, 7, 24, 3, "violet"); g.rect(3, 10, 26, 1, "ink")
    for i, c in enumerate(["rose", "sand", "mint"]):
        g.dot(5 + i * 2, 8, c)
    for x, y, w, c in [(6, 13, 5, "rose"), (12, 13, 8, "sand"), (8, 16, 4, "sky"), (13, 16, 9, "white"),
                       (8, 19, 7, "mint"), (6, 22, 4, "rose"), (11, 22, 3, "white")]:
        g.rect(x, y, w, 1, c)
    g.rect(16, 21, 2, 3, "sand")


# ------------------------------------------------------------------- toolbox
def swatches():
    items = [("PYTHON", "sky"), ("JAVASCRIPT", "sand"), ("C/C++", "indigo"), ("SQL", "rose"),
             ("REACT", "mint"), ("NODE.JS", "peach"), ("FLASK", "white"), ("FASTAPI", "orchid"),
             ("HTML/CSS", "violet"), ("SUPABASE", "mint"), ("DOCKER", "sky"), ("GIT", "sand")]
    W, cw, ch = 280, 70, 24
    g = Grid()
    g.rect(0, 0, W, ch * 3 + 1, "ink")
    for i, (n, c) in enumerate(items):
        x, y = i % 4 * cw, i // 4 * ch
        dark = c in ("violet", "indigo")
        g.rect(x + 1, y + 1, cw - 1 - (i % 4 == 3), ch - 1, c)
        tw = sum(len(FONT[k][0]) + 1 for k in n) - 1
        g.text(x + (cw - tw) // 2, y + 10, n, "white" if dark else "ink")
    save("toolbox.svg", W, ch * 3 + 1, 3, g.svg(), "Toolbox: " + ", ".join(n for n, _ in items))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    room()
    stats()
    swatches()
    for f, t, d in [("passmatric", "Open book", book), ("fraud", "Bank card with a warning sign", card),
                    ("scheduler", "Shift calendar", calendar), ("links", "Two chain links", link),
                    ("password", "Padlock", lock), ("solutions", "Code window", code)]:
        tile(f + ".svg", t, d)
