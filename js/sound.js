// Little tunes made in code, and the phone's own voice for names. No sound files.

let ctx = null;

/** Phones only allow sound that starts from a tap, so call this from one. */
export function unlock() {
  const Ctx = window.AudioContext || window.webkitAudioContext;
  if (!Ctx) return;
  ctx ??= new Ctx();
  ctx.resume().catch(() => {});
  window.speechSynthesis?.speak(new SpeechSynthesisUtterance(""));
}

function notes(list, type = "triangle") {
  if (!ctx) return;
  for (const [hz, at, length] of list) {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    const t = ctx.currentTime + at;
    osc.type = type;
    osc.frequency.value = hz;
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(0.3, t + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + length);
    osc.connect(gain).connect(ctx.destination);
    osc.start(t);
    osc.stop(t + length);
  }
}

export const tunes = {
  tick: () => notes([[523, 0, 0.15]]),
  go: () => notes([[1047, 0, 0.35]]),
  got: () => notes([[659, 0, 0.14], [784, 0.1, 0.14], [1047, 0.2, 0.35]]),
  skip: () => notes([[440, 0, 0.14], [392, 0.1, 0.2]], "sine"),
  done: () => notes([[523, 0, 0.2], [659, 0.15, 0.2], [784, 0.3, 0.2], [1047, 0.45, 0.6]]),
};

export function say(text) {
  const voice = window.speechSynthesis;
  if (!voice || !text) return;
  voice.cancel();
  const line = new SpeechSynthesisUtterance(text);
  line.lang = "en-US";
  line.rate = 0.95;
  voice.speak(line);
}
