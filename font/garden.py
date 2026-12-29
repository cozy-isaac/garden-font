"""A garden as OpenType GSUB rules.

Every character first splits in three: a piece of sky, a working glyph (its part of the picture) and a
label (the small letter in the soil). The working glyphs learn where they stand: one pass runs right to
left and counts the letters still to come, one runs left to right and counts the letters before. The first
letter becomes a stem and a flower, the others become leaves, buds and berries. Weather words change the
sky above them, and the change spreads along the row for the plants and animals to react to.
"""
import unicodedata
from otlib import *

MAX = 14                                  # letters that shape a plant; longer words just keep their label
TREE = 9                                  # words this long grow into trees
AZ = "abcdefghijklmnopqrstuvwxyz"
BEE = "'"                                 # an apostrophe inside a word is a bee beside the plant
LET = AZ + BEE
SHADE = {c: i % 4 for i, c in enumerate("aeiourlnstchdmpgbykwfvjxqz")}     # second letter -> colour of the flower
RAIN, NIGHT, SNOW, PLAY = 1, 2, 4, 8                                       # what the sky can hold; PLAY: a bug is about
WORDS = {w: p for p, ws in {
    "sun": "sun", "moon": "moon", "star": "star", "cloud": "cloud", "rain": "rain", "snow": "snow", "night": "night",
    "rainbow": "rainbow", "umbrella": "umbrella", "kite": "kite", "cat": "cat kitten", "dog": "dog puppy", "bird": "bird",
    "owl": "owl", "duck": "duck", "frog": "frog", "fish": "fish", "rabbit": "rabbit bunny", "hedgehog": "hedgehog",
    "bee": "bee", "ladybird": "ladybird ladybug bug", "butterfly": "butterfly", "snail": "snail",
    "mushroom": "mushroom", "tree": "tree", "pond": "pond", "house": "home house", "snowman": "snowman", "tent": "tent", "flock": "flock",
    # a plural is a pair: the picture's name with a 2. After a number above two it becomes a group, with a 3
    "cat2": "cats kittens", "dog2": "dogs puppies", "bird2": "birds", "star2": "stars", "cloud2": "clouds", "kite2": "kites", "owl2": "owls", "duck2": "ducks",
    "frog2": "frogs", "rabbit2": "rabbits bunnies", "hedgehog2": "hedgehogs", "bee2": "bees", "ladybird2": "ladybirds ladybugs bugs", "butterfly2": "butterflies",
    "snail2": "snails", "mushroom2": "mushrooms", "tree2": "trees", "house2": "houses homes", "snowman2": "snowmen"}.items() for w in ws.split()}
MANY = "three four five six seven eight nine ten many several".split()
base = lambda p: p.rstrip("23")
FRIENDS = ("cat", "dog")                  # "cat and dog" or "a cat and a dog" sit together: gap in letters between the words
GAPS = {5: "and", 7: "and a"}
SEATS = [s + str(g) for g in GAPS for s in "LR"]
WEATHER = {"rain": RAIN, "night": NIGHT, "snow": SNOW, "bee": PLAY, "ladybird": PLAY, "butterfly": PLAY, "snail": PLAY}
# how a picture changes with the sky: (needs all of these, the change), first match wins
MOODS = {"cat": [(RAIN, "umbrella"), (NIGHT, "asleep"), (PLAY, "chase"), (SNOW, "scarf")], "dog": [(RAIN, "umbrella"), (NIGHT, "asleep"), (SNOW, "scarf")],
         "house": [(NIGHT | SNOW, "nightsnow"), (NIGHT, "night"), (SNOW, "snow")], "sun": [(RAIN, "rainbow")], "pond": [(SNOW, "ice")],
         "tree": [(SNOW, "snow")], "snowman": [(RAIN, "melted")]}

alloc(".notdef")
def fold(ch):
    """the plain letter behind an accented or capital one, or None"""
    if ch in "'\u2019": return BEE
    d = unicodedata.normalize("NFD", ch)[0].lower()
    return d if d in AZ else None
