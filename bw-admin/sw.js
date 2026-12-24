/* ============================================================
   PLATS: /bw-admin/sw.js
   🕵️ MK ADMIN – EGEN SERVICE WORKER (ägarens fråga 2026-12-24:
   "har adminpanelen sin egen PWA mobil app?") – gör adminpanelen
   INSTALLERBAR som app på mobilen (Android/iOS-dela-till-hemskärm).
   · NETWORK-FIRST: online hämtas ALLTID färskt ("adminpanelen
     cacheas aldrig" – ägarregeln respekteras; cachen är bara
     fallback NÄR nätet är borta, offline-skal så appen öppnas)
   · ALDRIG cachas: icke-GET, api.github.com (PIN/GitHub-sparningar)
     och .json (data ska alltid vara färsk – köer, utkast, listor)
   · Skop: endast /bw-admin/ – publika sajten har sin egen sw.js
   ============================================================ */
var C_NAME = 'mk-admin-v1';
var SKAL = ['./', './index.html', './nytt-recept.html', './manifest.json',
            './ikon-192.png', './ikon-512.png', '../assets/spara.js'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(C_NAME).then(function (c) { return c.addAll(SKAL); })
    .then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== C_NAME; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;                      // POST/PUT (GitHub-sparning) aldrig röras
  var u = new URL(req.url);
  if (u.hostname === 'api.github.com') return;           // nyckel/data-svar aldrig cacheas
  if (u.pathname.endsWith('.json') || u.pathname.indexOf('/json/') !== -1) return;  // data = alltid färsk
  e.respondWith(
    fetch(req).then(function (res) {
      if (res && res.ok && u.origin === location.origin) {
        var kopia = res.clone();
        caches.open(C_NAME).then(function (c) { c.put(req, kopia); });
      }
      return res;
    }).catch(function () {
      return caches.match(req).then(function (m) {
        return m || caches.match('./index.html');
      });
    })
  );
});
