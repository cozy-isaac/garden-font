# A garden in a font

A font that turns writing into a garden through OpenType GSUB rules, plus the demo page in `docs/`. See README.md for the commands. This folder is its own git repo and must work without anything outside it.

## Layout
- `font/garden.py`: the rules. `font/art.py`: the drawings and colors. `font/build.py`: puts them in a font. `font/otlib.py`: the assembler, copied from Connect Four.
- `font/check.py`: a separate Python version of the garden, compared with the font on random writing.
- `docs/`: static site. `Garden.woff2` there is a build output that is committed on purpose. `preview.png` (1200×630) is the link preview and README picture: "A cat and a dog. Wonderful! My home," drawn with the font. Its address in the page's `og:image` tag must be a full URL.

## Rules for changes
- "How this works" on the page gives exact figures (steps, rules, symbols, file size). Check them again after changing the rules.
- Keep the demo page free of JavaScript.
- After changing `garden.py`, change `check.py` to match and run `make test`. There is no acceptable mismatch rate.
- Before finishing a change, type into the real page in Chrome (`tools/try_page.py`) and look at the screenshots.
- The text box starts empty, with a sentence as its placeholder.
- Keep `text-align:justify;text-justify:none` on the text box. Without it, Chrome does not reshape the first row of a wrapped paragraph on its own, so rain from a lower row falls on it. Do not use `letter-spacing` for this: it turns the font's rules off.
- Firefox shapes a whole paragraph at once, so there the weather covers every row of it. The page's wording allows for both.
- `make` runs `tools/stamp.py`, which puts the font's fingerprint in its address on the page. Without it, browsers keep showing the old font after a change. Copy the font into `docs/` with `make`, not by hand.
- When checking for a match between two screenshots, also check that plants were drawn. Plain text matches plain text.
- The words with pictures are listed on the page as well as in `garden.py`.

## How the rules work
- Each character splits into three glyphs: a piece of sky, a working glyph (its part of the picture) and a label (the letter in the soil). Only the label has a width. The pattern never changes, so rules reach the next working glyph by stepping over one label and one sky.
- A type 8 pass runs right to left and counts the letters still to come. A type 6 pass runs left to right and counts the letters before. Together they give each letter its place and the word's length.
- The first letter becomes the whole stem and flower for that length, and the second letter picks the flower's colors. Every other letter becomes one part, drawn shifted left so that it lands on the stem.
- Weather: rain, snow, night and "a bug is about" are bits held by the sky glyphs. A picture word sets one, and two passes copy it along the row in both directions. Later rules only look at the sky glyph beside them.
- `MOODS` in `garden.py` says how a picture changes with the weather. The first match wins, so put combinations first.
- Groups: a plural is its own picture, named with a 2 (`cat2`). After "three" to "ten", "many", "several" or a number above two, it becomes the one with a 3 (`cat3`).
- "cat and dog" and "a cat and a dog": the right one takes a seat (R5, R7: letters between the words) if a friend is behind it, then the left one takes L if it sees an R ahead. They pair up from the end of the row, so a middle one never has two partners. The right one draws the shared umbrella.
- The sky glyphs also count commas from left to right, up to two.
- Bugs and birds are drawn from the end of the word before them, once for each word length.
- An apostrophe counts as a letter and draws a bee. Accented letters behave like their plain letter. Plants stop changing at 14 letters.

## Limits
- HarfBuzz rejects a table past 16,384 subtable visits. This font uses about 360, so there is a lot of room.
- The last lookup touches every neighboring pair, which stops Chrome reusing old shaping while you type. Keep it last.
- Colors use COLR version 0, one glyph per layer. The limit to watch is 65,535 glyphs; there are about 19,000.
- Repeated shapes are stored once and placed with component glyphs, which cannot be scaled to 2 or more. `build.py` redraws those at full size.
- The space at the end of a wrapped row can keep a stray raindrop or star from another row.
