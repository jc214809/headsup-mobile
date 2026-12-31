# Guess Up

A forehead guessing game for kids who can't read yet: the cards are pictures, not words. One player holds the phone on
their forehead, everyone else acts out or describes the picture, and they guess who it is.

- **Over 330 pictures in thirteen packs** to turn on and off. Each holds at least 24, enough for a 2 minute
  game with no repeats. *Villains & Spooky* starts turned off.
- **Your own photos** too: Choose packs → Add photos. They stay on that phone and are never uploaded.
- **Look down** for got it, **up** to skip. Shaking the head does nothing. Or choose **A grown-up taps** to turn
  nodding off and use buttons. The thresholds are at the top of `js/logic.js`.
- 1 minute, 2 minutes, or 10 pictures with no clock.
- Play a single pack, or leave out any picture that's scary or unfamiliar.
- The end screen shows the ones you got, then the ones you missed.
- After each answer it shows the character and says the name. Stopping a game takes a long press.

It's a web page, so there's no app store: open it on a phone and use **Add to Home Screen**. After the
first visit it works with no signal. Tilting needs an `https://` address (GitHub Pages is), and an iPhone
asks for permission the first time.

## Working on it

There's no build step and nothing to install.

```sh
npm start   # http://localhost:8080
npm test    # the rules, and that every file needed offline exists
```

| | |
|---|---|
| `js/app.js` | The screens and the game |
| `js/logic.js` | Tilt, dealing and timer rules, tested in `tests/` |
| `js/store.js` | Settings and photos kept on the phone |
| `js/sound.js` | Tunes and the spoken names |
| `sw.js` | Offline copy. A phone shows a change the second time it's opened |
| `tools/build_deck.py` | Makes `pics/` and `js/deck.js` |
| `tools/cutouts.py` | Cuts the Pokémon pack out of the sheets in `tools/art` |
| `tools/drawn.py` | Draws the Animals and Act It Out packs from scratch |
| `tools/build_icons.cjs` | Makes the home-screen icons from `icons/icon.svg` |

### Adding a character

The art comes from the [LightningLane-Live-LED](https://github.com/jc214809/LightningLane-Live-LED) board's
sprites and the charts in its `docs/references`. With that repo checked out next to this one, add a line to
a pack in `PACKS` in `tools/build_deck.py` and run it (it needs Pillow and Node).

The characters belong to Disney, Nintendo / The Pokémon Company and their other owners, and the charts and sheets to
whoever made them, so this is for playing at home,
not for selling or an app store. The font is Lilita One (`fonts/OFL.txt`).
