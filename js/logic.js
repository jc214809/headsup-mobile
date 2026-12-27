// The rules, with no page or phone in them, so they run under node --test.

/** How far up the screen faces: 1 at the ceiling, 0 upright on a forehead, -1 at the floor.
 *  The same whichever way round the phone is held. Angles are a deviceorientation event's, in degrees. */
export function screenUp(beta, gamma) {
  const rad = Math.PI / 180;
  return Math.cos(beta * rad) * Math.cos(gamma * rad);
}

const UPRIGHT = 0.4; // closer to 0 than this is back on the forehead
const TIPPED = 0.7; // past this (about 45 degrees) is a nod
const HOLD_MS = 120; // for this long, so a wobble isn't an answer

/** Turns tilt readings into answers: "got" for a nod down, "skip" for a tip back. One answer per nod:
 *  the phone has to come back upright before the next. */
export class Tilt {
  armed = false;
  #way = null;
  #since = 0;

  read(up, now) {
    if (Math.abs(up) < UPRIGHT) {
      this.armed = true;
      this.#way = null;
      return null;
    }
    const way = up <= -TIPPED ? "got" : up >= TIPPED ? "skip" : null;
    if (!this.armed || !way) {
      this.#way = null;
      return null;
    }
    if (way !== this.#way) {
      this.#way = way;
      this.#since = now;
      return null;
    }
    if (now - this.#since < HOLD_MS) return null;
    this.armed = false;
    this.#way = null;
    return way;
  }
}

export function shuffled(list, random = Math.random) {
  const out = [...list];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** Deals every picture once before any comes round again, across games as well as within one. */
export class Dealer {
  #pile = [];
  #last = null;
  constructor(random = Math.random) {
    this.random = random;
  }

  next(ids) {
    const inPlay = new Set(ids);
    if (!inPlay.size) return null;
    this.#pile = this.#pile.filter((id) => inPlay.has(id));
    if (!this.#pile.length) {
      this.#pile = shuffled(ids, this.random);
      if (this.#pile.length > 1 && this.#pile.at(-1) === this.#last) this.#pile.unshift(this.#pile.pop());
    }
    return (this.#last = this.#pile.pop());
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
