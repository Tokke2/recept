#!/usr/bin/env python3
# ============================================================
# tests/test_forslag_batch_2026-12-24.py
# – ÄGARENS VAL 2026-12-24 av "mer förslag": punkterna 1,2,4,6,7,8
#   (5 = frysetiketter fanns redan: assets/etikett.js)
# 1. 🍽️ 👥 Portioner-inmatning i skala.js sats-dialog
# 2. 🤖 Kylskåps-läget: bygg-ingredienser.py + ingrediens-index.yml +
#    json/recept-ingredienser.json (41 recept) + UI på recept.html
# 4. 🔗 QR-kort per recept: assets/qrkort.js + ?kock=1 auto-öppning
#    i recept.js (qrserver-QR → mobilen öppnar kockläget)
# 6. 📈 Prisgraf i adminpanelens Statistik-flik (SVG ur prishistorik)
# 7. 🗣️ Fler röstkommandon i kockläget: "timer 5 minuter" (egna
#    minuter), "tid kvar" (svarar med uppläsning), "stoppa timern"
# 8. 📅 Lagat-kalender: lokal datum-logg i betyg.js + lagat-kalender.html
# Kör: python3 tests/test_forslag_batch_2026-12-24.py
# ============================================================
import json
import re
import subprocess
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_forslag_batch_2026-12-24.py')

# ---------- 1) 👥 PORTIONER i sats-dialogen (skala.js) ----------
sk = open('assets/skala.js', encoding='utf-8').read()
krav('dialog: "👥 Portioner"-inmatning (sk-portioner)',
     "id=\"sk-portioner\"" in sk and "id=\"sk-portioner-ok\"" in sk)
krav('läser receptets portionsantal ur recept:portioner',
     "meta[name=\"recept:portioner\"]" in sk)
krav('faktor = N / origPor → applicera + stäng', 'applicera(n / origPor)' in sk and 'skPor.addEventListener' in sk)
krav('öppning med aktiv faktor visar redan skalat antal', 'Math.round(origPor * faktor)' in sk)

# ---------- 2) 🤖 KYLSKÅPS-LÄGET ----------
rb = open('.github/workflows/bygg-ingredienser.py', encoding='utf-8').read()
krav('robot: läser data-namn + fallback vanliga tabeller (Ingrediens/Råvara/Vara)',
     'data-namn' in rb and 'Råvara|Vara' in rb)
krav('robot: mängdmönster huggar stegrader (MANGD_RE)', 'MANGD_RE' in rb and 'efter smak' in rb)
r = subprocess.run([sys.executable, '.github/workflows/bygg-ingredienser.py'],
                   capture_output=True, text=True)
krav('roboten kör felfritt', r.returncode == 0, r.stderr[-120:])
try:
    d = json.load(open('json/recept-ingredienser.json', encoding='utf-8'))
    krav('json/recept-ingredienser.json: minst 41 recept (42 med proteinsockerkakan)', (d.get('antal') or 0) >= 41, str(d.get('antal')))
    lok = [x for x in d['recept'] if 'lokbrod' in x['fil']]
    krav('exempel: lökbröd har ingredienslista', lok and len(lok[0]['ings']) >= 5)
except Exception as e:
    krav('json/recept-ingredienser.json läsbar', False, str(e))
y = open('.github/workflows/ingrediens-index.yml', encoding='utf-8').read()
krav('yml: triggas på recept/** + manuellt + commit av indexet',
     "paths: ['recept/**'" in y and 'workflow_dispatch' in y and 'recept-ingredienser.json' in y)
rh = open('recept.html', encoding='utf-8').read()
krav('recept.html: 🤖 Kylskåp-knapp + modal (kylBg)',
     'id="kylBtn"' in rh and "modal.id = 'kylBg'" in rh and 'kylVaror' in rh)
