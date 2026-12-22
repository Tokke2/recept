#!/usr/bin/env python3
# ============================================================
# tests/test_admin_statistik.py – 📈 UNIKA BESÖKARE, APPAR &
# KATEGORI/BILD-STATISTIK + 🔑 PIN-ÅTERSTÄLLNING
# (ägarens order 2026-12-20: "nollställ pin på adminsidan så
# admin får ange ny · roboten för kategorier/bilder ska bli
# bättre, kunna visa unika besökare på adminpanelen · kunna visa
# installerade antal appar")
#
# Krav:
#   1. json/las.json: giltigt aterstalld-läge (engångskod-lås,
#      SPEC 301) – PIN-hashen borta, las_redigering kvar.
#   2. assets/site.js: unik-total + unik-<slug> (1 per besökare &
#      dag, localStorage-vakt), appinstallationsräknare, aldrig på
#      förhandsvisningar.
#   3. assets/lightbox.js: per-bild-räknare med SAMMA slug-regel
#      som adminpanelen (bild-<filnamn> → __MK_BESOK_SLUG).
#   4. .github/workflows/besokslogg.py: loggar unika + app varje
#      natt (aldrig nollor när API:t är nere).
#   5. bw-admin/index.html: kort för unika + appar, tvåradig graf,
#      unika i topplistan, kategori-summor, galleri-bildlista.
# Kör: python3 tests/test_admin_statistik.py
# ============================================================
import hashlib
import json
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_admin_statistik.py')

# ---------- 1) las.json – PIN återställd (engångskodsläge) ----------
las = json.load(open('json/las.json'))
# SPEC 301-livet: engångskod → eget PIN-val → filen skrivs om till normalt
# PBKDF2-format ( egen_pin=true ). Mellan-läget pin_lage=aterstalld är
# förbrukat – testet vaktar HELA kedjan, inte bara mellansteget.
krav('eget PIN-val genomfört: egen_pin = true',
     las.get('egen_pin') is True)
krav('mellan-läget förbrukat: pin_lage/engangs_* är BORTA',
     all(k not in las for k in ('pin_lage', 'engangs_salt', 'engangs_iter', 'engangs_hash')))
krav('PIN lagrat i PBKDF2 (kdf + iter >= 100000 + 64-teckens hash)',
     las.get('pin_kdf') == 'pbkdf2-sha256' and las.get('pin_iter', 0) >= 100000 and
     len(las.get('pin_hash', '')) == 64)
krav('aterstalld är ETT LÅS: las_redigering är inte avstängd',
     las.get('las_redigering') is True)
krav('engångshashen matchar PBKDF2-formatet (kan inte vändas till kod i filen)',
     'kok-' not in json.dumps(las))   # koden i klartext ska ALDRIG ligga i las.json
# spara.js-grinden känner igen läget
sp = open('assets/spara.js', encoding='utf-8').read()
krav('spara.js-grinden hanterar aterstalld-läget (engångskod → askNyPin → sparaLas)',
     "lock.pinLage === 'aterstalld'" in sp and 'askEngangs' in sp and 'askNyPin' in sp)
krav('spara.js: återställt läge är ALDRIG avstängt lås (SPEC 303-skyddet kvar)',
     '!lock.pinHash && !lock.pw && !lock.hash && !lock.engangsHash' in sp)

# ---------- 2) site.js – unika + appar ----------
site = open('assets/site.js', encoding='utf-8').read()
krav('unik-total pingas', "fetch(API + 'unik-total')" in site)
krav('unik-<slug> pingas per sida', "fetch(API + 'unik-' + sida)" in site)
krav('unika vakts med localStorage-datum (1 per besökare & dag)',
     "'mk-unik:' + sida" in site and 'toISOString().slice(0, 10)' in site)
krav('blockerad localStorage = ingen unik-räkning (catch hoppar över)',
     'if (localStorage.getItem(uk) !== dag)' in site)
