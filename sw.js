/* Al Mahfuz demo - offline shell */
const CACHE = "almahfuz-v2";
const CORE = [
  "/", "/en/", "/offline/", "/en/offline/",
  "/almahfuz-law/assets/css/style.css", "/almahfuz-law/assets/js/main.js", "/almahfuz-law/assets/js/assistant.js",
  "/almahfuz-law/assets/data/kb.json", "/almahfuz-law/assets/img/logo-light.png", "/almahfuz-law/assets/img/logo-dark.png",
  "/almahfuz-law/assets/img/icon-192.png"
];
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
});
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(req, copy));
          return res;
        })
        .catch(() => caches.match(req).then((hit) => hit || caches.match("/offline/")))
    );
    return;
  }
  e.respondWith(
    caches.match(req).then((hit) => {
      if (hit) return hit;
      return fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy));
        return res;
      });
    })
  );
});
