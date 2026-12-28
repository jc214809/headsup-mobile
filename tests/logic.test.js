import test from "node:test";
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { Dealer, Tilt, Timer, Touches, screenUp } from "../js/logic.js";
import { DECK, START_OFF } from "../js/deck.js";

const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} is not ${b}`);

test("the screen's tilt reads the same held upright or sideways", () => {
  close(screenUp(0, 0), 1); // flat on a table
  close(screenUp(180, 0), -1); // face down
  close(screenUp(90, 0), 0); // upright, portrait
  close(screenUp(0, 90), 0); // upright, on either side
  close(screenUp(0, -90), 0);
  assert.ok(screenUp(150, 0) < -0.7); // portrait, nodded down
  assert.ok(screenUp(180, 30) < -0.7); // sideways, nodded down
});

/** Feeds readings every 50 ms, as a phone does: [screen up, ms held] each. Returns the answers. */
function play(...poses) {
  const tilt = new Tilt();
  const out = [];
  let now = 0;
  for (const [up, ms] of poses) for (const end = now + ms; now < end; now += 50) out.push(tilt.read(up, now));
  return out.filter(Boolean);
}

test("a held nod down is got, a held tip back is skip, and each counts once", () => {
  assert.deepEqual(play([0, 600], [-0.95, 3000], [0, 600], [0.95, 3000]), ["got", "skip"]);
});

test("a toddler's wobbles aren't answers", () => {
  assert.deepEqual(play([0.95, 2000]), []); // picked up off a table
  assert.deepEqual(play([0, 600], [-0.95, 150], [0, 600], [0.95, 200], [0, 600]), []); // quick bobs
  assert.deepEqual(play([0, 600], [-0.45, 3000], [0.55, 3000]), []); // drooping, about 27 degrees; leaning back, 33
  assert.deepEqual(play([0, 600], [-0.95, 600], [0, 150], [-0.95, 900]), ["got"]); // one shaky nod
});

test("a small nod is enough, even a shaky one from a forehead that leans back", () => {
  const nod = [-0.65, 300]; // about 40 degrees, for under a third of a second
  assert.deepEqual(play([0, 400], nod, [0, 400], nod), ["got", "got"]);
  assert.deepEqual(play([0.45, 400], nod, [0.45, 400], nod), ["got", "got"]);
  assert.deepEqual(play([0, 400], [-0.62, 100], [-0.55, 100], [-0.62, 100]), ["got"]);
  const tip = [0.68, 350]; // about 43 degrees back
  assert.deepEqual(play([0, 400], tip, [0.45, 400], tip), ["skip", "skip"]);
  assert.deepEqual(play([0, 400], [0.66, 150], [0.58, 100], [0.66, 100]), ["skip"]);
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
