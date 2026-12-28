// The rules, with no page or phone in them, so they run under node --test.

const RAD = Math.PI / 180;

/** How many degrees back from upright the screen leans, from a deviceorientation event's angles: 90 at the
 *  ceiling, 0 upright on a forehead, -90 at the floor. The same whichever way round the phone is held. */
export function leanOf(beta, gamma) {
  return Math.asin(Math.cos(beta * RAD) * Math.cos(gamma * RAD)) / RAD;
}

// Set for toddlers: a small neck doesn't bend far or hold still, and wobbles, looks round and droops.
// Foreheads slope and phones slip, so tilts are measured from how the phone has lately been resting.
const REST = { from: -25, to: 55 }; // leans that can be a phone resting on a head, or held up in a hand
const REST_MS = 3000; // the resting lean is the middle one of this long, which a quick tilt hardly moves
const GOT = { tilt: 40, least: 20, most: 37 }; // look down this far from resting; past these from level
const SKIP = { tilt: 25, least: 35, most: 75 }; // and back
const SLACK = 6; // a tilt that wobbles back this little is still the same tilt
const HOLD_MS = { got: 200, skip: 250 };
const BACK_MS = 250; // back at rest this long before the next answer
const STUCK_MS = 2500; // leaning back this long after a skip isn't a tilt: it's how the phone rests now

const clamp = (n, low, high) => Math.max(low, Math.min(high, n));

/** Turns readings into answers: "got" for a nod down, "skip" for a tip back. Turning or shaking the head is neither.
 *  One answer per move: the head has to come back, and settle, before the next. */
export class Tilt {
  armed = false;
  rest = null;
  #leans = []; // [when, lean] while resting
  #pose = null; // "got", "skip", or null for neither
  #since = 0;

  read(lean, now) {
    const pose = this.#poseAt(lean);
    if (pose !== this.#pose) {
      this.#pose = pose;
      this.#since = now;
    }
    const held = now - this.#since;
    if (!this.armed && pose === "skip" && held >= STUCK_MS) {
      this.rest = this.#pose = null;
      this.#leans = [];
      return null;
    }
    if (pose === null || this.armed) this.#learn(lean, now);
    if (pose === null && this.rest !== null && held >= BACK_MS) this.armed = true;
    if (!this.armed || !pose || held < HOLD_MS[pose]) return null;
    this.armed = false;
    return pose;
  }

  #poseAt(lean) {
    if (this.rest === null) return null;
    const slack = (pose) => (this.#pose === pose ? SLACK : 0);
    if (lean <= -clamp(GOT.tilt - this.rest, GOT.least, GOT.most) + slack("got")) return "got";
    if (lean >= clamp(this.rest + SKIP.tilt, SKIP.least, SKIP.most) - slack("skip")) return "skip";
    return null;
  }

  #learn(lean, now) {
    if (lean < REST.from || lean > REST.to) return;
    this.#leans.push([now, lean]);
    while (now - this.#leans[0][0] > REST_MS) this.#leans.shift();
    if (now - this.#leans[0][0] < BACK_MS && this.rest === null) return;
    const sorted = this.#leans.map((l) => l[1]).sort((a, b) => a - b);
    this.rest = sorted[sorted.length >> 1];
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