krav('recept.html: varor ur json/ingredienser.json (90 st) + matchning mot indexet',
     "fetch('json/ingredienser.json?x='" in rh and "fetch('json/recept-ingredienser.json?x='" in rh)
krav('recept.html: urvalet sparas (mk-kylskap) + sortering på andel hemma',
     "localStorage.setItem('mk-kylskap'" in rh and 'b.hemma / b.total' in rh)
krav('recept.html: visar "saknar: …" + % + länkar recepten', 'saknar: ' in rh and 'varor hemma (' in rh)

# ---------- 4) 🔗 QR-KORT + ?kock=1 ----------
qr = open('assets/qrkort.js', encoding='utf-8').read()
krav('qrkort.js: QR ur api.qrserver.com med ?kock=1-mål',
     'api.qrserver.com' in qr and '%3Fkock%3D1' in qr.replace('?kock=1', '%3Fkock%3D1') or '?kock=1' in qr)
krav('qrkort.js: kort före footern + no-print + onerror-dölj',
     "querySelector('footer')" in qr and 'no-print' in qr and "onerror" in qr)
st = open('assets/site.js', encoding='utf-8').read()
krav('site.js laddar qrkort.js på receptsidor', "'qrkort.js'" in st)
rj = open('assets/recept.js', encoding='utf-8').read()
krav('recept.js: ?kock=1 öppnar kockläget direkt', "get('kock') === '1'" in rj and 'open()' in rj)

# ---------- 6) 📈 PRISGRAF (adminpanelen) ----------
adm = open('bw-admin/index.html', encoding='utf-8').read()
krav('statistik: "📈 Prisutveckling (varu-DB)"-kort (pg-vara + SVG)',
     'pg-vara' in adm and 'pg-graf' in adm and '<svg' in adm)
krav('läser json/prishistorik.json + visar nu/min/max/ändring %',
     '../json/prishistorik.json' in adm and 'ändring' in adm and ' hög: ' in adm)
krav('initieras när Statistik-fliken öppnas', "[data-flik=\"statistik\"]" in adm and 'prisgrafInit' in adm)

# ---------- 7) 🗣️ FLER RÖSTKOMMANDON ----------
krav('"timer 5 minuter" → startTimer(min*60)', "startTimer(min * 60, 'Timer ' + min + ' min')" in rj)
krav('"tid kvar" → svarar med minuter+sekunder', 'tid kvar' in rj and 'sekunder kvar på' in rj)
krav('"stoppa timern" → stopAllaTimers', 'stopAllaTimers(); blink(' in rj)
krav('hjälptexten visar nya kommandona', 'timer 5 minuter' in rj and 'tid kvar' in rj)

# ---------- 8) 📅 LAGAT-KALENDERN ----------
bg = open('assets/betyg.js', encoding='utf-8').read()
krav('betyg.js: notering loggas MED DATUM till mk-lagat-logg',
     "localStorage.getItem('mk-lagat-logg'" in bg and "d: idag, f: FILE" in bg)
kal = open('lagat-kalender.html', encoding='utf-8').read()
krav('lagat-kalender.html: månadsvy (rutnat 7 kolumner + prev/next)',
     'kalRutnat' in kal and 'kalPrev' in kal and 'kalNext' in kal and 'repeat(7,1fr)' in kal)
krav('kalender: läser mk-lagat-logg + länkar recepten + månad/total-stat',
     "localStorage.getItem('mk-lagat-logg'" in kal and "recept/' + fil" in kal and 'kalTotal' in kal)
krav('recept.html: länk till kalendern i verktygsraden',
     'href="lagat-kalender.html"' in rh and '📅 Lagat-kalender' in rh)

# ---------- 9) sw ----------
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v307)', bool(re.search(r'maskinkok-v(30[7-9]|3[1-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_forslag_batch_2026-12-24.py' % FEL)
    sys.exit(1)
print('✅ test_forslag_batch_2026-12-24.py – förslag 1,2,4,6,7,8 komplett (5 fanns: etikett.js)')
