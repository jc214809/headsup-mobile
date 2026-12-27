# Guess Up

A forehead guessing game for kids who can't read yet: the cards are pictures, not words. One player holds the phone on
their forehead, everyone else acts out or describes the picture, and they guess who it is.

- **69 Disney characters** to start with (plus Bluey, Bingo and a little Star Wars), as pixel-art stickers.
- **Your own photos** too: Choose pictures → Add photos. They stay on that phone and are never uploaded.
- **Look down at the floor** for got it, **up at the ceiling** to skip. Or choose **A grown-up taps** to turn
  nodding off and use buttons. The thresholds are at the top of `js/logic.js`.
- 1 minute, 2 minutes, or 10 pictures with no clock.
- Turn off any picture, or a whole group, that's scary or unfamiliar.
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
| `tools/build_icons.cjs` | Makes the home-screen icons from `icons/icon.svg` |

### Adding a character

The art comes from the [LightningLane-Live-LED](https://github.com/jc214809/LightningLane-Live-LED) board's
sprites and the charts in its `docs/references`. With that repo checked out next to this one, add a line to
`DECK` in `tools/build_deck.py` and run it (it needs Pillow and Node).

The characters belong to Disney and the charts to the fans who drew them, so this is for playing at home,
not for selling or an app store. The font is Lilita One (`fonts/OFL.txt`).
