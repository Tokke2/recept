#!/usr/bin/env python3
# ============================================================
# tests/test_admin_pwa_2026-12-24.py
# – 📲 Adminpanelen som EGEN PWA-mobilapp (ägarens fråga 2026-12-24:
#   "har adminpanelen sin egen PWA mobil app?") + 📷 ta bild från
#   kokböcker och klistra in
# · bw-admin/sw.js: egen SW (network-first, offline-skal; aldrig
#   cachea POST/GitHub-API/json), registreras i båda admin-sidorna
# · manifest.json: genväg "📷 Receptfoto" → nytt-recept.html?imp2=1
# · nytt-recept.html: manifest-länk + theme-color + apple-touch,
#   ?imp2=1 auto-öppnar importrutan
# · imp2: kamera + filväljare + KLIPPBRÄDA (paste) + dra-och-släpp
#   → imp2Valda med miniatyrer + ✕, skickar till receptroboten
# Kör: python3 tests/test_admin_pwa_2026-12-24.py
# ============================================================
import json
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_admin_pwa_2026-12-24.py')

# ---------- 1) egen service worker ----------
s = open('bw-admin/sw.js', encoding='utf-8').read()
krav('bw-admin/sw.js finns med egen cache (mk-admin-v)', 'mk-admin-v' in s)
krav('NETWORK-FIRST (alltid färsk online)', 'fetch(req)' in s and 'caches.match(req)' in s)
krav('offline-skal (fallback till index.html)', "caches.match('./index.html')" in s)
krav('POST/PUT röras aldrig', "req.method !== 'GET'" in s)
krav('api.github.com aldrig cacheas', "u.hostname === 'api.github.com'" in s)
krav('.json aldrig cacheas (data alltid färsk)', "u.pathname.endsWith('.json')" in s)
krav('cachning bara same-origin (skopet styrs av registreringsvägen)', 'u.origin === location.origin' in s)

idx = open('bw-admin/index.html', encoding='utf-8').read()
nytt = open('bw-admin/nytt-recept.html', encoding='utf-8').read()
krav('index.html registrerar sw.js', "navigator.serviceWorker.register('sw.js')" in idx)
krav('nytt-recept.html registrerar sw.js', "navigator.serviceWorker.register('sw.js')" in nytt)

# ---------- 2) manifest + genväg ----------
m = json.load(open('bw-admin/manifest.json'))
krav('manifest: standalone + ikoner + scope ./',
     m.get('display') == 'standalone' and len(m.get('icons', [])) >= 2 and m.get('scope') == './')
krav('manifest: genväg "Receptfoto" → nytt-recept.html?imp2=1',
     any(s.get('url') == './nytt-recept.html?imp2=1' for s in m.get('shortcuts', [])),
     str([s.get('url') for s in m.get('shortcuts', [])]))
krav('nytt-recept.html: manifest + theme-color + apple-touch',
     '<link rel="manifest" href="manifest.json">' in nytt and
     '<meta name="theme-color" content="#2c3e50">' in nytt and
     '<link rel="apple-touch-icon" href="ikon-192.png">' in nytt)

# ---------- 3) ?imp2=1 auto-öppnar importrutan ----------
krav('?imp2=1 öppnar importrutan direkt', "get('imp2') === '1'" in nytt and 'openImp2()' in nytt)

# ---------- 4) ta bild från kokböcker och klistra in ----------
krav('kameraväljare kvar (fota kokboken)', 'capture="environment"' in nytt and 'id="imp2Fil"' in nytt)
krav('klistra in: paste-lyssnare (Ctrl+V / långtryck)',
     "document.addEventListener('paste'" in nytt and 'clipboardData' in nytt)
krav('dra in: dragover + drop på rutan', "'dragover', 'dragenter'" in nytt and "addEventListener('drop'" in nytt)
krav('urklipps-poster → getAsFile()', "f.kind === 'file'" in nytt and 'getAsFile()' in nytt)
krav('samlade bilder i imp2Valda + miniatyrer + ✕',
     'imp2Valda' in nytt and 'imp2RitaPrev' in nytt and 'data-rm' in nytt and 'id="imp2Prev"' in nytt)
krav('skicka använder imp2Valda (alla källor)', 'var filer = imp2Valda.slice();' in nytt)
krav('samma fil kan väljas igen (input.value nollställs)', "this.value = '';" in nytt)
krav('rutan förklarar alla tre sätten', 'klistra in med Ctrl+V' in nytt and 'dra in' in nytt)

# ---------- 5) bottnar i receptroboten (oförändrade) ----------
krav('bildjobb → recept-inkorg + recept-import.json',
     'recept-inkorg/' in nytt and "'json/recept-import.json'" in nytt and "typ: 'bild'" in nytt)
rp = open('.github/workflows/receptimport.py', encoding='utf-8').read()
krav('receptroboten OCR:ar bilderna (swe+eng)', "lang='swe+eng'" in rp)

# ---------- 6) sw ----------
sw = open('sw.js', encoding='utf-8').read()
krav('root-sw bumpad (>= v305)', bool(re.search(r'maskinkok-v(30[5-9]|3[1-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_admin_pwa_2026-12-24.py' % FEL)
    sys.exit(1)
print('✅ test_admin_pwa_2026-12-24.py – admin-PWA + klistra in från kokböcker komplett')
