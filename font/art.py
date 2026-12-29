"""The drawings. A shape is a list of contours; a contour alternates on-curve and off-curve points.
A picture is a list of (shape, colour) layers, drawn from back to front. A placed shape (Placed) is stored
in the font once and pointed at from everywhere it is used, which keeps the file small."""
from math import cos, sin, pi, hypot, sqrt

PAL = {k: v for k, v in (l.split() for l in """soil #5B3A24
soil2 #6F4930
grass #5FA544
grass2 #4A8A36
label #FFF3DC
stem #3F7F3A
leaf #4F9A42
leaf2 #77B84F
leaf3 #2F6B3C
trunk #7A5236
trunk2 #634129
crown #4C9147
crown2 #65AB52
white #FFFFFF
cream #FFF0C9
yellow #FFC93C
gold #F2A51F
orange #F47B2A
red #E23D3D
red2 #B3262F
pink #F58FB5
pink2 #DB5C92
magenta #C72F7C
lilac #B79AE6
purple #7E4FC4
purple2 #5A3399
blue #4B7FE0
blue2 #2F58B5
sky #93C5F5
brown #5A3216
black #2B1D1A
grey #9AA3AD
grey2 #7C858F
wing #DDEBFA
glow #FFE98A
ice #BFE3F2
fur #8A5A3B
fur2 #C99A6B""".splitlines())}

def fix(c):
    a = sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1] for i in range(len(c)))
    return [c[0]] + c[:0:-1] if a > 0 else c
def hole(c): c = fix(c); return [c[0]] + c[:0:-1]
def ell(x, y, rx, ry=None, rot=0):
    ry = rx if ry is None else ry; n = 8; k = 1 / cos(pi / n); out = []
    for i in range(2 * n):
        a = pi * i / n; m = 1 if i % 2 == 0 else k; u, v = rx * m * cos(a), ry * m * sin(a)
        out.append((x + u * cos(rot) - v * sin(rot), y + u * sin(rot) + v * cos(rot)))
    return fix(out)
def poly(*p): return fix([q for i, a in enumerate(p) for q in (a, ((a[0] + p[(i + 1) % len(p)][0]) / 2, (a[1] + p[(i + 1) % len(p)][1]) / 2))])
def lens(x0, y0, x1, y1, w):
    d = hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / d * w, (x1 - x0) / d * w; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return fix([(x0, y0), (mx + nx, my + ny), (x1, y1), (mx - nx, my - ny)])
def band(pts, w0, w1=None):
    w1 = w0 if w1 is None else w1; l, r = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = hypot(b[0] - a[0], b[1] - a[1]) or 1
        w = (w0 + (w1 - w0) * i / (len(pts) - 1)) / 2; nx, ny = -(b[1] - a[1]) / d * w, (b[0] - a[0]) / d * w
        l.append((x + nx, y + ny)); r.append((x - nx, y - ny))
    return poly(*l, *r[::-1])
