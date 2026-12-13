// Mínimo para que el cel ofrezca "Instalar app". Siempre pide datos frescos; sin internet muestra lo último guardado.
self.addEventListener("install", e => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => {
    const c = r.clone(); caches.open("tablero").then(k => k.put(e.request.url.split("?")[0], c)); return r;
  }).catch(() => caches.match(e.request.url.split("?")[0])));
});
