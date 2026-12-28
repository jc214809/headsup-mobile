import { DECK, START_OFF } from "./deck.js";
import { Dealer, Tilt, Timer, Touches, leanOf, shuffled } from "./logic.js";
import { allPhotos, deletePhoto, loadSettings, savePhoto, saveSettings, shrink } from "./store.js";
import { say, tunes, unlock } from "./sound.js";

const $ = (id) => document.getElementById(id);
const CARDS = ["#ffcf33", "#ff7a5c", "#37b6ff", "#3ecf8e", "#ff8fc4", "#9b7bff"];
const ANSWER_MS = 1100;
const CARDS_A_GAME = 10;
const HOLD_TO_STOP_MS = 2000; // as long as #stop.holding in style.css

const settings = loadSettings();
const off = new Set(settings.off);
for (const pack of START_OFF.filter((name) => !settings.met.includes(name))) {
  const hadThemOn = settings.met.includes("Villains") && !off.has("maleficent"); // when it was two packs
  if (!hadThemOn) for (const p of DECK) if (p.group === pack) off.add(p.id);
  settings.met.push(pack); // only the first time: after that it's as the family left it
}
const dealer = new Dealer();
// A new pack picked from the others starts as the family left those: nothing turned off comes back.
for (const { id, copy, group } of DECK) if (copy && !settings.met.includes(group) && off.has(copy)) off.add(id);
for (const group of new Set(DECK.filter((p) => p.copy).map((p) => p.group))) {
  if (!settings.met.includes(group)) settings.met.push(group);
}

let own = []; // the family's photos, shaped like DECK's entries

const everything = () => [...own, ...DECK];
/** The pictures turned on. One that's in two packs is there once. */
const inPlay = () => [...new Map(everything().filter((p) => !off.has(p.id)).map((p) => [p.src, p])).values()];
const play = (tune) => settings.sound && tunes[tune]();

function save() {
  settings.off = [...off];
  saveSettings(settings);
}

function show(id) {
  for (const screen of document.querySelectorAll(".screen")) screen.hidden = screen.id !== id;
  scrollTo(0, 0);
  if (id === "home") drawHome();
  paintBehind();
}

/** Paints the page behind in the colour on show, so nothing else peeks out while the phone turns. */
function paintBehind() {
  const front = !$("answer").hidden ? $("answer") : document.querySelector(".screen:not([hidden])");
  document.body.style.background = front.id === "home" ? "" : getComputedStyle(front).backgroundColor;
}

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

// ---- Home ----

function drawHome() {
  const pictures = inPlay();
  $("play").disabled = !pictures.length;
  $("play-note").textContent = pictures.length ? "" : "Every pack is turned off. Choose one to play.";
  $("packs-on").textContent = `${packs.filter(howManyOn).length} of ${packs.length} packs on`;
  $("parade").replaceChildren(...shuffled(pictures).slice(0, 4).map((p) => el("img", { src: p.src, alt: "" })));
}

for (const radio of document.querySelectorAll("[name=length]")) {
  radio.checked = radio.value === settings.length;
  radio.addEventListener("change", () => {
    settings.length = radio.value;
    save();
  });
}

// ---- Tilting ----

let tilt = new Tilt();
let tiltWorks = false; // true once the phone has really sent a reading
let onTilt = null;
const nodding = () => settings.nod && tiltWorks;

function readTilt(event) {
  if (event.beta === null || event.gamma === null) return;
  if (!tiltWorks) {
    tiltWorks = true;
    if (!$("ready").hidden) drawReady();
  }
  const answer = tilt.read(leanOf(event.beta, event.gamma), performance.now());
  onTilt?.(answer);
}

/** iPhones ask first, and only from a tap. After a no, or with no sensor, no readings come and the
 *  buttons still work. */
async function startTilt() {
  try {
    await window.DeviceOrientationEvent?.requestPermission?.();
  } catch {}
  window.addEventListener("deviceorientation", readTilt); // adding it again does nothing
}

// ---- Keeping the screen on ----

let awake = null;
async function stayAwake() {
  try {
    awake = await navigator.wakeLock?.request("screen");
  } catch {} // low battery, or not supported
}
function letSleep() {
  awake?.release().catch(() => {});
  awake = null;
}