def arc(x, y, r, a0, a1, n=12, r1=None): return [(x + (r + ((r if r1 is None else r1) - r) * i / n) * cos(a0 + (a1 - a0) * i / n), y + (r + ((r if r1 is None else r1) - r) * i / n) * sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def move(s, dx=0, dy=0, k=1, rot=0): return [fix([(dx + k * (x * cos(rot) - y * sin(rot)), dy + k * (x * sin(rot) + y * cos(rot))) for x, y in c]) for c in s]
class Placed:
    """copies of plain shapes, each with a transform (a, b, c, d, x, y): x' = ax + cy + x, y' = bx + dy + y"""
    def __init__(s, items): s.items = items
def placed(s): return s if isinstance(s, Placed) else Placed([(s, (1, 0, 0, 1, 0, 0))])
def turn(s, t):
    a, b, c, d, x, y = t
    return Placed([(q, (a * A + c * B, b * A + d * B, a * C + c * D, b * C + d * D, a * X + c * Y + x, b * X + d * Y + y)) for q, (A, B, C, D, X, Y) in placed(s).items])
def pic(p, dx=0, dy=0, k=1, rot=0, flip=False):
    f = -1 if flip else 1
    return [(turn(s, (f * k * cos(rot), f * k * sin(rot), -k * sin(rot), k * cos(rot), dx, dy)), c) for s, c in p]
def points(s): return [(a * x + c * y + X, b * x + d * y + Y) for q, (a, b, c, d, X, Y) in placed(s).items for k in q for x, y in k]
def ring(n, r0, r1, w, rot=0, sharp=False):
    out = []
    for i in range(n):
        a = rot + 2 * pi * i / n
        out.append(lens(r0 * cos(a), r0 * sin(a), r1 * cos(a), r1 * sin(a), w * 2) if sharp else ell((r0 + r1) / 2 * cos(a), (r0 + r1) / 2 * sin(a), (r1 - r0) / 2, w, a))
    return out
def many(p, spots):
    """the same small picture in several places, layer by layer"""
    return [(Placed([i for x, y, k in spots for i in turn(s, (k, 0, 0, k, x, y)).items]), col) for s, col in p]
UP = pi / 2

def floret(col, eye="yellow", r=100): return [(ring(5, 0, r, r * .42, UP), col), ([ell(0, 0, r * .28)], eye)]
def bell(col, dark): return [([poly((-60, 60), (60, 60), (95, -80), (125, -125), (50, -95), (0, -135), (-50, -95), (-125, -125), (-95, -80))], col), ([ell(0, 62, 60, 40)], dark)]
BALL = [(230 * r * cos(a), 230 * r * sin(a), .8) for r, n, o in ((1, 9, 0), (.55, 5, .3), (0, 1, 0)) for a in [o + 2 * pi * i / n for i in range(n)]]
DOME = [(x, 110 - x * x / 700, .5) for x in range(-300, 301, 100)] + [(x, 10 - x * x / 700, .5) for x in range(-250, 251, 100)]
RAYS = [band([(0, -260), (x, 60 - x * x / 700)], 16) for x in range(-300, 301, 100)]
ROSE = [([ell(170 * cos(a), 170 * sin(a), 165) for a in [UP + 2 * pi * i / 5 for i in range(5)]], "red2"), ([ell(90 * cos(a), 90 * sin(a), 150) for a in [2 * pi * i / 4 for i in range(4)]], "red"),
        ([band(arc(0, 0, 190, -2.6, .2), 26), band(arc(0, 0, 120, .3, 3.4), 24), band(arc(0, 0, 60, -2, 2), 22)], "red2")]
BLOOM = {     # one flower for each first letter, about 330 units in radius, centred on 0,0
 "a": ("aster", [(ring(18, 90, 320, 30), "purple"), (ring(18, 80, 250, 24, .17), "lilac"), ([ell(0, 0, 105)], "yellow")]),
 "b": ("bluebell", [([band([(-190, 60), (-120, 240), (60, 290), (210, 170)], 24)], "stem"), *many(bell("blue", "blue2"), [(-190, 10, 1.15), (15, 180, 1.15), (215, 80, 1.15)])]),
 "c": ("cornflower", [([c for i in range(9) for c in move([poly((0, 60), (-85, 300), (-40, 265), (0, 335), (40, 265), (85, 300))], rot=2 * pi * i / 9)], "blue"), (ring(9, 30, 170, 28, .2), "blue2"), ([ell(0, 0, 60)], "purple2")]),
 "d": ("daisy", [(ring(13, 80, 325, 52), "white"), ([ell(0, 0, 115)], "yellow"), ([ell(-20, 20, 60)], "gold")]),
 "e": ("echinacea", [([lens(0, 30, 330 * cos(a), 330 * sin(a) - 60, 90) for a in [-pi * i / 8 for i in range(9)]], "pink2"), ([ell(0, 70, 165, 130)], "orange"), ([ell(x, y, 17) for x, y in ((-90, 90), (-30, 130), (40, 130), (95, 85), (0, 70), (-50, 40), (55, 35))], "red2")]),
 "f": ("forget-me-not", many(floret("sky"), [(0, 190, 1.35), (-190, 60, 1.35), (190, 70, 1.35), (-100, -140, 1.35), (110, -140, 1.35), (0, 20, 1.3)])),
 "g": ("geranium", many(floret("red", "cream"), [(0, 210, 1.4), (-200, 110, 1.4), (200, 110, 1.4), (-130, -90, 1.4), (130, -90, 1.4), (0, 50, 1.4)])),
 "h": ("hydrangea", [([ell(0, 0, 290)], "blue"), *many(floret("lilac", "white"), BALL)]),
 "i": ("iris", [([lens(0, -40, -300, -210, 120), lens(0, -40, 300, -210, 120), lens(0, 20, 0, -330, 130)], "purple"), ([lens(0, -40, -170, 300, 120), lens(0, -40, 170, 300, 120), lens(0, -40, 0, 330, 120)], "lilac"), ([lens(0, -10, 0, -210, 45)], "yellow")]),
 "j": ("jasmine", many([(ring(5, 0, 165, 34, UP), "white"), ([ell(0, 0, 32)], "gold")], [(-140, 80, 1.1), (150, 120, 1.1), (10, -140, 1.1)])),
 "k": ("king protea", [(ring(16, 80, 330, 40, 0, True), "red2"), (ring(14, 60, 270, 38, .1, True), "pink2"), (ring(12, 30, 200, 34, .2, True), "pink"), ([ell(0, 0, 90)], "cream")]),
 "l": ("lavender", [([ell(s * (95 - 7 * i), -270 + 78 * i, 62, 46, s * .6) for i in range(9) for s in (-1, 1)], "purple"), ([ell(0, -240 + 78 * i, 48, 42) for i in range(9)], "lilac")]),
 "m": ("marigold", [([ell(225 * cos(a), 225 * sin(a), 95) for a in [2 * pi * i / 11 for i in range(11)]] + [ell(0, 0, 230)], "orange"), ([ell(135 * cos(a), 135 * sin(a), 75) for a in [.3 + 2 * pi * i / 8 for i in range(8)]] + [ell(0, 0, 140)], "gold"), ([ell(55 * cos(a), 55 * sin(a), 48) for a in [2 * pi * i / 5 for i in range(5)]], "yellow")]),
 "n": ("nasturtium", [([ell(175 * cos(a), 175 * sin(a), 150) for a in [UP + 2 * pi * i / 5 for i in range(5)]], "orange"), (ring(5, 20, 190, 26, UP, True), "red2"), ([ell(0, 0, 60)], "yellow")]),
 "o": ("orchid", [(ring(3, 0, 330, 85, UP), "pink"), ([ell(-175, 45, 165, 125, -.3), ell(175, 45, 165, 125, .3)], "pink"), ([ell(-70, -70, 65), ell(70, -70, 65), poly((-60, -60), (60, -60), (110, -210), (0, -170), (-110, -210))], "magenta"), ([ell(0, 0, 48)], "yellow")]),
 "p": ("poppy", [([ell(-150, 40, 190, 200), ell(150, 40, 190, 200)], "red2"), ([ell(0, 150, 215, 170), ell(0, -110, 225, 175)], "red"), ([ell(0, 10, 90)], "black"), (ring(10, 95, 140, 12), "black")]),
 "q": ("queen anne's lace", [(RAYS, "stem"), *many([([ell(0, 0, 90)] + ring(6, 40, 130, 45), "white"), ([ell(0, 0, 26)], "leaf2")], DOME)]),
 "r": ("rose", ROSE),
 "s": ("sunflower", [(ring(18, 110, 350, 44, 0, True), "gold"), (ring(18, 110, 325, 40, .17, True), "yellow"), ([ell(0, 0, 160)], "brown"), ([ell(95 * cos(a), 95 * sin(a), 14) for a in [2 * pi * i / 10 for i in range(10)]] + [ell(45 * cos(a), 45 * sin(a), 14) for a in [2 * pi * i / 5 for i in range(5)]], "gold")]),
 "t": ("tulip", [([lens(-60, -230, -190, 270, 150), lens(60, -230, 190, 270, 150)], "red"), ([ell(0, -80, 215, 180)], "pink2"), ([lens(0, -260, 0, 300, 230)], "pink")]),
 "u": ("ursinia", [(ring(14, 70, 325, 48), "gold"), (ring(14, 70, 200, 34), "red2"), ([ell(0, 0, 90)], "brown"), ([ell(0, 0, 45)], "yellow")]),
 "v": ("violet", [([ell(-110, 170, 135, 160, .3), ell(110, 170, 135, 160, -.3)], "purple2"), ([ell(-165, -30, 150, 115, .3), ell(165, -30, 150, 115, -.3), ell(0, -165, 150, 160)], "purple"), ([lens(0, 30, 0, -190, 60)], "cream"), ([ell(0, 10, 42)], "yellow")]),
 "w": ("windflower", [(ring(8, 30, 325, 100), "pink"), (ring(8, 30, 180, 45), "white"), ([ell(0, 0, 70)], "black"), (ring(14, 85, 130, 12), "black")]),
 "x": ("xeranthemum", [(ring(12, 40, 335, 46, 0, True), "magenta"), (ring(12, 40, 230, 38, .26, True), "pink"), ([ell(0, 0, 75)], "gold")]),
 "y": ("yarrow", [(RAYS, "stem"), *many([([ell(0, 0, 125)], "gold"), ([ell(-20, 20, 70)], "yellow")], DOME)]),
 "z": ("zinnia", [(ring(14, 130, 325, 62), "magenta"), (ring(11, 70, 230, 55, .2), "pink2"), (ring(8, 20, 140, 42), "pink"), ([ell(0, 0, 55)], "yellow")]),
}


# the same flower in other colours, chosen by the second letter: its own colours, then three sets of stand-ins
ALT = {c: [dict(zip(own.split(), alt.split())) for alt in alts] for c, (own, *alts) in {
 "a": ("purple lilac", "pink2 pink", "blue sky", "magenta pink"), "b": ("blue blue2", "lilac purple", "pink pink2", "sky blue"),
 "c": ("blue blue2 purple2", "pink2 magenta red2", "white sky blue2", "purple purple2 black"), "d": ("white", "pink", "sky", "cream"),
 "e": ("pink2", "yellow", "white", "lilac"), "f": ("sky yellow", "pink yellow", "white gold", "blue white"), "g": ("red cream", "pink2 white", "white pink2", "orange cream"),
 "h": ("blue lilac white", "pink2 pink cream", "purple2 purple lilac", "sky white blue"), "i": ("purple lilac", "blue2 sky", "gold yellow", "magenta pink"),
 "j": ("white", "yellow", "pink", "lilac"), "k": ("red2 pink2 pink", "purple2 purple lilac", "orange gold yellow", "magenta pink white"),
 "l": ("purple lilac", "blue sky", "pink2 pink", "purple2 purple"), "m": ("orange gold yellow", "red2 red orange", "gold yellow cream", "red orange yellow"),
 "n": ("orange red2", "yellow orange", "red black", "pink red2"), "o": ("pink magenta", "white pink2", "lilac purple", "yellow red"),
 "p": ("red2 red", "orange gold", "pink2 pink", "purple2 purple"), "q": ("white", "cream", "pink", "sky"), "r": ("red2 red", "pink2 pink", "gold yellow", "magenta pink2"),
 "s": ("gold yellow", "orange gold", "red2 orange", "yellow cream"), "t": ("red pink2 pink", "orange gold yellow", "purple2 purple lilac", "red2 red2 red"),
 "u": ("gold red2", "orange purple2", "white purple", "yellow orange"), "v": ("purple2 purple", "blue2 blue", "gold yellow", "magenta pink2"),
 "w": ("pink white", "white lilac", "red cream", "blue white"), "x": ("magenta pink", "purple lilac", "gold cream", "red2 orange"),
 "y": ("gold yellow", "pink2 pink", "white cream", "red2 red"), "z": ("magenta pink2 pink", "red2 red orange", "orange gold yellow", "purple2 purple lilac")}.items()}
def flower(c, shade):
    p = BLOOM[c][1] if c in BLOOM else []
    return p if not shade or not p else [(s, ALT[c][shade - 1].get(k, k)) for s, k in p]

ADV, SOIL = 217, -440                     # width of a letter, bottom of the soil
TREE, MAX = 9, 14
HEIGHT = {1: 250, 2: 480, 3: 880, 4: 1080, 5: 1290, 6: 1480, 7: 1660, 8: 1830}
SIZE = {1: .42, 2: .55, 3: .8, 4: .92, 5: 1, 6: 1.08, 7: 1.16, 8: 1.22}
WET = 1.32                                # how much taller a flower stands after rain
mid = lambda n: n * ADV / 2
def stalk(n, t, wet=0):
    """a point on the stem, t from 0 (soil) to 1 (flower), measured from the start of the word"""
    return mid(n) + (1 if n % 2 else -1) * (30 + 10 * n) * sin(pi * t), HEIGHT[n] * t * (WET if wet else 1)
def crown(n, wet=0):
    """middle of a tree's crown, its radius, and the height of the trunk"""
    k = n - TREE; q = 1.1 if wet else 1; h, r = (1000 + 75 * k) * q, (770 + 48 * k) * q
    return mid(n), h + .72 * r, r, h
def bloom_at(n, wet=0):
    """middle and radius of whatever is at the top of the plant"""
    if n >= TREE: return crown(n, wet)[:3]
    return *stalk(n, 1, wet), 330 * SIZE[n]

def blades(x, h, n): return [lens(x + 26 * i, -20, x + 26 * i + i * 34, h * (1 - .16 * abs(i)), 26) for i in range(-n, n + 1)]
LOBES = [(-.55, -.12, .55), (.55, -.12, .55), (-.3, .42, .55), (.34, .4, .55), (0, 0, .7)]
def plant(c, shade, n, wet):
    """stem and flower, drawn from the first letter"""
    top = flower(c, shade)
    if n >= TREE:
        x, y, r, h = crown(n, wet); w = 110 + 9 * (n - TREE)
        out = [([poly((x - w, -30), (x - w * .55, h * .5), (x - w * .6, y), (x + w * .6, y), (x + w * .55, h * .5), (x + w, -30)), band([(x, h * .7), (x - r * .55, y)], w * .7, 40), band([(x, h * .6), (x + r * .55, y)], w * .7, 40)], "trunk")]
        out += [([ell(x + a * r, y + b * r, q * r) for a, b, q in LOBES], "crown"), ([ell(x + a * r - .08 * r, y + b * r + .1 * r, q * r * .62) for a, b, q in LOBES[:4]], "crown2")]
        spots = [(x + a * r, y + b * r, .42) for a, b in ((-.72, -.2), (-.42, .55), (.05, .12), (.5, .6), (.78, -.1), (-.2, -.4), (.36, -.36)) + (((-.85, .15), (.05, .78), (.2, -.02)) if wet else ())]
        return out + many(top, spots)
    x, y = stalk(n, 1, wet); out = [([band([stalk(n, t / 10, wet) for t in range(-1 if n > 2 else 0, 11)], 46, 30)], "stem")]
    if n <= 2: out.append((blades(mid(n), (330 + 90 * n) * (1.2 if wet else 1), 2 + n), "leaf2"))
    else: out.append(([lens(x0 := stalk(n, 0)[0], 0, x0 - 210, 300, 75), lens(x0, 0, x0 + 230, 260, 75)], "leaf3"))
    return out + pic(top, x, y, SIZE[n] * (1.06 if wet else 1))

TWIG = [band([(0, 0), (120, 40), (200, 130)], 22)]
SHAPES = {     # what a letter adds to the stem, growing to the right from 0,0; "*" takes the letter's colour
 "lance": [([lens(0, 0, 330, 150, 85)], "*")],
 "round": [([band([(0, 0), (110, 60)], 22), ell(205, 105, 125, 88, .45)], "*")],
 "heart": [([band([(0, 0), (110, 50)], 22), ell(170, 135, 78, 100, .5), ell(215, 50, 100, 78, .3), poly((110, 40), (150, 190), (345, 150), (240, 0))], "*")],
 "fern": [([band([(0, 0), (170, 90), (350, 130)], 20)] + [lens(70 * i, 36 * i, 70 * i + 40, 36 * i + s * 120, 32) for i in range(1, 5) for s in (-1, 1)], "*")],
 "curl": [([band([(0, 0), (120, 30), (200, 100)] + arc(190, 170, 70, -1.2, 4.2, 14, 22), 26, 18)], "*")],
 "trefoil": [([band([(0, 0), (150, 70)], 22), ell(150, 165, 72), ell(240, 65, 72), ell(130, 60, 60)], "*")],
 "twin": [([lens(0, 0, 150, 260, 80), lens(0, 0, 280, 40, 80)], "*")],
 "willow": [([band([(0, 0), (130, 90), (250, 40), (300, -110)], 26, 10), lens(130, 80, 90, -70, 36), lens(215, 62, 190, -110, 36), lens(280, -30, 290, -200, 36)], "*")],
 "bud": [(TWIG, "stem"), ([lens(170, 90, 250, 290, 100)], "*"), ([lens(170, 90, 215, 190, 80)], "leaf")],
 "berry": [([band([(0, 0), (130, 60), (230, 70)], 20), band([(110, 50), (170, 150)], 18)], "stem"), ([ell(250, 65, 56), ell(178, 175, 50)], "*"), ([ell(235, 82, 15), ell(165, 190, 13)], "white")],
 "blossom": [(TWIG, "stem"), (move(ring(5, 0, 120, 50, UP), 210, 160), "*"), ([ell(210, 160, 34)], "orange")],
 "cup": [([band([(0, 0), (130, 110), (230, 90)], 20)], "stem"), ([poly((190, 100), (270, 100), (310, -20), (275, 10), (230, -40), (185, 10), (150, -20))], "*")],
 "catkin": [([band([(0, 0), (130, 100), (210, 90)], 20)], "stem"), ([ell(215 + 5 * i, 70 - 48 * i, 48 - 6 * i, 36) for i in range(5)], "*")]}
PART = {k: v.split() for k, v in zip("abcdefghijklmnopqrstuvwxyz", """bud pink,lance leaf,heart leaf2,fern leaf3,blossom white,trefoil leaf,twin leaf3,curl leaf2,berry red,catkin gold,willow leaf2,twin leaf2,cup lilac,
round leaf,bud yellow,heart leaf3,catkin pink2,lance leaf2,willow leaf3,round leaf2,berry blue,cup orange,trefoil leaf2,curl leaf3,blossom yellow,fern leaf2""".replace("\n", "").split(","))}
BEEPIC = [([ell(-45, 75, 75, 42, .7), ell(40, 80, 75, 42, -.5 + pi)], "wing"), ([ell(0, 0, 105, 68)], "yellow"), ([band([(-25, 66), (-25, -66)], 28), band([(38, 60), (38, -60)], 26), ell(-92, 5, 42, 46)], "black")]
TRAIL = [([ell(150 + 62 * i, 34 * sin(i * 1.1), 11) for i in range(6)], "grey2")]
def part(c, i, n, wet):
    """what the letter at place i of an n-letter word adds, measured from the start of the word"""
    bx, by, br = bloom_at(n, wet)
    if c == "'": return pic(BEEPIC + TRAIL, bx + br * .8 + 60, by + br * .75, 1.05)
    shape, colour = PART[c]; p = [(s, colour if k == "*" else k) for s, k in SHAPES[shape]]
    if n >= TREE:
        a, d = i * 2.4, .8 * br * sqrt(i / n); x, y = bx + d * cos(a), by + d * sin(a)
        return pic(p, x, y, .95, .3 if cos(a) > 0 else -.3, cos(a) < 0)
    side = 1 if i % 2 else -1
    if n == 2: x, y, q = mid(n), 60, .6
    else: (x, y), q = stalk(n, .2 + (.12 + .055 * n) * (i - 1) / max(1, n - 2), wet), .6 + .05 * n - .03 * i
    return pic(p, x, y, q, 0, side < 0)

# ---------------------------------------------------------------- animals and small things
LADYBIRD = [([ell(100, 60, 48)], "black"), ([poly(*arc(0, 0, 125, 0, pi))], "red"), ([band([(0, 0), (12, 123)], 14), ell(-45, 50, 20), ell(50, 65, 18), ell(-20, 97, 15)], "black"), ([ell(116, 72, 9)], "white")]
BUTTERFLY = [([ell(-130, 90, 150, 110, -.6), ell(130, 90, 150, 110, .6)], "orange"), ([ell(-95, -90, 105, 85, .5), ell(95, -90, 105, 85, -.5)], "gold"), ([ell(-150, 105, 50, 36, -.6), ell(150, 105, 50, 36, .6)], "cream"), ([ell(0, 0, 24, 150), band([(0, 130), (-70, 250)], 14), band([(0, 130), (70, 250)], 14)], "black")]
SNAIL = [([band([(-210, 35), (200, 35)], 90, 80), ell(225, 110, 62, 95), band([(240, 180), (285, 290)], 16), band([(205, 180), (200, 300)], 16)], "gold"), ([ell(0, 190, 175)], "pink2"), ([band(arc(0, 190, 120, 0, 9.5, 30, 15), 30, 18)], "magenta"), ([ell(285, 292, 18), ell(200, 302, 18), ell(245, 120, 13)], "black")]
def bug(b, spot, wet):
    """a bug after a word: drawn from the end of that word"""
    if spot == "free": return {"ladybird": pic(LADYBIRD, 100, 45), "butterfly": pic(BUTTERFLY, 110, 1500, 1.1), "snail": pic(SNAIL, 60, 0)}[b]
    if spot == "cat": return {"ladybird": pic(LADYBIRD, 52, 668, .8, .1), "butterfly": pic(BUTTERFLY, 110, 960, .95, -.25), "snail": pic(SNAIL, 260, 0, .85, 0, True)}[b]
    n = spot; x, y, r = bloom_at(n, wet); x -= n * ADV
    if n >= TREE:
        if b == "snail": return pic(SNAIL, x + 75 + 6 * (n - TREE), 480, .8, UP)
        return pic(LADYBIRD, x + .72 * r, y + .42 * r, 1.15, -.75) if b == "ladybird" else pic(BUTTERFLY, x + .3 * r, y + 1.04 * r, 1.15, -.2)
    if b == "snail": return pic(SNAIL, stalk(n, .5, wet)[0] - n * ADV + 18, max(130, stalk(n, .42, wet)[1]), .34 + .05 * n, UP) if n > 2 else pic(SNAIL, 60, 0, .8)
    if b == "ladybird": return pic(LADYBIRD, x + .5 * r, y + .62 * r, .55 + .07 * n, -.65)
    return pic(BUTTERFLY, x + .15 * r, y + r + 40, .6 + .06 * n, -.25)

def bird(col, dark, beak, wings=True):
    p = [([ell(0, 0, 200, 105, .12), ell(185, 85, 92), poly((-150, 30), (-370, 60), (-340, -10), (-380, -70), (-140, -50))], col), ([poly((262, 110), (355, 72), (262, 45))], beak), ([ell(212, 105, 17)], "black")]
    if wings: return [([lens(-20, 40, -190, 330, 95)], dark)] + p + [([lens(40, 30, -80, 380, 110)], dark)]
    return [([band([(-10, -80), (-10, -190)], 16), band([(60, -80), (60, -190)], 16)], "gold")] + p + [([lens(110, 30, -200, -10, 90)], dark)]
OWL = [([ell(0, 260, 190, 260), poly((-150, 400), (-165, 600), (-30, 500)), poly((150, 400), (165, 600), (30, 500))], "fur"), ([ell(0, 190, 115, 170)], "fur2"), ([ell(-72, 390, 72), ell(72, 390, 72)], "white"), ([ell(-66, 388, 36), ell(66, 388, 36)], "black"), ([poly((-26, 350), (26, 350), (0, 290)), ell(-70, 8, 45, 24), ell(70, 8, 45, 24)], "orange")]
BAT = [([ell(0, 0, 70, 95), poly((-55, 60), (-60, 150), (-5, 90)), poly((55, 60), (60, 150), (5, 90)), poly((-40, 50), (-190, 150), (-360, 60), (-290, 30), (-250, -50), (-180, 0), (-130, -80), (-40, -30)), poly((40, 50), (190, 150), (360, 60), (290, 30), (250, -50), (180, 0), (130, -80), (40, -30))], "purple"), ([ell(-24, 38, 13), ell(24, 38, 13)], "glow")]
COATS = (("blue", "blue2", "orange"), ("red", "red2", "orange"), ("gold", "orange", "red"))
def comma(b, crowd, spot, wet):
    """one bird, a pair or a flock (crowd 0, 1, 2), flying or sitting where the word before allows"""
    coat = lambda i: COATS[(b + i) % 3]
    if spot == "free":
        if crowd == 0: spots = [(40, (2720, 2960, 2520, 2700)[3 if b == "night" else b], 1.05)]
        elif crowd == 1: spots = [(-190, 2640, .92), (260, 2860, .92)]
        else: spots = [(420, 2860, .74), (110, 3010, .66), (90, 2700, .66), (-220, 3130, .58), (-250, 2560, .58)]
        out = []
        for i, (x, y, k) in enumerate(spots): out += pic(BAT, x, y, k * 1.05) if b == "night" else pic(bird(*coat(i if crowd == 1 else 0)), x, y, k)
        return out
    if spot == "roof": seats, x, y, r = ((0, 0), (430, -340), (-430, -340)), -540, 1445, 0
    else: cx, cy, r = bloom_at(spot, wet); x, y = cx + .3 * r - spot * ADV, cy + .93 * r; seats = ((0, 0), (-.62 * r, .02 * r), (.42 * r, -.3 * r))
    out = []
    for i, (dx, dy) in list(enumerate(seats[:crowd + 1]))[::-1]: out += pic(OWL, x + dx, y + dy, .85) if b == "night" else pic(bird(*coat(i), wings=False), x + dx, y + dy + 170, 1 if i == 0 else .9, 0, i == 2)
    return out
def toad(d, x=ADV / 2):
    h, w = 190 + 38 * d, 130 + 14 * d
    cap = [(x - w, h)] + [(x + w * cos(a), h + w * .85 * sin(a)) for a in [pi - pi * i / 14 for i in range(1, 14)]] + [(x + w, h)]
    return [([poly((x - 45, -20), (x - 34, h + 10), (x + 34, h + 10), (x + 45, -20))], "cream"), ([poly(*cap)], "red" if d % 2 else "orange"), ([ell(x - w * .45, h + w * .3, w * .15), ell(x + w * .1, h + w * .55, w * .17), ell(x + w * .55, h + w * .22, w * .13)], "white")]
LITTLE = {
 "fence": [([band([(-190, 190), (400, 190)], 60), band([(-190, 420), (400, 420)], 60)], "cream"), ([poly((x - 60, -20), (x - 60, 520), (x, 600), (x + 60, 520), (x + 60, -20)) for x in (-90, 108, 306)], "white")],
 "pebbles": [([ell(30, 40, 120, 85)], "grey"), ([ell(180, 25, 90, 62)], "grey2")]}
PUDDLE = [([ell(108, 48, 150, 34)], "blue"), ([ell(80, 54, 70, 12)], "sky")]

# ---------------------------------------------------------------- weather, one letter's width at a time
def star(x, y, r): return poly(*[(x + q * cos(a), y + q * sin(a)) for i in range(10) for q, a in [(r if i % 2 == 0 else r * .42, UP + pi * i / 5)]])
def flake(x, y, r): return [band([(x - r * cos(a), y - r * sin(a)), (x + r * cos(a), y + r * sin(a))], r * .3) for a in (UP, UP + pi / 3, UP - pi / 3)]
def sky(rain, night, snow, v):
    out, x = [], 25 + v * 41
    if night: out += [([star(x, (3180, 2860, 3020, 2700, 3260)[v], (62, 34, 48, 40, 30)[v])], "gold")] + ([([ell(x, 420 + 130 * v, 46)], "glow"), ([ell(x, 420 + 130 * v, 20)], "gold")] if v in (1, 3) else [])
    if rain: out.append(([lens(x + 20, y + 150, x - 20, y, 18) for y in ((2450, 1050), (1750, 2900), (2150, 700), (1400, 2650), (1900, 3000))[v]], "blue"))
    if snow: out.append(([c for y, r in (((2500, 52), (1000, 40)), ((1650, 46), (2950, 36)), ((2150, 40), (600, 48)), ((1300, 52), (2750, 42)), ((1850, 38), (3050, 50)))[v] for c in flake(x, y, r)], "white"))
    return out
def ground(w, seed, snowy=0):
    b = [lens(x, 10, x + ((seed * 7 + x) % 5 - 2) * 14, 85 + (seed * 13 + x * 3) % 50, 15) for x in range(20, int(w), 52)]
    out = [([poly((-14, SOIL), (-14, 0), (w + 14, 0), (w + 14, SOIL))], "soil"), ([poly((-14, SOIL), (-14, SOIL + 26), (w + 14, SOIL + 26), (w + 14, SOIL))], "soil2"), ([poly((-14, -45), (-14, 30), (w + 14, 30), (w + 14, -45))] + b, "grass")]
    return out + [([poly((-14, -30), (-14, 62), (w + 14, 62), (w + 14, -30)), ell(w / 2, 58, w * .42, 28 + seed % 3 * 9)], "white")] if snowy else out

# ---------------------------------------------------------------- picture words, standing on 0,0
def cloud(x, y, k): return [ell(x + a * k, y + b * k, r * k) for a, b, r in ((-260, 0, 170), (-70, 110, 220), (170, 60, 200), (330, -20, 140), (30, -40, 200))]
def box(x0, y0, x1, y1): return poly((x0, y0), (x0, y1), (x1, y1), (x1, y0))
HIGH = 2650
SUN = [(ring(14, 400, 590, 34, 0, True), "gold"), ([ell(0, 0, 360)], "yellow")]
CRESCENT = [([[(0, 380), (-420, 330), (-380, -20), (-330, -400), (60, -370), (210, -350), (300, -200), (-60, -210), (-110, 60), (-130, 270)]], "cream")]
def bow(r): return [([band(arc(0, 0, r - 85 * i, 0, pi, 26), 90)], c) for i, c in enumerate(("red", "orange", "yellow", "leaf2", "blue", "purple"))]
def brolly(x, y, k=1, col="red", dark="red2"):
    top = [(x + 430 * k * cos(a), y + 330 * k * sin(a)) for a in [pi * i / 14 for i in range(15)]]
    return [([band([(x, y + 340 * k), (x, y - 560 * k)] + arc(x - 45 * k, y - 560 * k, 45 * k, 0, -pi, 6), 26 * k)], "brown"), ([poly(*top)], col), ([lens(x - 150 * k, y - 10, x, y + 335 * k, 40 * k), lens(x + 150 * k, y - 10, x, y + 335 * k, 40 * k), band([(x, y + 320 * k), (x, y + 390 * k)], 26 * k)], dark)]
CATFACE = [([ell(100, 500, 90, 60)], "cream"), ([ell(20, 590, 24, 32), ell(165, 590, 24, 32), ell(98, 530, 22, 15)], "black")]
CATHEAD = [([ell(90, 560, 200, 175), poly((-80, 620), (-70, 850), (60, 720)), poly((120, 720), (250, 850), (260, 620))], "orange")] + CATFACE
CATBODY = [([band([(-180, 60), (-400, 90), (-440, 300), (-350, 420)], 80, 60), ell(-30, 250, 230, 270)], "orange"), ([ell(30, 200, 115, 150)], "cream")]
def scarf(x, y, w, col="blue"): return [([band([(x - w, y + 20), (x, y - 25), (x + w, y + 20)], 85), band([(x + w * .5, y), (x + w * .7, y - 230)], 80)], col), ([band([(x + w * .55, y - 150), (x + w * .8, y - 165)], 26)], "white")]
def zz(x, y): return [([band([(x + a, y + b + s), (x + a + s, y + b + s), (x + a, y + b), (x + a + s, y + b)], 20) for a, b, s in ((0, 0, 90), (130, 170, 120), (300, 370, 150))], "lilac")]
CAT = {"": CATBODY + CATHEAD, "umbrella": CATBODY + CATHEAD + [([band([(60, 330), (330, 420)], 85, 75)], "orange")] + brolly(340, 1010, 1.15),
 "scarf": CATBODY + scarf(70, 410, 190) + CATHEAD, "asleep": [([ell(0, 190, 400, 215), ell(270, 190, 185, 160), poly((130, 270), (140, 460), (260, 330)), poly((300, 330), (420, 440), (430, 250))], "orange"), ([band([(-330, 90), (-100, 45), (150, 60)], 80, 60)], "gold"), ([band([(190, 200), (225, 180), (260, 200)], 14), band([(310, 200), (345, 180), (380, 200)], 14), ell(286, 150, 18, 13)], "black")] + zz(380, 470),
 "play": CATBODY + pic(CATHEAD, -40, 10, 1, .08) + [([band([(130, 300), (270, 350), (345, 470), (365, 600)], 105, 90), ell(368, 612, 54)], "orange")]}
CAT["chase"] = CAT["play"] + pic(BUTTERFLY, 430, 960, .95, -.25)
DOGHEAD = [([ell(120, 590, 205, 180), ell(270, 530, 120, 85)], "fur2"), ([ell(-60, 590, 75, 185, -.25), ell(200, 730, 60, 40)], "fur"), ([ell(365, 560, 38, 30), ell(170, 630, 25, 32), band([(290, 470), (350, 485)], 14)], "black")]
DOGBODY = [([band([(-200, 90), (-370, 250), (-390, 430)], 70, 45), ell(-30, 250, 235, 280), band([(130, 330), (150, 20)], 100)], "fur2"), ([ell(-120, 330, 100, 120)], "fur")]
DOG = {"": DOGBODY + DOGHEAD, "umbrella": DOGBODY + DOGHEAD + brolly(120, 1090, 1.2, "blue", "blue2"), "scarf": DOGBODY + scarf(80, 425, 200, "red") + DOGHEAD,
 "asleep": [([ell(-40, 170, 390, 190), ell(300, 130, 180, 125), ell(420, 95, 95, 65)], "fur2"), ([ell(-180, 230, 130, 95), ell(200, 170, 65, 130, .3)], "fur"), ([ell(500, 115, 30, 24), band([(300, 175), (335, 155), (370, 175)], 14)], "black")] + zz(420, 420)}
def house(night, snow):
    pane = "glow" if night else "sky"
    p = [([box(180, 1000, 310, 1450)], "red2"), ([ell(245, 1560, 60), ell(300, 1680, 78), ell(390, 1810, 95)], "white" if not snow else "grey"), ([box(-460, -20, 460, 850)], "cream"), ([poly((-580, 800), (0, 1380), (580, 800))], "red"), ([box(-110, -20, 110, 470)], "trunk"), ([box(-370, 480, -180, 690), box(180, 480, 370, 690)], pane), ([band([(-275, 480), (-275, 690)], 16), band([(275, 480), (275, 690)], 16)], "trunk"), ([ell(65, 230, 20)], "yellow")]
    return p + [([poly((-600, 790), (0, 1410), (600, 790), (520, 800), (380, 960), (290, 950), (190, 1100), (90, 1130), (0, 1220), (-110, 1100), (-210, 1090), (-300, 950), (-400, 940), (-510, 800)), ell(245, 1450, 85, 35)], "white")] if snow else p
def pine(snow):
    tiers = [((-520, 330), (0, 1150), (520, 330)), ((-430, 800), (0, 1560), (430, 800)), ((-330, 1260), (0, 1950), (330, 1260))]
    p = [([box(-75, -20, 75, 400)], "trunk"), ([poly(*t) for t in tiers], "leaf3"), ([poly((t[0][0] * .55, t[0][1] + 60), (t[1][0] - 40, t[1][1] - 60), (-20, t[0][1] + 60)) for t in tiers], "crown")]
    if snow: return p + [([poly((-w, y - w * 1.45), (0, y + 30), (w, y - w * 1.45), (w * .45, y - w * 1.2), (0, y - w * 1.55), (-w * .45, y - w * 1.2)) for y, w in ((1950, 200), (1560, 215), (1150, 225))], "white"), ([star(0, 2030, 130)], "yellow")]
    return p
WATER = [([ell(0, 60, 640, 105)], "blue"), ([ell(-60, 75, 470, 60)], "sky")]
REEDS = [([band([(-540, 20), (-560, 620)], 24), band([(-470, 20), (-450, 480)], 24), band([(560, 20), (590, 540)], 24)], "stem"), ([ell(-560, 640, 42, 120), ell(-450, 500, 38, 105), ell(590, 560, 40, 112)], "brown")]
LILY = [([ell(200, 75, 170, 42)], "leaf2"), ([lens(230, 90, 150, 220, 40), lens(230, 90, 230, 250, 50), lens(230, 90, 310, 220, 40)], "pink")]
DUCK = [([ell(0, 190, 290, 160), poly((-230, 200), (-390, 370), (-160, 330))], "yellow"), ([ell(230, 450, 145)], "yellow"), ([ell(-20, 215, 170, 85, .15)], "gold"), ([poly((350, 480), (500, 430), (350, 390))], "orange"), ([ell(270, 490, 22)], "black")]
FISH = [([ell(0, 0, 270, 135), poly((-220, 0), (-430, 150), (-370, 0), (-430, -150)), lens(-60, 100, 60, 230, 60)], "orange"), ([band([(60, 120), (85, 0), (60, -120)], 40), band([(-70, 125), (-50, 0), (-70, -125)], 36)], "white"), ([ell(180, 35, 24)], "black")]
MAN = [([ell(0, 280, 330, 310), ell(0, 790, 235)], "white")]
TOPHAT = [([box(-200, 985, 200, 1040), box(-130, 1030, 130, 1270)], "black"), ([box(-130, 1040, 130, 1095)], "red")]
PICTURES = {
 "sun": {"": pic(SUN, 0, HIGH), "rainbow": pic(bow(1500), 0, 900) + pic(SUN, 0, HIGH, .9)},
 "moon": {"": pic(CRESCENT, 0, HIGH) + [([star(190, HIGH + 220, 75), star(330, HIGH - 30, 52), star(90, HIGH + 30, 45)], "yellow")]},
 "night": {"": [([ell(0, HIGH, 390)], "cream"), ([ell(-130, HIGH + 120, 80), ell(120, HIGH - 60, 105), ell(-90, HIGH - 180, 55), ell(150, HIGH + 190, 42)], "fur2")]},
 "star": {"": [([star(0, HIGH, 380)], "gold"), ([star(0, HIGH, 230)], "yellow")]},
 "cloud": {"": [(cloud(0, HIGH, 1.25), "white"), ([ell(-120, HIGH - 90, 260, 70), ell(170, HIGH - 90, 220, 60)], "wing")]},
 "rain": {"": [([lens(a, 2350 - b, a - 60, 2160 - b, 26) for a, b in ((-250, 0), (-90, 160), (60, 20), (220, 170), (340, 10), (-180, 420), (10, 450), (180, 500), (300, 380), (-300, 760), (-80, 800), (120, 880), (290, 720))], "blue"), (cloud(0, HIGH + 50, 1.15), "grey")]},
 "snow": {"": [([c for a, b in ((-250, 0), (-60, 190), (120, 20), (290, 210), (-170, 480), (60, 560), (260, 520), (-280, 850), (0, 950), (200, 900)) for c in flake(a, 2230 - b, 62)], "white"), (cloud(0, HIGH + 50, 1.15), "wing")]},
 "rainbow": {"": pic(bow(1350), 0, 0) + [(cloud(-1080, 160, .75) + cloud(1080, 160, .75), "white")]},
 "umbrella": {"": brolly(0, 1000, 1.7)},
 "kite": {"": [([band([(-330, 0), (-200, 500), (-260, 1000), (-60, 1500), (60, 1900)], 14)], "grey2"), ([poly((60, 1850), (-230, 2330), (60, 2700), (350, 2330))], "red"), ([poly((60, 1850), (60, 2700), (350, 2330)), poly((-150, 1400), (-60, 1500), (-160, 1570)), poly((40, 1470), (-60, 1500), (10, 1590))], "yellow")]},
 "cat": CAT, "dog": DOG,
 "bird": {"": [([box(-28, -20, 28, 900)], "trunk"), ([box(-210, 880, 210, 1300)], "sky"), ([poly((-290, 1270), (0, 1570), (290, 1270))], "red2"), ([ell(0, 1110, 80)], "brown"), ([band([(0, 990), (0, 940)], 24)], "trunk")] + pic(bird("blue", "blue2", "orange", False), -10, 1715, .9)},
 "owl": {"": [([box(-60, -20, 60, 700), band([(-330, 700), (330, 700)], 90)], "trunk")] + pic(OWL, 0, 730, 1.15)},
 "duck": {"": WATER + pic(DUCK, 0, 30)}, "pond": {"": WATER + REEDS + LILY + pic(DUCK, -180, 70, .7), "ice": [([ell(0, 60, 640, 105)], "white"), ([ell(-30, 70, 540, 75)], "ice"), ([band([(-300, 60), (-80, 95), (60, 60)], 12), band([(120, 90), (330, 55)], 12)], "white")] + REEDS},
 "frog": {"": [([ell(0, 60, 470, 75)], "leaf3"), ([ell(-190, 160, 130, 90, .5), ell(190, 160, 130, 90, -.5), ell(0, 230, 230, 190), ell(-110, 430, 82), ell(110, 430, 82)], "leaf2"), ([ell(0, 180, 140, 110)], "cream"), ([ell(-110, 440, 50), ell(110, 440, 50)], "white"), ([ell(-105, 440, 26), ell(105, 440, 26), band(arc(0, 380, 130, pi + .5, 2 * pi - .5, 8), 16)], "black")]},
 "fish": {"": WATER + pic(FISH, 0, 640, 1, .55) + [([lens(-230, 130, -330, 330, 30), lens(-150, 130, -160, 380, 30), lens(-70, 130, 30, 310, 30)], "sky")]},
 "rabbit": {"": [([ell(-230, 160, 85)], "white"), ([ell(-20, 220, 235, 230), ell(150, 520, 165, 150), ell(90, 790, 52, 190, .12), ell(200, 790, 52, 190, -.12), ell(130, 45, 120, 50)], "grey"), ([ell(90, 790, 24, 130, .12), ell(200, 790, 24, 130, -.12), ell(295, 510, 24, 18)], "pink"), ([ell(200, 560, 22, 28)], "black")]},
 "hedgehog": {"": [([lens(-40, 120, -40 + 470 * cos(a), 120 + 440 * sin(a), 80) for a in [.35 + 2.6 * i / 13 for i in range(14)]] + [ell(-40, 170, 330, 230)], "fur"), ([ell(230, 130, 190, 125), poly((300, 210), (490, 110), (300, 50)), ell(-150, 15, 60, 32), ell(130, 15, 60, 32)], "fur2"), ([ell(485, 115, 34), ell(290, 175, 22)], "black")]},
 "bee": {"": pic(BEEPIC, 0, 1250, 2.1) + [([ell(290 + 85 * i, 1250 + 150 * sin(i * .9), 18) for i in range(7)], "grey2")]},
 "ladybird": {"": [([band([(-60 - 70 * s, 200), (-60 - 110 * s, -10)], 26) for s in (-2, 0, 2)], "black")] + pic(LADYBIRD, -40, 40, 2.6)},
 "butterfly": {"": pic(BUTTERFLY, 0, 1350, 2.3, .15)}, "snail": {"": pic(SNAIL, 0, 0, 1.6)},
 "mushroom": {"": pic(toad(9, 0), -60, 0, 1.6) + pic(toad(4, 0), 430, 0, 1.2)},
 "tree": {"": pic(pine(0), 0, 0, 1.25), "snow": pic(pine(1), 0, 0, 1.25)},
 "house": {"": house(0, 0), "night": house(1, 0), "snow": house(0, 1), "nightsnow": house(1, 1)},
 "snowman": {"": [([band([(-250, 420), (-560, 640)], 32), band([(250, 420), (560, 640)], 32)], "brown")] + MAN + scarf(0, 590, 200, "red") + TOPHAT + [([ell(-80, 850, 26), ell(80, 850, 26), ell(0, 400, 28), ell(0, 260, 28)], "black"), ([poly((0, 800), (0, 740), (190, 750))], "orange")],
  "melted": [([ell(0, 45, 640, 85)], "sky"), ([ell(0, 90, 380, 130)], "white"), ([band([(-420, 60), (-250, 360)], 32), band([(400, 60), (330, 330)], 32)], "brown"), ([poly((-60, 150), (-60, 90), (130, 110))], "orange")] + pic(TOPHAT, 150, -790, 1, .12)},
 "flock": {"": [l for i, (x, y, k) in enumerate(((560, 2700, .85), (250, 2900, .75), (200, 2480, .75), (-120, 3060, .66), (-150, 2300, .66), (-480, 3190, .58), (-500, 2130, .58))) for l in pic(bird(*COATS[0]), x, y, k)]},
 "tent": {"": [([poly((-620, -20), (0, 1020), (620, -20))], "orange"), ([poly((-230, -20), (0, 760), (230, -20))], "brown"), ([poly((-230, -20), (0, 760), (-330, -20)), poly((230, -20), (0, 760), (330, -20))], "gold"), ([poly((0, 1010), (0, 1230), (200, 1140))], "red"), ([band([(0, 1000), (0, 1240)], 20)], "brown")]},
}

# ---------------------------------------------------------------- company: pairs, groups and friends
def together(p, seats): return [l for x, y, k, f in seats for l in pic(p, x, y, k, 0, f)]
HEART = [([ell(-48, 40, 62, 60, .5), ell(48, 40, 62, 60, -.5), poly((-100, 20), (100, 20), (0, -110))], "red")]
def coat(who, **new):
    """the same animal in other colours; the butterfly it chases keeps its own"""
    out = {m: [(s, new.get(c, c)) for s, c in p] for m, p in who.items() if m != "chase"}
    if "play" in out: out["chase"] = out["play"] + pic(BUTTERFLY, 430, 960, .95, -.25)
    return out
def pals(who, other, small, d, k):
    """two of the same animal side by side, looking at each other, and three with a little one in front"""
    out = {}
    for crowd, seats in ((2, ((-d, 0, k, False), (d, 0, k, True))), (3, ((-1.35 * d, 0, k, False), (1.35 * d, 0, k, True), (0, 0, .62 * k, False)))):
        q = 1 if crowd == 2 else 1.3; top = 1000 * k
        each = (who, other, small)
        def all_(m, seats=seats): return [l for w, s in zip(each, seats) for l in together(w[m][:-1] if m == "asleep" else w[m], (s,))]
        sit = all_(""); near = tuple((x * .8, y, z, f) for x, y, z, f in seats)
        out[crowd] = {"": sit + pic(HEART, 0, top + 130, .9), "umbrella": sit + brolly(0, top + 330 * q, 1.75 * q), "scarf": all_("scarf"), "asleep": all_("asleep", near) + zz(d * .9, 480 * k)}
        if "play" in who:
            last = (seats[1][0], 0, k, False)
            for m in ("play", "chase"): out[crowd][m] = together(who[""], seats[:1]) + together(other[m], (last,)) + (together(small[""], seats[2:]) if crowd == 3 else [])
    return out
CAT2, KITTEN = coat(CAT, orange="grey", gold="grey2", cream="white"), coat(CAT, orange="gold", gold="orange")
DOG2, PUPPY = coat(DOG, fur2="cream", fur="fur2"), coat(DOG, fur2="fur", fur="brown")
for who, each, d, k in (("cat", (CAT, CAT2, KITTEN), 300, .9), ("dog", (DOG, DOG2, PUPPY), 400, .82)):
    for crowd, p in pals(*each, d, k).items(): PICTURES[who + str(crowd)] = p
def seated(who, seat, mood, flip):
    """a cat or dog that has moved towards a friend one short word away; the one on the right brings what they share"""
    gap = int(seat[1:]); half = (3 + gap) * ADV / 2; x = -half + 560 if flip else half - 560
    p = pic(who["asleep"][:-1] if mood == "asleep" else who["" if mood == "umbrella" else mood], x, 0, .95, 0, flip)
    if not flip: return p
    return p + {"umbrella": brolly(-half + 60, 1330, 2.2), "asleep": zz(x + 60, 480), "": pic(HEART, x - 40, 1010, .8)}.get(mood, [])
for who, left, right in (("cat", CAT, CAT2), ("dog", DOG, DOG2)):
    for gap in (5, 7):
        for side in "LR":
            for mood in ("", "umbrella", "asleep", "scarf"): PICTURES[who][side + str(gap) + mood] = seated(right if side == "R" else left, side + str(gap), mood, side == "R")
def several(name, *crowds):
    for n, seats in zip((2, 3), crowds): PICTURES[name + str(n)] = {m: together(p, seats) for m, p in PICTURES[name].items()}
def row(d, k, y=0, baby=.62): return ((-d, 0, k, False), (d, y, k, True)), ((-1.4 * d, y, k, False), (1.4 * d, y, k, True), (0, 0, baby * k, False))
for name, d, k in (("owl", 330, .85), ("frog", 420, .8), ("rabbit", 270, .85), ("hedgehog", 400, .72), ("ladybird", 330, .75), ("snail", 330, .8), ("snowman", 480, .8), ("mushroom", 470, .75)): several(name, *row(d, k))
several("house", ((-560, 0, .85, False), (560, 0, .72, False)), ((-880, 0, .8, False), (880, 0, .72, False), (0, 0, .92, False)))
several("tree", ((-330, 0, .95, False), (380, 0, .72, False)), ((-600, 0, .8, False), (620, 0, .7, False), (0, 0, 1, False)))
several("butterfly", ((-300, 200, .72, False), (330, -150, .6, True)), ((-480, 250, .62, False), (90, 520, .52, True), (420, -150, .66, True)))
several("bee", ((-330, 180, .7, False), (260, -200, .7, False)), ((-480, 300, .6, False), (60, 560, .52, False), (30, -120, .6, False), (480, 220, .52, False), (-420, -250, .5, False)))
several("star", ((-330, 220, .78, False), (300, 700, .55, False)), ((-520, 150, .7, False), (60, 900, .52, False), (480, 420, .6, False)))
several("cloud", ((-420, 500, .8, False), (430, 1050, .62, True)), ((-720, 420, .78, False), (60, 1100, .62, True), (780, 620, .7, True)))
several("kite", ((-280, 0, .95, False), (300, 0, 1.08, True)), ((-520, 0, .85, False), (0, 0, 1.08, True), (520, 0, .95, True)))
POND = PICTURES["duck"][""]
DUCKLINGS = lambda *xs: together(DUCK, [(x, 40, .42, False) for x in xs])
PICTURES["duck2"] = {"": pic(WATER, 0, 0, 1.15) + pic(DUCK, -240, 60, .85) + pic(DUCK, 300, 30, .8, 0, True)}
PICTURES["duck3"] = {"": pic(WATER, 0, 0, 1.5) + pic(DUCK, 480, 40, 1) + DUCKLINGS(0, -290, -580)}
SONG = bird("red", "red2", "orange", False)
PICTURES["bird2"] = {"": PICTURES["bird"][""][:5] + pic(bird("blue", "blue2", "orange", False), -170, 1700, .8) + pic(SONG, 180, 1700, .8, 0, True) + pic(HEART, 0, 2010, .7)}
PICTURES["bird3"] = {"": PICTURES["bird"][""] + [l for x, y, k in ((620, 2700, .8), (330, 2880, .7), (290, 2500, .7), (0, 3030, .62), (-40, 2320, .62)) for l in pic(bird("red", "red2", "orange"), x, y, k)]}