CHARS = [chr(c) for c in [*range(32, 127), *range(0xA1, 0xAD), *range(0xAE, 0x180), 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026]]
CHR = {c: alloc("chr", c) for c in CHARS}
LAB = {(c, s): alloc("lab", c, s) for s in (0, 1) for c in CHARS}         # 1: under snow
SKY = fam("SKY", range(16), range(5), range(3))                           # what it holds, one of five scatterings, commas before it
C = fam("C", LET)                                                         # a letter that knows nothing yet
J = fam("J", LET, range(MAX))                                             # ... knows how many letters follow it
F = fam("F", LET, range(4), range(1, MAX + 1), (0, 1))                    # first letter: stem and flower; 1: rained on
L = {(c, i, n, w): alloc("L", c, i, n, w) for w in (0, 1) for n in range(2, MAX + 1) for i in range(1, n) for c in LET}
SIZES = sorted({(p, len(w)) for w, p in WORDS.items()})
SIZES += [(p[:-1] + "3", n) for p, n in SIZES if p.endswith("2")]
moods = lambda p, n: ["", *dict.fromkeys(m for _, m in MOODS.get(base(p), [])), *(["play"] if base(p) == "cat" else [])]
seated = lambda p: [m for _, m in MOODS[p] if m != "chase"]
SP = {(p, n, m): alloc("SP", p, n, m) for p, n in SIZES for m in moods(p, n) + ([s + m for s in SEATS for m in ["", *seated(p)]] if p in FRIENDS and n == 3 else [])}
Q = {p: alloc("Q", p) for p in dict.fromkeys(WORDS.values())}             # the other letters of a picture word
NIL, PUDDLE = alloc("NIL"), alloc("PUDDLE")
BUGS = ("ladybird", "butterfly", "snail")
SPOTS = [("free", 0), ("cat", 0), *((n, w) for w in (0, 1) for n in range(1, MAX + 1))]
BUG = {(b, *s): alloc("BUG", b, *s) for b in BUGS for s in SPOTS}         # on the ground, by a cat, or on a plant
BIRD = {(b, q, *s): alloc("BIRD", b, q, *s) for q in range(3) for b in (0, 1, 2, "night") for s in [("free", 0), ("roof", 0), *((n, w) for w in (0, 1) for n in range(TREE, MAX + 1))]}
SMALL = {c: alloc("small", c) for c in ("fence", "pebbles")}
TOAD = fam("TOAD", range(10))
V = lambda f: set(f.values())

