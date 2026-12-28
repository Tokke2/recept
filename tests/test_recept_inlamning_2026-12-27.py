#!/usr/bin/env python3
# ============================================================
# tests/test_recept_inlamning_2026-12-27.py
# ÄGARENS ORDER 2026-12-27: "Flik där användare kan skicka in
# sina egna recept till admin panelen, som ska testas innan dom
# publiceras"
# FLÖDET:
#   forslag.html (fliken 🍳 Skicka in recept)
#     → web3forms-mail +/eller GitHub-ärende (label recept-inlamning)
#     → recept-inlamning.py arkiverar ärendena i json/recept-inlamningar.json
#       (status "ny" = 🧪 Ej testad)
#     → adminpanelens 📥-flik: ✅ Markera testad (provlagat) → först DÅ
#       syns 📣 Publicera (riByggHtml → recept/<kategori>/<slug>.html)
# Kör: python3 tests/test_recept_inlamning_2026-12-27.py
# ============================================================
import json
import subprocess
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_recept_inlamning_2026-12-27.py')

# ---------- 1) användarsidan: fliken i forslag.html ----------
fs = open('forslag.html', encoding='utf-8').read()
krav('flikarna finns (💡 Förslag / 🍳 Skicka in recept)',
     'id="tabForslag"' in fs and 'id="tabRecept"' in fs and 'id="flikIde"' in fs and 'id="flikRecept"' in fs)
krav('formuläret: namn, maskin, kategori, ingredienser, steg, tips, vem',
     all(x in fs for x in ('id="fRNamn"', 'id="fRMaskin"', 'id="fRKat"', 'id="fRIng"', 'id="fRSteg"', 'id="fRTips"', 'id="fRVem"')))
krav('testa-kryssan krävs ("Jag har provlagat receptet själv")',
     'id="fRTest"' in fs and 'provlagat' in fs and 'vi publicerar bara testade recept' in fs)
krav('mallen roboten/panelen parsar: "### 📥 Recept-inlämning" med Recept/Maskin/Kategori/Inskickat av/Ingredienser/Så gör du/Tips',
     '### 📥 Recept-inlämning' in fs and '**Recept:**' in fs and '**Ingredienser:**' in fs and '**Så gör du:**' in fs)
krav('github-vägen sätter label recept-inlamning (robotens trigger)',
     "encodeURIComponent('recept-inlamning')" in fs)
krav('skickaRecept + skickaReceptGithub + web3forms-beskeden ("testas i köket")',
     'async function skickaRecept()' in fs and 'function skickaReceptGithub()' in fs
     and 'testas i köket' in fs and 'provlagats &amp; testats' in fs)
krav('flikvalet sparas (mk-forslag-flik) + kategorivalen byggs',
     "localStorage.setItem('mk-forslag-flik'" in fs and 'KATEGORIER.forEach' in fs)

# ---------- 2) roboten ----------
rj = open('.github/workflows/recept-inlamning.py', encoding='utf-8').read()
krav('robot: parar mallen med re.escape (kategori-parenteser funkar)',
     're.escape(nyckel)' in rj)
krav('robot: status "ny" = 🧪 Ej testad – publicering sker ALDRIG här',
     "'status': 'ny'" in rj and "'publicerad': ''" in rj and 'recept/' + ' ' not in rj.split('Kategorier')[0])
krav('robot: idempotent (redan arkiverad hoppas över)', 'arkiverade = {p.get' in rj and "return 'redan arkiverad', None" in rj)
krav('robot: utan mall → ingen arkivering (ingen spam-körning)',
     "return 'ingen inlämningsmall hittades', None" in rj)
krav('robot: äger ENDAST json/recept-inlamningar.json (stänger egna ärenden mjukt)',
     "FIL = 'json/recept-inlamningar.json'" in rj and 'gh issue close' in rj and '|| true' in rj)
yml = open('.github/workflows/recept-inlamning.yml', encoding='utf-8').read()
krav('yml: körs på issues/opened + dispatch, committar bara recept-inlamningar.json',
     'issues:' in yml and 'workflow_dispatch' in yml and 'git add json/recept-inlamningar.json' in yml)
r1 = subprocess.run(['python3', '.github/workflows/recept-inlamning.py'], capture_output=True, text=True, timeout=60)
krav('robotkörning (utan event) ok', r1.returncode == 0 and 'Ingen GitHub-event' in r1.stdout, r1.stderr[-150:])

# ---------- 3) databasen ----------
try:
    d = json.load(open('json/recept-inlamningar.json', encoding='utf-8'))
    krav('json/recept-inlamningar.json: giltig, _plats + tom inlamningar',
         'inlamningar' in d and d['inlamningar'] == [] and 'Ej testad' in d.get('_plats', ''))
except Exception as e:
    krav('json/recept-inlamningar.json: giltig, _plats + tom inlamningar', False, str(e))

# ---------- 4) adminpanelen: 📥-fliken ----------
adm = open('bw-admin/index.html', encoding='utf-8').read()
krav('adminpanelen: 📥 Recept-flik (data-flik="recept" + panel-recept)',
     'data-flik="recept"' in adm and 'id="panel-recept"' in adm)
krav('testkön: statusbadges 🧪 Ej testad → ✅ Testad → 📣 Publicerad',
     '🧪 Ej testad' in adm and '✅ Testad' in adm and '📣 Publicerad' in adm)
krav('SPÄRREN: 📣 Publicera renderas ENDAST för status "testad" (ska testas innan publicering)',
     "(p.status === 'testad' ? '<button type=\"button\" data-ri-publ=\"" in adm
     and "p.status !== 'testad'" in adm)
krav('klistra in från mejlet (web3forms-vägen) → samma parser → testkön',
     'id="ri-klistra"' in adm and 'function riParse' in adm and '### 📥 Recept-inlämning' in adm)
krav('riByggHtml: riktig receptfil (meta namn/emoji/beskrivning/taggar/maskiner + .machine-step + .card ol li + site.js-raden)',
     'function riByggHtml' in adm and 'recept:maskiner' in adm.split('function riByggHtml')[1]
     and 'machine-step' in adm.split('function riByggHtml')[1]
     and 'ol' in adm.split('function riByggHtml')[1]
     and 'assets/site.js' in adm.split('function riByggHtml')[1])
krav('publicering: S.save → recept/<kategori>/<slug>.html + status publicerad + fil-länk',
     "S.save('recept/' + kat + '/' + filnamn" in adm and "p.publicerad = 'recept/' + kat + '/' + filnamn" in adm)
krav('testnotering sparas vid ✅ (prompt)', 'data-ri-test' in adm and 'notering' in adm)

# ---------- 5) jsdom: kockläget opåverkat ----------
rn = subprocess.run(['node', '.jsdomtest/test_kock_beteende.js'],
                    capture_output=True, text=True, timeout=180)
krav('jsdom: kocklägets beteende fortfarande grönt', rn.returncode == 0,
     (rn.stderr or rn.stdout)[-200:])

# ---------- 6) sw ----------
import re as _re
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v319)', bool(_re.search(r'maskinkok-v(319|3[2-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_recept_inlamning_2026-12-27.py' % FEL)
    sys.exit(1)
print('✅ recept-inlämningar: flik → testkö → ✅ testad → 📣 publicera (aldrig före)')
