/* Al Mahfuz demo - offline shell */
const CACHE = "almahfuz-v3-b34bfc5a";
const CORE = [
  "/", "/en/", "/offline/", "/en/offline/",
  "/almahfuz-law/assets/css/style.css", "/almahfuz-law/assets/js/main.js", "/almahfuz-law/assets/js/assistant.js",
  "/almahfuz-law/assets/data/kb.json", "/almahfuz-law/assets/img/logo-light.png", "/almahfuz-law/assets/img/logo-dark.png",
  "/almahfuz-law/assets/img/icon-192.png"
];

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => Promise.all(CORE.map((u) => c.add(u).catch(() => null))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

/* a page request is anything that wants a document: navigate, document
   destination, an HTML accept header, or a directory/HTML path */
function isPage(req) {
  if (req.mode === "navigate" || req.destination === "document") return true;
  const accept = req.headers.get("accept") || "";
  if (accept.indexOf("text/html") !== -1) return true;
  let path = "";
  try { path = new URL(req.url).pathname; } catch (err) { return false; }
  return path.endsWith("/") || path.endsWith(".html");
}

function offlineFallback(req) {
  let path = "";
  try { path = new URL(req.url).pathname; } catch (err) { path = "/"; }
  const english = path.indexOf("/en/") === 0;
  return caches.match(english ? "/en/offline/" : "/offline/").then((hit) => hit || caches.match("/offline/"));
}

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;

  if (isPage(req)) {
    /* network first on every page route: a new deploy shows up on the next load */
    e.respondWith(
      fetch(req, { cache: "no-store" })
        .then((res) => {
          if (res && res.status === 200 && res.type === "basic") {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => caches.match(req).then((hit) => hit || offlineFallback(req)))
    );
    return;
  }

  /* everything else: cache first, refreshed in the background */
  e.respondWith(
    caches.match(req).then((hit) => {
      const network = fetch(req)
        .then((res) => {
          if (res && res.status === 200 && res.type === "basic") {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => hit);
      return hit || network;
    })
  );
});

self.addEventListener("message", (e) => {
  if (e.data === "skip-waiting") self.skipWaiting();
});