def program():
    small = {".": BUG["ladybird", "free", 0], "\u2026": BUG["ladybird", "free", 0], "!": BUG["butterfly", "free", 0], "?": BUG["snail", "free", 0], ",": BIRD[0, 0, "free", 0],
             **dict.fromkeys("-\u2013\u2014", SMALL["fence"]), **dict.fromkeys(":;", SMALL["pebbles"]), **{str(d): TOAD[d,] for d in range(10)}}
    multiple({CHR[ch]: [SKY[0, i * 3 % 5, 0], C[fold(ch),] if fold(ch) else small.get(ch, NIL), LAB[ch, 0]] for i, ch in enumerate(CHARS)})
    lab, sky = V(LAB), V(SKY)
    has = lambda *bits: {g for (m, r, q), g in SKY.items() if all(m & b == b for b in bits)}
    # letters still to come, right to left
    J_ = lambda *js: {J[c, j] for c in LET for j in js}
    top = MAX - 1
    rev([Rule({C[c,]: J[c, j] for c in LET}, ahead=[lab, sky, J_(j - 1, *([top] if j == top else []))]) for j in range(top, 0, -1)] +
        [Rule({C[c,]: J[c, 0] for c in LET})], free=False)
    # letters before, left to right; both counts together give the length of the word
    anyj = [(c, j) for c in LET for j in range(MAX)]
    at = lambda i: {g for k, g in F.items() if k[3] == 0} if i == 0 else {g for (c, h, n, w), g in L.items() if h == i and w == 0}
    rules = [Rule({J[k]: Q[p] for k in anyj}, back=[sky, lab, {Q[p]} | {SP[p, n, ""] for q, n in SIZES if q == p}]) for p in Q]
    rules.append(Rule({J[k]: NIL for k in anyj}, back=[sky, lab, at(top)]))
    # NIL is also what a space draws, so only a NIL sitting on a letter carries on
    rules.append(Rule({J[k]: NIL for k in anyj}, back=[sky, {LAB[ch, 0] for ch in CHARS if fold(ch)}, {NIL}]))
    for i in range(1, MAX):
        rules.append(Rule({J[c, j]: L[c, i, min(MAX, i + j + 1), 0] for c, j in anyj}, back=[sky, lab, at(i - 1)]))
    for w, p in WORDS.items():
        ahead = []
        for i, c in enumerate(w[1:], 1): ahead += [lab, sky, {J[c, len(w) - 1 - i]}]
        rules.append(Rule({J[w[0], len(w) - 1]: SP[p, len(w), ""]}, ahead=ahead))
    for s in range(1, 4):
        rules.append(Rule({J[c, j]: F[c, s, j + 1, 0] for c, j in anyj if j}, ahead=[lab, sky, {J[c, j] for c, j in anyj if SHADE.get(c) == s}]))
    rules.append(Rule({J[c, j]: F[c, 0, j + 1, 0] for c, j in anyj}))
    fwd(rules)
    # "three cats": a number before a plural makes a group of it
    gap = [sky, {LAB[" ", 0]}, {NIL}, sky, lab]
    def spelled(w):
        """the working glyphs of a word, from its last letter back to its first, with what stands between them"""
        n = len(w); g = [{F[w[0], SHADE[w[1]] if n > 1 else 0, n, 0]}] + [{L[c, i, n, 0]} for i, c in enumerate(w) if i]; out = []
        for x in g[::-1]: out += [x, sky, lab]
        return out[:-2]
    more = {SP[p, n, ""]: SP[p[:-1] + "3", n, ""] for p, n in SIZES if p.endswith("2")}
    rev([Rule(more, back=gap + spelled(w)) for w in MANY] + [Rule(more, back=gap + [{TOAD[d,] for d in range(3, 10)}]), Rule(more, back=gap + [V(TOAD), sky, lab, V(TOAD)])], free=False)
    # "cat and dog": two friends move together. R looks back at its friend, L looks ahead for an R
    sp, friends = {LAB[" ", 0]}, {SP[p, 3, ""] for p in FRIENDS}
    rs = []
    for side in "LR":
        for g, words in GAPS.items():
            seat = {SP[p, 3, ""]: SP[p, 3, side + str(g)] for p in FRIENDS}
            between = []                  # everything from one friend's space to the next one's, in reading order
            for w in words.split(): between += spelled(w)[::-1] + [lab, sky, {NIL}, sp, sky]
            if side == "L": rs.append(Rule(seat, ahead=[lab, sky, V(Q)] * 2 + [lab, sky, {NIL}, sp, sky] + between + [{SP[p, 3, "R" + str(g)] for p in FRIENDS}]))
            else: rs.append(Rule(seat, back=between[::-1] + [sky, sp, {NIL}] + [sky, lab, V(Q)] * 2 + [sky, lab, friends]))
    rev(rs, free=False)
    # weather: a word changes the sky above it, then the change runs along the row both ways
    for b in (RAIN, NIGHT, SNOW, PLAY):
        turn = {g: SKY[m | b, r, q] for (m, r, q), g in SKY.items() if not m & b}
        rev([Rule(turn, ahead=[{g for (p, n, m), g in SP.items() if WEATHER.get(base(p)) == b}]), Rule(turn, ahead=[ALL, lab, has(b)])], free=False)
        fwd([Rule(turn, back=[lab, ALL, has(b)])])
    # count the commas along the row: the first is one bird, the second a pair, the rest a flock
    count = lambda q: {g: SKY[m, r, q] for (m, r, k), g in SKY.items() if k == 0}
    upto = lambda q: {g for (m, r, k), g in SKY.items() if k == q}
    fwd([Rule(count(2), back=[lab, V(BIRD), upto(1) | upto(2)]), Rule(count(1), back=[lab, V(BIRD), upto(0)]), Rule(count(2), back=[lab, ALL, upto(2)]), Rule(count(1), back=[lab, ALL, upto(1)])])
    # bugs sit on the plant they follow; a bird only lands on a tree or a roof
    ends = lambda n: {g for (c, s, k, w), g in F.items() if k == 1 and w == 0} if n == 1 else {L[c, n - 1, n, 0] for c in LET}
    rev([Rule({BUG[b, "free", 0]: BUG[b, n, 0] for b in BUGS}, back=[sky, lab, ends(n)]) for n in range(1, MAX + 1)], free=False)
    rev([Rule({BIRD[0, 0, "free", 0]: BIRD["night", 0, "free", 0]}, back=[has(NIGHT)])] +
        [Rule({BIRD[0, 0, "free", 0]: BIRD[b, 0, "free", 0]}, back=[sky, {LAB[ch, 0] for ch in CHARS if fold(ch) and SHADE.get(fold(ch), 0) % 3 == b}]) for b in (1, 2)], free=False)
    rev([Rule({BIRD[b, 0, "free", 0]: BIRD[b, q, "free", 0] for b in (0, 1, 2, "night")}, back=[upto(q)]) for q in (1, 2)], free=False)
    free = lambda s: {g: BIRD[(b, q, *s)] for (b, q, k, w), g in BIRD.items() if k == "free"}
    rev([Rule(free((n, 0)), back=[sky, lab, ends(n)]) for n in range(TREE, MAX + 1)] + [Rule(free(("roof", 0)), back=[sky, lab, {Q["house"]}])], free=False)
    # rain makes everything on the plants taller, and leaves puddles in the gaps
    rev([Rule({g: f[(*k[:-1], 1)] for f in (F, L, BUG, BIRD) for k, g in f.items() if k[-1] == 0 and (*k[:-1], 1) in f}, back=[has(RAIN)]),
         Rule({NIL: PUDDLE}, back=[has(RAIN)], ahead=[{LAB[" ", 0]}])], free=False)
    # animals and houses mind the weather too
    loose = {BUG[b, "free", 0] for b in BUGS}
    for p, changes in MOODS.items():
        ns = [k for k in SIZES if base(k[0]) == p]
        rs = [Rule({SP[(*k, s)]: SP[(*k, s + m)] for k in ns for s in ["", *SEATS] if (*k, s) in SP and (*k, s + m) in SP}, back=[has(need)]) for need, m in changes]
        if p == "cat":        # a bug right after the cat is one to play with
            rs[2:2] = [Rule({SP[(*k, "")]: SP[(*k, "play")]}, ahead=[lab, sky, V(Q)] * (k[1] - 1) + [lab, sky, loose]) for k in ns]
        rev(rs, free=False)
    rev([Rule({BUG[b, "free", 0]: BUG[b, "cat", 0] for b in BUGS}, back=[sky, lab, V(Q)] * (n - 1) + [sky, lab, {g for (p, k, m), g in SP.items() if base(p) == "cat" and k == n and m == "play"}])
         for n in sorted({n for p, n in SIZES if base(p) == "cat"})], free=False)
    rev([Rule({LAB[ch, 0]: LAB[ch, 1] for ch in CHARS}, back=[ALL, has(SNOW)])], free=False)
    # Browsers decide what to reuse while you type from "unsafe to break" flags; flag every neighbouring pair.
    out = set().union(*map(V, (LAB, SKY, F, L, SP, Q, BUG, BIRD, SMALL, TOAD))) | {NIL, PUDDLE}
    rev([Rule({g: g for g in out}, back=[out])], free=False)
