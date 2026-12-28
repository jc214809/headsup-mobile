// The rules, with no page or phone in them, so they run under node --test.

/** How far up the screen faces: 1 at the ceiling, 0 upright on a forehead, -1 at the floor.
 *  The same whichever way round the phone is held. Angles are a deviceorientation event's, in degrees. */
export function screenUp(beta, gamma) {
  const rad = Math.PI / 180;
  return Math.cos(beta * rad) * Math.cos(gamma * rad);
}

// Set for toddlers: a small neck doesn't bend far or hold still, but it does wobble, look round and droop.
const UPRIGHT = { down: 0.35, back: 0.5 }; // back on the forehead (which leans back about 20 to 30 degrees)...
const UPRIGHT_MS = 250; // ...and it has to stay there this long before the next answer
const TIPPED = { got: 0.6, skip: 0.64 }; // about 37 degrees down, 40 back
const SLACK = 0.1; // a nod that wobbles back this little is still the same nod
const HOLD_MS = { got: 200, skip: 250 }; // tipping back happens by accident more, so it takes a little longer

/** Turns tilt readings into answers: "got" for a nod down, "skip" for a tip back. One answer per nod:
 *  the phone has to come back upright, and settle, before the next. */
export class Tilt {
  armed = false;
  #pose = null; // "upright", "got", "skip", or null for anywhere between
  #since = 0;

  read(up, now) {
    const slack = (pose) => (this.#pose === pose ? SLACK : 0);
    const pose = up > -UPRIGHT.down && up < UPRIGHT.back ? "upright"
      : up <= slack("got") - TIPPED.got ? "got" : up >= TIPPED.skip - slack("skip") ? "skip" : null;
    if (pose !== this.#pose) {
      this.#pose = pose;
      this.#since = now;
    }
    const held = now - this.#since;
    if (pose === "upright" && held >= UPRIGHT_MS) this.armed = true;
    if (!this.armed || !(held >= HOLD_MS[pose])) return null;
    this.armed = false;
    return pose;
  }
}

/** Tells a real tap or hold from a hand gripping the phone: it has to be the only finger on the
 *  screen from start to end. */
export class Touches {
  #down = new Map(); // finger: {at, alone}
  down(finger, now) {
    for (const f of this.#down.values()) f.alone = false;
    this.#down.set(finger, { at: now, alone: this.#down.size === 0 });
  }
  alone(finger) {
    return this.#down.get(finger)?.alone ?? false;
  }
  /** Lifts a finger. True if it was a quick tap on its own. */
  up(finger, now) {
    const f = this.#down.get(finger);
    this.#down.delete(finger);
    return Boolean(f?.alone && now - f.at < TAP_MS);
  }
  clear() {
    this.#down.clear();
  }
}
const TAP_MS = 500;

export function shuffled(list, random = Math.random) {
  const out = [...list];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** Deals every picture once before any comes round again, across games as well as within one: a game
 *  that starts on the last few of a pile still sees the whole pack before a repeat. */
export class Dealer {
  #pile = [];
  #last = null;
  #thisGame = new Set();
  constructor(random = Math.random) {
    this.random = random;
  }

  newGame() {
    this.#thisGame.clear();
  }

  next(ids) {
    const inPlay = new Set(ids);
    if (!inPlay.size) return null;
    this.#pile = this.#pile.filter((id) => inPlay.has(id));
    if (!this.#pile.length) {
      if (ids.every((id) => this.#thisGame.has(id))) this.#thisGame.clear(); // seen them all: start over
      const seen = ids.filter((id) => this.#thisGame.has(id));
      const unseen = ids.filter((id) => !this.#thisGame.has(id));
      this.#pile = [...shuffled(seen, this.random), ...shuffled(unseen, this.random)]; // dealt from the end
      if (this.#pile.length > 1 && this.#pile.at(-1) === this.#last) this.#pile.unshift(this.#pile.pop());
    }
    this.#last = this.#pile.pop();
    this.#thisGame.add(this.#last);
    return this.#last;
  }
}

/** A countdown that can be paused. now is in ms. */
export class Timer {
  #left;
  #from = null;
  constructor(ms) {
    this.total = this.#left = ms;
  }
  run(now) {
    this.#from ??= now;
  }
  pause(now) {
    this.#left = this.left(now);
    this.#from = null;
  }
  left(now) {
    return Math.max(0, this.#left - (this.#from === null ? 0 : now - this.#from));
  }
}
