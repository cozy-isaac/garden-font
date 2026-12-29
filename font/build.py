"""Build the font: python3 build.py Garden"""
import os, pickle, sys
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from otlib import *
from garden import *
import art
OUT = sys.argv[1] if len(sys.argv) > 1 else "Garden"
base = TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "third_party", "dejavu", "DejaVuSansMono-Bold.ttf"))
UPM, ADV, ASC, DESC, LINE = 1000, art.ADV, 3420, art.SOIL, -315
assert (art.TREE, art.MAX) == (TREE, MAX)
program()

gs, cm = base.getGlyphSet(), base.getBestCmap(); S = ADV / base["hmtx"]["a"][0]
name = lambda g: "g%05d" % g
def shape(contours):
    p = TTGlyphPen(None)
    for c in contours:
        q = [(round(x), round(y)) for x, y in c]; p.moveTo(q[0])
        for i in range(1, len(q), 2): p.qCurveTo(q[i], q[(i + 1) % len(q)])
        p.closePath()
    return p.glyph()
def letter(ch):
    p = TTGlyphPen(None)
    if ord(ch) in cm:
        r = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(r); r.replay(TransformPen(p, (S, 0, 0, S, 0, LINE)))
    return p.glyph()
COLOUR = {k: i for i, k in enumerate(art.PAL)}
glyphs, layers, pool, adv = {}, {}, {}, {}
def plain(contours):
    k = tuple(tuple((round(x), round(y)) for x, y in c) for c in contours)
    if k not in pool: pool[k] = "s%05d" % len(pool); glyphs[pool[k]] = shape(contours)
    return pool[k]
seen = {}
def layer(s):
    """a drawn shape, or a glyph that only points at drawn shapes and says where to put them"""
    if not isinstance(s, art.Placed): return plain(s)
    if any(abs(v) >= 1.99 for _, t in s.items for v in t[:4]):      # placed shapes cannot be scaled past 2
        return plain([[(a * x + c * y + X, b * x + d * y + Y) for x, y in k] for q, (a, b, c, d, X, Y) in s.items for k in q])
    parts = []
    for q, t in s.items:
        if id(q) not in seen: seen[id(q)] = (plain(q), q)
        parts.append((seen[id(q)][0], *(round(v, 4) for v in t[:4]), round(t[4]), round(t[5])))
    k = tuple(parts)
    if len(parts) == 1 and parts[0][1:] == (1, 0, 0, 1, 0, 0): return parts[0][0]
    if k not in pool:
        pool[k] = "s%05d" % len(pool); g = Glyph(); g.numberOfContours = -1; g.components = []
        for n, a, b, c, d, x, y in parts:
            m = GlyphComponent(); m.glyphName, m.x, m.y, m.flags = n, x, y, 2
            if (a, b, c, d) != (1, 0, 0, 1): m.transform = [[a, b], [c, d]]
            g.components.append(m)
        glyphs[pool[k]] = g
    return pool[k]
def paint(g, picture, text=None):
    """colour layers, plus a bare diagonal line that tells browsers how big the glyph is"""
    if not picture: return
    layers[name(g)] = [(layer(s), COLOUR[c]) for s, c in picture]
    if text is not None: layers[name(g)].append((text, COLOUR["label"]))
    pts = [q for s, _ in picture for q in art.points(s)]; xs, ys = [x for x, _ in pts], [y for _, y in pts]
    p = TTGlyphPen(None); p.moveTo((round(min(xs)), round(min(ys)))); p.lineTo((round(max(xs)), round(max(ys)))); p.closePath(); glyphs[name(g)] = p.glyph()
for i, ch in enumerate(CHARS):
    glyphs[name(CHR[ch])] = letter(ch); adv[CHR[ch]] = ADV
    for snowy in (0, 1): paint(LAB[ch, snowy], art.ground(ADV, i % 7, snowy), name(CHR[ch])); adv[LAB[ch, snowy]] = ADV
for (m, v, q), g in SKY.items(): paint(g, art.sky(m & RAIN, m & NIGHT, m & SNOW, v))
for (c, shade, n, wet), g in F.items(): paint(g, art.plant(c, shade, n, wet) if c != BEE else art.pic(art.BEEPIC, 110, 700))
# a letter's part is drawn from that letter's own place in the word, so shift it back to the start
for (c, i, n, wet), g in L.items(): paint(g, art.pic(art.part(c, i, n, wet), -i * ADV))
for (p, n, mood), g in SP.items(): paint(g, art.pic(art.PICTURES[p][mood], art.mid(n)))
for (b, spot, wet), g in BUG.items(): paint(g, art.bug(b, spot, wet))
for (b, crowd, spot, wet), g in BIRD.items(): paint(g, art.comma(b, crowd, spot, wet))
for (d,), g in TOAD.items(): paint(g, art.toad(d))
for k, g in SMALL.items(): paint(g, art.LITTLE[k])
paint(PUDDLE, art.PUDDLE)

order = [name(i) for i in range(len(G))] + sorted(k for k in glyphs if not k.startswith("g"))
empty = TTGlyphPen(None).glyph(); full = {n: glyphs.get(n, empty) for n in order}
fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap({ord(c): name(g) for c, g in CHR.items()}); fb.setupGlyf(full)
fb.setupHorizontalMetrics({n: (adv.get(i, 0), getattr(full[n], "xMin", 0) or 0) for i, n in enumerate(order)})
fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
fb.setupNameTable({"familyName": "Word Garden", "styleName": "Regular", "copyright": "Letter outlines derived from DejaVu Sans Mono (Bitstream Vera licence)."})
fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=-DESC, fsSelection=0xC0, version=4); fb.setupPost(keepGlyphNames=False)
f = fb.font
f["COLR"] = buildCOLR(layers, version=0, glyphMap=f.getReverseGlyphMap())
f["CPAL"] = buildCPAL([[tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,) for c in art.PAL.values()]])
write_tables(f, [])
print("glyphs", len(order)); assert len(order) < 65536
f.save(OUT + ".ttf"); f.flavor = "woff2"; f.save(OUT + ".woff2")
print({e: os.path.getsize(OUT + e) for e in (".ttf", ".woff2")})
pickle.dump({v: k for k, v in G.items()}, open("glyphs.pkl", "wb"))
