import test from "node:test";
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { Dealer, Tilt, Timer, Touches, facing } from "../js/logic.js";
import { DECK, START_OFF } from "../js/deck.js";

const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-6, `${a} is not ${b}`);

const lean = (...angles) => facing(...angles).lean;

test("the screen's lean reads the same held upright or sideways", () => {
  close(lean(0, 0, 0), 90); // flat on a table
  close(lean(0, 180, 0), -90); // face down
  close(lean(0, 90, 0), 0); // upright, portrait
  close(lean(0, 0, 90), 0); // upright, on either side
  close(lean(0, 0, -90), 0);
  close(lean(0, 130, 0), -40); // nodded down, portrait
  close(lean(0, 180, 50), -40); // and sideways
  close(lean(0, 50, 0), 40); // tipped back
  close(lean(0, 0, 50), 40);
});

test("turning on the spot reads as the same turn, upright or sideways", () => {
  for (const held of [[90, 0], [70, 0], [0, 80], [0, -80], [180, 80]]) {
    const by = facing(30, ...held).turn - facing(10, ...held).turn;
    close(((by % 360) + 360) % 360, 20);
    close(facing(30, ...held).lean, facing(10, ...held).lean);
  }
});

/** Feeds 60 readings a second, as a phone does: [lean, ms, turn] each, gliding there over 150 ms with a
 *  shaky hand. turn is a function of ms. Returns the answers. */
function play(...poses) {
  const tilt = new Tilt();
  const out = [];
  let now = 0;
  let at = poses[0][0];
  for (const [to, ms, turn = () => 0] of poses) {
    const from = at;
    for (let t = 0; t < ms; t += 16, now += 16) {
      at = from + (to - from) * Math.min(1, t / 150);
      out.push(tilt.read({ lean: at + 2 * Math.sin(now / 45), turn: turn(t) + 2 * Math.sin(now / 70) }, now));
    }
  }
  return out.filter(Boolean);
}
const shake = (width, everyMs) => (t) => 170 + width * Math.sin((t / everyMs) * 2 * Math.PI); // across 180, where it wraps

test("nod down is got and tip back is skip, however the phone rests, and each counts once", () => {
  for (const rest of [-15, 0, 15, 30, 45]) {
    const down = Math.min(-42, rest - 45);
    const back = Math.max(42, rest + 32);
    assert.deepEqual(play([rest, 800], [down, 500], [rest, 800], [back, 500], [rest, 800], [back, 500], [rest, 800], [down, 500]),
      ["got", "skip", "skip", "got"], `resting at ${rest}`);
    assert.deepEqual(play([rest, 800], [back, 2000]), ["skip"], `held, resting at ${rest}`);
  }
});

test("the phone is held in a hand, then goes on the forehead: both answers still work", () => {
  assert.deepEqual(play([50, 3000], [10, 2000], [45, 450], [10, 600], [-40, 400]), ["skip", "got"]);
});

test("a phone that slips further back can still answer", () => {
  assert.deepEqual(play([0, 1000], [45, 6000], [75, 500], [45, 600], [-40, 500]).slice(-2), ["skip", "got"]);
});

test("shaking the head no is a skip, slow or quick", () => {
  for (const every of [450, 700, 1000]) {
    assert.deepEqual(play([10, 1000], [10, every * 4, shake(20, every)], [10, 800], [-40, 500]), ["skip", "got"], `${every} ms`);
  }
});

test("a toddler's wobbles aren't answers", () => {
  assert.deepEqual(play([80, 2000]), []); // picked up off a table
  assert.deepEqual(play([0, 800], [-70, 150], [0, 600], [70, 150], [0, 600]), []); // quick bobs
  assert.deepEqual(play([0, 800], [-25, 3000], [28, 3000]), []); // drooping, then leaning back
  assert.deepEqual(play([0, 800], [-70, 600], [0, 200], [-70, 900]), ["got"]); // one shaky nod
  assert.deepEqual(play([0, 5000, shake(5, 500)]), []); // jiggling
  assert.deepEqual(play([0, 6000, shake(45, 4000)]), []); // looking round the room
  assert.deepEqual(play([0, 6000, (t) => t / 20]), []); // turning on the spot
});

