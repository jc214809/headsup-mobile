// Keeps the whole game on the phone so it plays with no signal: answers from the saved copy, and
// fetches a fresh one behind it for next time.
const CACHE = "headsup-14";
const SHELL = [
  "./", "index.html", "css/style.css", "manifest.webmanifest", "fonts/lilita-one.woff2",
  "js/app.js", "js/deck.js", "js/logic.js", "js/store.js", "js/sound.js",
  "icons/icon-180.png", "icons/icon-192.png", "icons/icon-512.png", "pics/list.json",
];

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const pics = await (await fetch("pics/list.json", { cache: "reload" })).json();
    const cache = await caches.open(CACHE);
    await cache.addAll([...SHELL, ...pics].map((url) => new Request(url, { cache: "reload" })));
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) if (key.startsWith("headsup-") && key !== CACHE) await caches.delete(key);
    await self.clients.claim();
  })());
});

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET" || new URL(request.url).origin !== location.origin) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const saved = await cache.match(request, { ignoreSearch: true });
    const fresh = fetch(request, { cache: "no-cache" }).then(async (response) => {
      if (response.ok) await cache.put(request, response.clone());
      return response;
    });
    if (!saved) return fresh;
    event.waitUntil(fresh.catch(() => {}));
    return saved;
  })());
});