// ---- Ready, then 3-2-1 ----

let step = 0; // goes up whenever the player moves on, so an old countdown or answer stops itself
const wait = (ms) => new Promise((done) => setTimeout(done, ms));

function drawReady() {
  $("ready-how").textContent = nodding()
    ? "Everyone else acts out the picture. Look down when you guess it, or up to skip."
    : settings.nod
      ? "This phone isn't sharing its tilt, so a grown-up taps Got it or Skip."
      : "Everyone else acts out the picture. A grown-up taps Got it or Skip.";
}

for (const radio of document.querySelectorAll("[name=nod]")) {
  radio.checked = (radio.value === "yes") === settings.nod;
  radio.addEventListener("change", () => {
    settings.nod = radio.value === "yes";
    save();
    drawReady();
  });
}

async function getReady() {
  const mine = ++step;
  unlock();
  drawReady();
  show("ready");
  await startTilt();
  if (mine !== step) return;
  tilt = new Tilt();
}

async function countDown() {
  const mine = ++step;
  unlock();
  stayAwake();
  show("count");
  for (const n of [5, 4, 3, 2, 1]) {
    $("count-number").textContent = n;
    play("tick");
    await wait(1000);
    if (mine !== step) return;
  }
  play("go");
  startGame();
}

$("play").addEventListener("click", getReady);
$("again").addEventListener("click", getReady);
$("start").addEventListener("click", countDown);

// ---- The game ----

let game = null;

function startGame() {
  const byCards = settings.length === "cards";
  game = { results: [], byCards, timer: byCards ? null : new Timer(Number(settings.length) * 1000), busy: false };
  dealer.newGame();
  touches.clear();
  // Nodding hides the buttons: they sit where the player's hands do.
  $("got").hidden = $("skip").hidden = nodding();
  onTilt = nodding() ? (answer) => answer && answerWith(answer) : null;
  $("card-name").hidden = !settings.names;
  show("game");
  game.timer?.run(performance.now());
  nextCard();
  requestAnimationFrame(tickGame);
}

function nextCard() {
  const pictures = inPlay();
  const id = dealer.next(pictures.map((p) => p.id));
  game.card = pictures.find((p) => p.id === id);
  const { src, name, card, photo } = game.card;
  const img = $("card");
  img.src = src;
  img.alt = name || "Picture";
  img.classList.toggle("photo", Boolean(photo));
  img.classList.remove("in");
  void img.offsetWidth; // restarts the pop
  img.classList.add("in");
  $("card-name").textContent = name;
  $("game").style.background = card;
  paintBehind();
}

function tickGame() {
  if (!game) return;
  const now = performance.now();
  const left = game.byCards
    ? 1 - game.results.length / CARDS_A_GAME
    : game.timer.left(now) / game.timer.total;
  $("time-left").style.transform = `scaleX(${left})`;
  if (!game.byCards && left <= 0 && !game.busy) return finish();
  requestAnimationFrame(tickGame);
}

async function answerWith(answer) {
  if (!game || game.busy) return;
  const mine = step;
  const got = answer === "got";
  game.busy = true;
  game.results.push({ picture: game.card, got });
  $("answer").className = answer;
  $("answer").replaceChildren(el("img", { src: game.card.src, alt: "" }), got ? "Yes!" : "Next one!", el("small", { textContent: game.card.name }));
  $("answer").hidden = false;
  paintBehind();
  play(answer);
  navigator.vibrate?.(got ? [60, 40, 60] : 40);
  if (settings.sound) say(got && game.card.name ? `Yes! ${game.card.name}!` : game.card.name);
  await wait(ANSWER_MS);
  if (mine !== step || !game) return;
  $("answer").hidden = true;
  game.busy = false;
  if (game.byCards && game.results.length >= CARDS_A_GAME) return finish();
  nextCard();
}

function leaveGame() {
  step++;
  game = null;
  onTilt = null;
  $("answer").hidden = true;
  letSleep();
}

