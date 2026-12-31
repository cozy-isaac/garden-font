# A garden in a font

A font that grows a garden out of ordinary writing, using nothing but OpenType substitution rules. Type into a plain text box and each word becomes a plant, with the words still readable in the soil. The demo page has no JavaScript.

**[Play with it in your browser](https://cozy-isaac.github.io/garden-font/)**

[![A garden drawn by the font: a cat and a dog beside a flower, a tree with a butterfly, and a house with a bird on the roof, growing out of a line of writing](docs/preview.png)](https://cozy-isaac.github.io/garden-font/)

- The first letter picks the flower: there is one for each letter of the alphabet.
- Every other letter adds its own leaf, bud or berry, so different words grow different plants (up to 14 letters).
- Longer words grow taller, and words of nine letters or more are trees.
- Bugs settle on the plant before them: `.` is a ladybug, `!` a butterfly, `?` a snail. Commas are birds, which land on trees and roofs.
- About 30 words have a picture of their own, such as cat, pond and snowman.
- A plural is a pair, and a number above two before it makes a group. "Cat and dog" sit together. The more commas in a row, the bigger the flock.
- Rain, snow and night change everything on their row. Cats and dogs get umbrellas, flowers grow taller, and owls and bats come out.

Tested in Chrome and Firefox. Firefox spreads the weather over a whole paragraph, where Chrome keeps it to one row.

## Build

```
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
make          # builds the font and copies it into docs/
make test     # checks it against a plain Python version
make serve    # http://localhost:8000
```

<!--more-->
## More fonts like this
- [ConnectFour.ttf](https://cozy-isaac.github.io/connect-four-font/): plays Connect Four
- [Othello.ttf](https://cozy-isaac.github.io/othello-font/): plays Othello
- [Minesweeper.ttf](https://cozy-isaac.github.io/minesweeper-font/): turns words into minefields
- [Life.ttf](https://cozy-isaac.github.io/life-font/): brings your words to life
- [Chess.ttf](https://cozy-isaac.github.io/chess-font/): plays chess, as well as you like
- [Broadside.ttf](https://cozy-isaac.github.io/broadside-font/): sinks battleships
<!--/more-->

## License and credits

The code is under the [MIT License](LICENSE). The fonts it builds on keep their own licenses.

The small letters are adapted from the DejaVu fonts; see `third_party/dejavu/LICENSE.txt`. The page's text is set in Rubik, under the SIL Open Font License; see `docs/Rubik-OFL.txt`.
