import test from "node:test";
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { Dealer, Tilt, Timer, screenUp } from "../js/logic.js";
import { DECK } from "../js/deck.js";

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

test("a nod down is got, a tip back is skip, and each counts once", () => {
  const tilt = new Tilt();
  tilt.read(0, 0);
  assert.equal(tilt.read(-0.9, 100), null); // not held yet
  assert.equal(tilt.read(-0.9, 250), "got");
  assert.equal(tilt.read(-0.9, 900), null); // still down
  tilt.read(0.1, 1000);
  tilt.read(0.9, 1100);
  assert.equal(tilt.read(0.9, 1250), "skip");
});

test("nothing counts before the phone has been upright, nor on a wobble", () => {
  const tilt = new Tilt();
  for (const now of [0, 200, 400]) assert.equal(tilt.read(0.95, now), null); // picked up off a table
  tilt.read(0, 500);
  tilt.read(-0.8, 520);
  tilt.read(-0.1, 560);
  assert.equal(tilt.read(-0.8, 700), null);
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