function finish() {
  const { results, card } = game;
  leaveGame();
  const got = results.filter((r) => r.got).length;
  $("done-title").textContent = got ? `You got ${got}!` : "Good playing!";
  // The picture still up when the time ran out was missed too.
  if (card && results.at(-1)?.picture !== card) results.push({ picture: card, got: false });
  const right = new Set(results.filter((r) => r.got).map((r) => r.picture)); // each picture once, as its best
  const missed = new Set(results.map((r) => r.picture).filter((p) => !right.has(p)));
  const tiles = (pictures) => [...pictures].map((p) =>
    el("li", {}, el("div", { className: "tile" }, el("img", { src: p.src, alt: "" }), p.name)));
  $("done-got").replaceChildren(...tiles(right));
  $("done-missed").replaceChildren(...tiles(missed));
  $("done-missed-title").hidden = !missed.size;
  play("done");
  show("done");
}

// A hand gripping the phone rests on the glass, so watch every finger, and count only a tap on its own.
const touches = new Touches();
let realTap = false;
addEventListener("pointerdown", (e) => {
  touches.down(e.pointerId, performance.now());
  if (holding && !touches.alone(holding.finger)) letGo();
}, true);
addEventListener("pointerup", (e) => (realTap = touches.up(e.pointerId, performance.now())), true);
addEventListener("pointercancel", (e) => touches.up(e.pointerId, performance.now()), true);
for (const id of ["got", "skip"]) {
  $(id).addEventListener("click", (e) => (realTap || e.detail === 0) && answerWith(id)); // detail 0: a keyboard
}
$("card").addEventListener("contextmenu", (e) => e.preventDefault());

// Stopping takes a hold, so a small finger can't end the game. A keyboard or screen reader just presses it.
let holding = null;
const letGo = () => {
  clearTimeout(holding?.timer);
  holding = null;
  $("stop").classList.remove("holding");
};
$("stop").addEventListener("pointerdown", (e) => {
  letGo();
  if (!touches.alone(e.pointerId)) return;
  $("stop").classList.add("holding");
  holding = {
    finger: e.pointerId,
    timer: setTimeout(() => {
      letGo();
      if (game) finish();
    }, HOLD_TO_STOP_MS),
  };
});
for (const type of ["pointerup", "pointerleave", "pointercancel"]) $("stop").addEventListener(type, letGo);
$("stop").addEventListener("contextmenu", (e) => e.preventDefault());
$("stop").addEventListener("click", (e) => e.detail === 0 && game && finish());

document.addEventListener("visibilitychange", () => {
  if (!game) return;
  if (document.hidden) {
    game.timer?.pause(performance.now());
  } else {
    game.timer?.run(performance.now());
    stayAwake(); // the phone drops it when the page is hidden
  }
});

for (const button of document.querySelectorAll("[data-home]")) {
  button.addEventListener("click", () => {
    leaveGame();
    show("home");
  });
}

// ---- Choosing pictures ----

function toggleTile(p) {
  const button = el("button", { className: "tile", type: "button" },
    el("img", { src: p.src, alt: p.photo ? p.name || "Your photo" : "", loading: "lazy" }), p.photo ? "" : p.name);
  button.style.background = p.card;
  const draw = () => button.setAttribute("aria-pressed", String(!off.has(p.id)));
  button.addEventListener("click", () => {
    setPictures(everything().filter((q) => q.src === p.src), off.has(p.id)); // in every pack it's in
    changed();
  });
  button.redraw = draw;
  draw();
  return button;
}

const packs = [...new Set(DECK.map((p) => p.group))].map((name) => ({ name, pictures: DECK.filter((p) => p.group === name) }));
const howManyOn = (pack) => pack.pictures.filter((p) => !off.has(p.id)).length;

function setPictures(pictures, on) {
  for (const p of pictures) on ? off.delete(p.id) : off.add(p.id);
}