test("only a quick tap by the only finger counts", () => {
  const t = new Touches();
  t.down(1, 0);
  assert.equal(t.up(1, 100), true);
  t.down(1, 200);
  assert.equal(t.up(1, 1200), false); // a resting thumb
  t.down(1, 2000); // gripping...
  t.down(2, 2100); // ...while another finger touches
  assert.equal(t.alone(1), false);
  assert.equal(t.up(2, 2200), false);
  assert.equal(t.up(1, 2250), false);
});

test("every picture is dealt once before any repeats, and never twice in a row", () => {
  const ids = ["a", "b", "c", "d"];
  for (let run = 0; run < 200; run++) {
    const dealer = new Dealer();
    const dealt = Array.from({ length: 12 }, () => dealer.next(ids));
    for (const i of [0, 4, 8]) assert.deepEqual(dealt.slice(i, i + 4).sort(), ids);
    for (let i = 1; i < dealt.length; i++) assert.notEqual(dealt[i], dealt[i - 1]);
  }
});

test("a picture turned off mid-pile isn't dealt, and no pictures deals nothing", () => {
  const dealer = new Dealer();
  dealer.next(["a", "b", "c"]);
  for (let i = 0; i < 5; i++) assert.equal(dealer.next(["b"]), "b");
  assert.equal(dealer.next([]), null);
});

test("the timer stops while paused", () => {
  const timer = new Timer(1000);
  assert.equal(timer.left(50), 1000);
  timer.run(100);
  timer.pause(400);
  assert.equal(timer.left(9000), 700);
  timer.run(9000);
  assert.equal(timer.left(9200), 500);
  assert.equal(timer.left(99999), 0);
});

test("every picture in the deck is there, once, and saved for offline", () => {
  const root = new URL("../", import.meta.url);
  const list = JSON.parse(readFileSync(new URL("pics/list.json", root)));
  assert.deepEqual(list, DECK.map((p) => p.src));
  assert.equal(new Set(DECK.map((p) => p.id)).size, DECK.length);
  for (const p of DECK) assert.ok(existsSync(new URL(p.src, root)), p.src);
});

test("everything the app loads is saved for offline", () => {
  const root = new URL("../", import.meta.url);
  const shell = [...readFileSync(new URL("sw.js", root), "utf8").matchAll(/"([\w./-]+\.\w+)"/g)].map((m) => m[1]);
  for (const file of shell) assert.ok(existsSync(new URL(file, root)), file);
  for (const m of readFileSync(new URL("js/app.js", root), "utf8").matchAll(/from "\.\/(.+?)"/g)) {
    assert.ok(shell.includes(`js/${m[1]}`), m[1]);
  }
});

test("packs that start off are real packs, and not all of them", () => {
  const packs = new Set(DECK.map((p) => p.group));
  assert.ok(START_OFF.length && START_OFF.length < packs.size);
  for (const pack of START_OFF) assert.ok(packs.has(pack), pack);
});

const PER_GAME = 24; // 2 minutes at 5 seconds a picture; 1 minute and 10 pictures need fewer

test("every pack is big enough for the longest game", () => {
  for (const pack of new Set(DECK.map((p) => p.group))) {
    const n = DECK.filter((p) => p.group === pack).length;
    assert.ok(n >= PER_GAME, `${pack} has ${n}`);
  }
});

test("no game repeats a picture until it has shown them all, wherever the last game stopped", () => {
  const ids = Array.from({ length: PER_GAME }, (_, i) => `p${i}`);
  const dealer = new Dealer();
  for (let game = 0; game < 300; game++) {
    dealer.newGame();
    const length = game % 2 ? PER_GAME : 1 + (game % PER_GAME);
    const dealt = Array.from({ length }, () => dealer.next(ids));
    assert.equal(new Set(dealt).size, length);
  }
});
