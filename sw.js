/* Berea's copy for opening with no signal: the page, its typefaces and PeerJS.
   With signal the page is still fetched fresh. Bible text, study files and your notes
   are not here: the app keeps those itself.
   RELEASE: VERSION must match APP_VERSION in berea.html (tests/check.py looks). */
const VERSION = "2.3.1";
const CACHE = "berea-app-" + VERSION; // other apps on the same site keep their own caches
const FILES = [
  "berea.html",
  "index.html", // what the short web address opens
  "manifest.webmanifest",
  "art/cover.jpg",
  "vendor/peerjs.min.js",
  "vendor/fonts/fraunces-latin.woff2",
  "vendor/fonts/fraunces-latin-ext.woff2",
  "vendor/fonts/source-serif-4-latin.woff2",
  "vendor/fonts/source-serif-4-latin-ext.woff2",
  "vendor/fonts/source-serif-4-greek.woff2",
  "vendor/fonts/inter-latin.woff2",
  "vendor/fonts/inter-latin-ext.woff2",
  "vendor/fonts/inter-greek.woff2",
  "vendor/fonts/inter-greek-ext.woff2",
];
const ICON = "icon.png";
const fresh = (file) => new Request(file, { cache: "reload" });

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then(async (cache) => {
    await cache.addAll(FILES.map(fresh));
    await cache.add(fresh(ICON)).catch(() => {}); // a missing icon is no reason to give up
  }));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith("berea-app-") && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("message", (event) => {
  if (event.data === "version" && event.ports[0]) event.ports[0].postMessage(VERSION);
  if (event.data === "take-over") self.skipWaiting();
});

// The newest page when there is signal. The saved one when there isn't, or when the
// signal is too weak to answer within four seconds.
async function page(request) {
  const cache = await caches.open(CACHE);
  const saved = await cache.match("berea.html");
  const net = fetch(request.url, { cache: "no-cache" }).then((r) => (r.ok && !r.redirected ? r : null), () => null);
  if (!saved) return (await net) || fetch(request);
  const late = new Promise((done) => setTimeout(done, 4000, null));
  return (await Promise.race([net, late])) || saved;
}

self.addEventListener("fetch", (event) => {
  const request = event.request, url = new URL(request.url), here = new URL("./", self.location);
  if (request.method !== "GET" || url.origin !== here.origin || !url.pathname.startsWith(here.pathname)) return;
  const file = url.pathname.slice(here.pathname.length) || "index.html";
  if (file === "berea.html") event.respondWith(page(request));
  else if (file === ICON || FILES.includes(file)) {
    event.respondWith(caches.open(CACHE).then((c) => c.match(file)).then((hit) => hit || fetch(request)));
  }
});
