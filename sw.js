// Gerado por gerar.py a partir de sw.template.js: não edite o sw.js direto.
// O domínio github.io é dividido com outros jogos: só mexe em caches com este prefixo.
const PREFIXO = "tier-list-perfumes-";
const CACHE = PREFIXO + "789b74930e";
// as fotos dos perfumes estão embutidas no index.html
const ARQUIVOS = ["./", "manifest.json", "icons/icon-192.png", "icons/icon-512.png", "icons/apple-touch-icon.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE)
    .then(c => c.addAll(ARQUIVOS.map(u => new Request(u, { cache: "reload" }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith(PREFIXO) && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// Cache primeiro: abre na hora, com ou sem internet. Uma versão nova é baixada
// em segundo plano e aparece na abertura seguinte.
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || !e.request.url.startsWith(self.registration.scope)) return;
  const chave = e.request.mode === "navigate" ? "./" : e.request;
  e.respondWith(caches.open(CACHE)
    .then(c => c.match(chave, { ignoreSearch: true }))
    .then(r => r || fetch(e.request)));
});