function packCard(pack) {
  const { name, pictures } = pack;
  const cover = el("span", { className: "cover" }, ...pictures.slice(0, 3).map((p) => el("img", { src: p.src, alt: "" })));
  cover.style.background = CARDS[packs.indexOf(pack) % CARDS.length];
  const count = el("span", { className: "pack-count" });
  const button = el("button", { className: "pack-switch", type: "button" },
    cover, el("span", { className: "pack-name", textContent: name }), count, el("span", { className: "light" }));
  button.setAttribute("role", "checkbox");
  pack.draw = () => {
    const on = howManyOn(pack);
    button.setAttribute("aria-checked", on === 0 ? "false" : on === pictures.length ? "true" : "mixed");
    count.textContent = on === 0 ? "Off" : on === pictures.length ? `${on} pictures` : `${on} of ${pictures.length} pictures`;
  };
  button.addEventListener("click", () => {
    setPictures(pictures, !howManyOn(pack));
    changed();
  });

  const inside = el("div", { className: "pack-inside" });
  const details = el("details", {}, el("summary", { textContent: "See the pictures" }), inside);
  const tiles = () => {
    const only = el("button", { className: "go small only", type: "button", textContent: "Play only this pack" });
    only.addEventListener("click", () => {
      setPictures(everything(), false);
      setPictures(pictures, true);
      changed();
      getReady();
    });
    inside.replaceChildren(only, el("ul", { className: "grid" }, ...pictures.map((p) => el("li", {}, toggleTile(p)))));
  };
  pack.redrawInside = () => details.open && tiles();
  details.addEventListener("toggle", () => details.open && tiles());
  return el("li", { className: "pack" }, button, details);
}

/** After anything is turned on or off: remember it, and show it everywhere on the screen. */
function changed() {
  save();
  for (const pack of packs) {
    pack.draw();
    pack.redrawInside();
  }
  for (const button of $("own").querySelectorAll(".tile")) button.redraw();
}

function drawPacks() {
  $("packs").replaceChildren(...packs.map(packCard));
  for (const pack of packs) pack.draw();
}

$("all-on").addEventListener("click", () => {
  setPictures(everything(), true);
  changed();
});

const asPicture = ({ id, name, blob }, i) =>
  ({ id, name, blob, photo: true, src: URL.createObjectURL(blob), card: CARDS[i % CARDS.length] });

function drawOwn() {
  $("own").replaceChildren(...own.map((p) => {
    const name = el("input", { value: p.name, placeholder: "Who is it?", maxLength: 40 });
    name.setAttribute("aria-label", "Name for this photo");
    name.addEventListener("change", async () => {
      p.name = name.value.trim();
      try {
        await savePhoto({ id: p.id, name: p.name, blob: p.blob });
      } catch {
        $("add-note").textContent = "That name couldn't be saved on this phone.";
      }
    });
    const remove = el("button", { className: "remove", type: "button", textContent: "Remove" });
    remove.addEventListener("click", async () => {
      if (!confirm("Remove this photo from the game? The one in your camera roll stays.")) return;
      try {
        await deletePhoto(p.id);
      } catch {
        $("add-note").textContent = "That photo couldn't be removed. Try again.";
        return;
      }
      own = own.filter((q) => q !== p);
      off.delete(p.id);
      save();
      URL.revokeObjectURL(p.src);
      drawOwn();
    });
    return el("li", {}, toggleTile(p), name, remove);
  }));
}

$("add").addEventListener("change", async () => {
  const files = [...$("add").files];
  $("add").value = "";
  let failed = 0;
  $("add-note").textContent = files.length ? "Adding…" : "";
  navigator.storage?.persist?.().catch(() => {}); // asks the phone not to clear them to save space
  for (const file of files) {
    try {
      const photo = { id: `own-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`, name: "", blob: await shrink(file) };
      await savePhoto(photo);
      own.push(asPicture(photo, own.length));
    } catch {
      failed++;
    }
  }
  $("add-note").textContent = failed
    ? `${failed} ${failed === 1 ? "photo" : "photos"} couldn't be added. Try a JPEG or a screenshot of it.` : "";
  drawOwn();
});

for (const [id, key] of [["show-names", "names"], ["sound", "sound"]]) {
  $(id).checked = settings[key];
  $(id).addEventListener("change", () => {
    settings[key] = $(id).checked;
    save();
  });
}

$("open-pictures").addEventListener("click", () => {
  drawOwn();
  drawPacks();
  show("pictures");
});

// ---- Starting up ----

show("home");
allPhotos().then((saved) => {
  own = saved.map(asPicture);
  if (own.length && !$("home").hidden) drawHome();
}, () => {}); // no IndexedDB (private browsing): just the deck

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
