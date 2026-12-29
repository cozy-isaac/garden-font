"""Grow random writing through HarfBuzz and compare every glyph with a plain Python version of the garden.
The word lists come from garden.py; the logic here is separate.
usage: python3 check.py Garden.ttf 4000"""
import pickle, random, re, sys, unicodedata
import uharfbuzz as hb
from garden import WORDS, WEATHER, SHADE, MANY, RAIN, NIGHT, SNOW, PLAY
names = pickle.load(open("glyphs.pkl", "rb")); font = hb.Font(hb.Face(hb.Blob.from_file_path(sys.argv[1]))); N = int(sys.argv[2])
def grown(t):
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(font, b)
    g = [names[i.codepoint] for i in b.glyph_infos]
    return [k[:2] if k[0] == "SKY" else k for k in g], sum(p.x_advance for p in b.glyph_positions)
WORD = re.compile(r"(?:[^\W\d_]|['’])+")
BUGS = {".": "ladybird", "…": "ladybird", "!": "butterfly", "?": "snail"}
plain = lambda c: "'" if c in "'’" else unicodedata.normalize("NFD", c)[0].lower()
def mood(pic, sky, nextchar):
    pic = pic.rstrip("23")
    if pic == "cat": return "umbrella" if sky & RAIN else "asleep" if sky & NIGHT else "play" if nextchar in BUGS else "chase" if sky & PLAY else "scarf" if sky & SNOW else ""
    if pic == "dog": return "umbrella" if sky & RAIN else "asleep" if sky & NIGHT else "scarf" if sky & SNOW else ""
    if pic == "house": return ("night" if sky & NIGHT else "") + ("snow" if sky & SNOW else "")
    return {"sun": (RAIN, "rainbow"), "pond": (SNOW, "ice"), "tree": (SNOW, "snow"), "snowman": (RAIN, "melted")}.get(pic, (0, ""))[1] if sky & {"sun": RAIN, "pond": SNOW, "tree": SNOW, "snowman": RAIN}.get(pic, 0) else ""
def expected(t):
    words = [(m.start(), "".join(map(plain, m.group()))) for m in WORD.finditer(t)]; sky = 0
    for _, w in words: sky |= WEATHER.get(WORDS.get(w, "").rstrip("23"), 0)
    wet, piece, ends, seat = int(bool(sky & RAIN)), {}, {}, {}
    # friends pair up from the end of the text backwards
    pets = [(at, w) for at, w in words if w in ("cat", "dog")]; flat = "".join(map(plain, t))
    for (at, w), before in reversed(list(zip(pets, [(-1, "")] + pets))):
        after = next((a for a, _ in pets if a > at), None)
        for s, mid in (("L5", " and "), ("L7", " and a ")):
            if at not in seat and after and flat[at + 3:after] == mid and seat.get(after) == "R" + s[1]: seat[at] = s
        for s, mid in (("R5", " and "), ("R7", " and a ")):
            if at not in seat and before[0] >= 0 and flat[before[0] + 3:at] == mid: seat[at] = s
    starts = dict((a + len(w), w) for a, w in words)
    def many(at): return t[at - 1:at] == " " and (starts.get(at - 1) in MANY or bool(re.search(r"[3-9]$|[0-9][0-9]$", t[:at - 1])))
    playing = set()
    for at, w in words:
        n, pic = len(w), WORDS.get(w); ends[at + n] = (n, pic)
        for i, c in enumerate(w):
            if pic:
                look = mood(pic, sky, t[at + n:at + n + 1] or "-")
                if at in seat: look = seat[at] + mood(pic, sky & ~PLAY, "-")
                if i == 0 and look == "play": playing.add(at + n)
                piece[at + i] = ("Q", pic) if i else ("SP", pic[:-1] + "3" if pic[-1] == "2" and many(at) else pic, n, look)
            elif i == 0: piece[at] = ("F", c, SHADE.get(w[1], 0) if n > 1 else 0, min(n, 14), wet)
            else: piece[at + i] = ("L", c, i, min(n, 14), wet) if i < 14 else ("NIL",)
    for i, c in enumerate(t):
        if i in piece: continue
        n, pic = ends.get(i, (99, None))
        if c in BUGS: piece[i] = ("BUG", BUGS[c], *(("cat", 0) if i in playing else (n, wet) if n <= 14 and not pic else ("free", 0)))
        elif c == ",":
            b = "night" if sky & NIGHT else SHADE.get(plain(t[i - 1]), 0) % 3 if i in ends else 0
            piece[i] = ("BIRD", b, min(2, t[:i].count(",")), *(("roof", 0) if pic == "house" else (n, wet) if 9 <= n <= 14 and not pic else ("free", 0)))
        elif c in "-–—": piece[i] = ("small", "fence")
        elif c in ":;": piece[i] = ("small", "pebbles")
        elif c in "0123456789": piece[i] = ("TOAD", int(c))
        else: piece[i] = ("PUDDLE",) if c == " " and wet else ("NIL",)
    return [g for i, c in enumerate(t) for g in (("SKY", sky), piece[i], ("lab", c, int(bool(sky & SNOW))))]
R = random.Random(4); az = "abcdefghijklmnopqrstuvwxyz"; bad = letters = 0; seen = set()
def word():
    r = R.random()
    if r < .12: w = R.choice(["cat", "dog"]) + R.choice([" and ", " and a ", " And ", ", and "]) + R.choice(["cat", "dog", "dog and cat", "cat and a dog.", "kitten"])
    elif r < .24: w = R.choice(MANY + ["2", "3", "7", "10", "31", "two"]) + R.choice([" ", " ", " ", "  "]) + R.choice([x for x in sorted(WORDS) if WORDS[x][-1] == "2"]) + R.choice(["", ".", ",", "!"])
    elif r < .5: w = R.choice(sorted(WORDS)) + R.choice(["", "", "", "", "", "s", "'s", "k"])
    elif r < .56: w = R.choice(["don’t", "'tis", "it's", "o'", "''", "café", "Élan", "naïve", "ñandú"])
    else: w = "".join(R.choice(az) for _ in range(R.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 14, 15, 16, 19])))
    return R.choice([w, w, w.capitalize(), w.upper()])
for k in range(N):
    t = "".join(word() + R.choice([" ", " ", " ", ", ", ". ", "! ", "? ", "-", " - ", ": ", "; ", ",", ".", "7 ", "42", "…", "(", '" ', "  ", "?! "]) for _ in range(R.randint(1, 9)))
    if R.random() < .5: t = t.rstrip()
    g, width = grown(t); e = expected(t); letters += len(t); seen.update(e)
    if g != e or width != 217 * len(t):
        bad += 1
        if bad < 4: print(repr(t), "\n font", [x for x, y in zip(g, e) if x != y][:4], "\n want", [y for x, y in zip(g, e) if x != y][:4], len(g), len(e), width)
print("texts", N, "characters", letters, "mismatched", bad, "kinds of picture seen", sum(k[0] in ("SP", "BUG", "BIRD") for k in seen), "of", sum(k[0] in ("SP", "BUG", "BIRD") for k in set(names.values()))); sys.exit(bad > 0)