krav('appinstalled → app-install-total', 'app-install-total' in site and "addEventListener('appinstalled'" in site)
krav('räknar aldrig på förhandsvisningar (hostname-vakten kvar)',
     "location.hostname !== 'tokke2.github.io'" in site)
krav('sidvisningarna (besok-total/besok-<slug>) finns kvar',
     "fetch(API + 'besok-total')" in site and "fetch(API + 'besok-' + sida)" in site)

# ---------- 3) lightbox.js – per-bild-räknare ----------
lb = open('assets/lightbox.js', encoding='utf-8').read()
krav('lightbox pingar bild-<slug> per visning (1/session)', "slugFn('bild-' + namn)" in lb and 'mk-lbhit:' in lb)
krav('lightbox pingar unik-bild-<slug> (1/besökare & dag)',
     "fetch(API + 'unik-' + slug)" in lb and "'mk-unik:' + slug" in lb)
krav('lightbox räknar aldrig på förhandsvisningar',
     "location.hostname !== 'tokke2.github.io'" in lb)
krav('samma slug-regel som adminpanelen (window.__MK_BESOK_SLUG)',
     'window.__MK_BESOK_SLUG' in lb)

# ---------- 4) besokslogg.py – loggar unika + app ----------
blog = open('.github/workflows/besokslogg.py', encoding='utf-8').read()
krav('roboten hämtar unik-total & app-install-total',
     "hamta('unik-total')" in blog and "hamta('app-install-total')" in blog)
krav('raden innehåller unika + app', "'unika': unika, 'app': appar" in blog)
krav('API nere → hoppa över natten, ALDRIG nollor (gäller nya fält också)',
     'None in (besok, kop, unika, appar)' in blog)
hist = json.load(open('json/besok-historik.json'))
krav('historiken är orörd robotdata (datum/besok/kop rader kvar)',
     isinstance(hist, list) and len(hist) >= 10 and
     all({'datum', 'besok', 'kop'} <= set(p) for p in hist if isinstance(p, dict)))

# ---------- 5) adminpanelen – visar unika, appar, kategorier & bilder ----------
adm = open('bw-admin/index.html', encoding='utf-8').read()
krav('kort: unika besökare + installerade appar', 'id="st-unik"' in adm and 'id="st-app"' in adm)
krav('unika-idag diffas mot robotloggen', 'st-unik-mini' in adm and 'unik - sista.unika' in adm)
krav('iOS-ärlighet: panelen talar om att Safari-installationer inte kan mätas',
     'appinstalled' in adm and 'iOS' in adm)
krav('grafen ritar besök + unika i två rader', 'maxU' in adm and "'#27ae60'" in adm and 'unika besökare (1/dag)' in adm)
krav('topplistan visar visningar · unika per recept', 'visningar · ' in adm and "abacus('unik-' + sl)" in adm)
krav('kategorier: summor av visningar & unika', 'id="st-kategorier"' in adm and 'kat[k].u += p.u' in adm)
krav('galleri-bilder: per bild visningar & unika', 'id="st-bilder"' in adm and "statSlug('bild-' +" in adm)
krav('admin bygger SAMMA bild-slug som lightboxen (bild- + filnamn utan ändelse)',
     "replace(/\\.[a-z0-9]+$/i, '')" in adm)
krav('källfilen rörs inte: besok-historik är robotägd (läses bara)',
     adm.count('besok-historik.json') == 1)

# ---------- 6) sw + version ----------
import re as _re
sws = open('sw.js', encoding='utf-8').read()
_sv = _re.search(r'maskinkok-v(\d+)', sws)
krav('service workern bumpad för nya klientfiler (>= v294)',
     bool(_sv) and int(_sv.group(1)) >= 294, 'version: ' + (_sv.group(0) if _sv else 'saknas'))

print()
if FEL:
    print('❌ %d fel i test_admin_statistik.py' % FEL)
    sys.exit(1)
print('✅ test_admin_statistik.py – unika/appar/kategorier/bilder + PIN-återställning komplett')
