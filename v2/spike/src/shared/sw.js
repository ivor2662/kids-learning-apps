const prefix = "klv2-spike:" + self.registration.scope + ":";
const version = prefix + "__VERSION__";
const assets = __ASSETS__.map(path => new URL(path, self.registration.scope).href);

self.addEventListener("install", event => {
  event.waitUntil(caches.open(version).then(cache =>
    cache.addAll(assets.map(url => new Request(url, { cache: "reload" })))));
});
self.addEventListener("activate", event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) {
      if (key.startsWith(prefix) && key !== version) await caches.delete(key);
    }
    await self.clients.claim();
  })());
});
self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET" || !assets.includes(req.url)) return;
  event.respondWith(caches.open(version).then(async c => (await c.match(req)) || fetch(req)));
});
