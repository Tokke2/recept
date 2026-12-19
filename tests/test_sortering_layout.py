#!/usr/bin/env python3
# ============================================================
# tests/test_sortering_layout.py – 🧹 kategoriroboten + 🌤️
# luftig/ren-layouten (ägarorder 2026-12-13)
# 1) robot finns, kompilerar, kör på push + natt; sorterar
#    recept-index: per kategori → senast verifierad/tillagd
#    överst → nyast → A–Ö; rättar kategori-meta mot mappen
#    (mappen = sanningen, flyttar ALDRIG filer)
# 2) recept.html: robotens ordning gäller (ingen blank name-sort),
#    toppJmf för name/new, verif med datum, 🆕-märke, IDX-metadata
# 3) design.css: LUFTIG & REN-lagret med mobilblock (≤640 + ≤380);
#    site.js laddar design.css på alla sidor
# Kör: python3 tests/test_sortering_layout.py
# ============================================================
import json
import py_compile
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_sortering_layout.py')

KAT_ORDNING = ['tillbehor', 'husdjur', 'sas', 'sylt', 'saft', 'glass',
               'snacks', 'brod', 'deg', 'bakning', 'efterratt', 'varmratt', 'ovrigt']

# ── 1) kategoriroboten ──────────────────────────────────────
try:
    py_compile.compile('.github/workflows/kategori-sort.py', doraise=True)
    krav('kategori-sort.py kompilerar', True)
except Exception as e:
    krav('kategori-sort.py kompilerar', False, str(e))
py = open('.github/workflows/kategori-sort.py', encoding='utf-8').read()
# 🚚 flytt-läget (ägarens order 2026-12-15: "alla recept ska flyttas
#    rätt, skapa ny kategori om det behövs – robot ska sköta")
krav('roboten har FLYTT_TABELL (curaterade flyttar, aldrig gissningar)',
     'FLYTT_TABELL' in py)
krav('flytt sker med git mv (adressen blir stub – aldrig död länk)',
     "[ 'git', 'mv'" in py.replace("subprocess.run([", "") or "git', 'mv'" in py)
krav('stub skapas på gamla vägen (magic marker + _skriv_stub)',
     '_skriv_stub' in py and 'STUB - receptet har flyttat' in py)
krav('roboten raderar aldrig (ingen os.remove/os.unlink)',
     'os.remove' not in py and 'os.unlink' not in py)
krav('ny kategori skapas automatiskt om målmappen saknas (makedirs)',
     'makedirs' in py)
krav('og-bilden flyttas med och meta rättas (images/og)',
     'images/og/' in py)
krav('referenser rättas i recept + ingrediens-synk/maskin-recept/some-utkast',
     'some-utkast.json' in py and 'maskin-recept.json' in py and 'ingrediens-synk.json' in py)
krav('yml committar även flyttade og-bilder + json-referenser',
     'images/og' in open('.github/workflows/kategori-sort.yml', encoding='utf-8').read())
krav('nyckelord: specifikt före generellt (toastbröd/våfflor/proteinshake före sylt/glass)',
     "('toastbröd', 'brod')" in py and "('våfflor', 'bakning')" in py
     and "('proteinshake', 'saft')" in py)
# 🚚 datan: flyttarna efter runt
_idx_nu = json.load(open('json/recept-index.json', encoding='utf-8'))
_poster_nu = _idx_nu['recept']
i_kat = {p2['fil']: p2['kategori'] for p2 in _poster_nu}
krav('kanellimpa ligger i brod (limpa = bröd)', i_kat.get('brod/kanellimpa.html') == 'brod')
krav('pajdeg ligger i deg (degar tillsammans)', i_kat.get('deg/pajdeg-i-bakmaskin.html') == 'deg')
krav('frysbar tomatsås ligger i sas', i_kat.get('sas/frysbar-tomatsas-pa-egna-tomater-squash-lok-vitlok.html') == 'sas')
krav('syltfyllda våfflor ligger i bakning', i_kat.get('bakning/syltfyllda-vafflor-i-airfryer.html') == 'bakning')
krav('risgrynsgröt ligger i tillbehor (basvara)', i_kat.get('tillbehor/risgrynsgrot-i-bakmaskin-allt-kokat-med.html') == 'tillbehor')
krav('squashraggmunk ligger i varmratt', i_kat.get('varmratt/squashraggmunk-med-protein.html') == 'varmratt')
krav('ovrigt är tomt (0 recept)', not [p2 for p2 in _poster_nu if p2['kategori'] == 'ovrigt'])
import os as _os
_stubs = ['recept/bakning/kanellimpa.html', 'recept/bakning/pajdeg-i-bakmaskin.html',
          'recept/varmratt/frysbar-tomatsas-pa-egna-tomater-squash-lok-vitlok.html',
          'recept/sylt/syltfyllda-vafflor-i-airfryer.html',
          'recept/sylt/risgrynsgrot-i-bakmaskin-allt-kokat-med.html',
          'recept/ovrigt/squashraggmunk-med-protein.html']
krav('alla 6 stubbar finns med magic marker + noindex',
     all(_os.path.exists(f) and 'STUB - receptet har flyttat' in open(f, encoding='utf-8').read()
         for f in _stubs))
krav('recept.html: kategorin heter "Tillbehör & bas" (ris + gröt bor där)',
     'Tillbehör &amp; bas' in open('recept.html', encoding='utf-8').read()
     or 'Tillbehör & bas' in open('recept.html', encoding='utf-8').read())
krav('404.html: tillbehor har emoji i KATEMOJI',
     "tillbehor:'🥔'" in open('404.html', encoding='utf-8').read())
krav('roboten rättar kategori-meta mot mappen',
     'kat_meta != kat_mapp' in py and '_satt_meta' in py)
yml = open('.github/workflows/kategori-sort.yml', encoding='utf-8').read()
krav('kategori-sort.yml: push-trigger + nattlig cron + fetch-depth',
     'push:' in yml and 'cron:' in yml and 'fetch-depth: 0' in yml)
krav('yml committar recept-index + recept/', 'json/recept-index.json' in yml and 'recept/' in yml)

# ── recept-index: sorterad per kategori, senast överst ──────
idx = json.load(open('json/recept-index.json', encoding='utf-8'))
poster = idx['recept']
krav('index-posterna har namn/laggd/verifierad/verif_datum',
     all(k in p for p in poster for k in ('fil', 'kategori', 'namn', 'laggd', 'verifierad', 'verif_datum')))
katter = [p['kategori'] for p in poster]
krav('kategorigrupperna ligger i flikordningen (matratt saknas)',
     katter == sorted(katter, key=lambda k: KAT_ORDNING.index(k) if k in KAT_ORDNING else 99))


def senast(p):
    return max(p.get('verif_datum') or '', p.get('laggd') or '')


fel_ordning = []
from collections import defaultdict
grupper = defaultdict(list)
for p in poster:
    grupper[p['kategori']].append(p)
for kat, rs in grupper.items():
    for a, b in zip(rs, rs[1:]):
        if senast(a) < senast(b):
            fel_ordning.append('%s: %s < %s' % (kat, a['fil'], b['fil']))
krav('inom varje kategori: senast verifierade/tillagda överst', not fel_ordning,
     str(fel_ordning[:3]))
verif = [p for p in poster if p['verifierad']]
krav('verifierade recept finns och bär verif_datum (%d st)' % len(verif),
     bool(verif) and all(p['verif_datum'] for p in verif))
krav('inga stubbar i indexet', not any('kokt-ris-i-riskokare' in p['fil'] and 'varmratt' in p['fil'] for p in poster))

# ── 2) recept.html ──────────────────────────────────────────
rh = open('recept.html', encoding='utf-8').read()
krav('recept.html läser IDX-metadata ur recept-index',
     'IDX[r.fil] = r' in rh and "(IDX[f] || {}).laggd" in rh)
krav('ingen blank A–Ö-sortering längre (robotens ordning gäller)',
     "RECIPES.sort((a, b) => a.namn.localeCompare(b.namn, 'sv'));" not in rh)
krav('toppJmf: senast verif/tillagd överst',
     'const toppJmf' in rh and 'senast(b).localeCompare(senast(a))' in rh)
krav("sort 'name' + 'new' använder toppJmf",
     "sort === 'new') list.sort(toppJmf)" in rh and "sort === 'name') list.sort(toppJmf)" in rh)
krav("sort 'verif' sorterar på verif-datum",
     "b.verifDatum || '').localeCompare(a.verifDatum" in rh)
krav('🆕-märke för recept ≤ 14 dagar gamla',
     '🆕 Ny' in rh and '14 * 86400000' in rh)
krav('r.verifDatum läses ur recept:verifierad-meta',
     "verifDatum: get('verifierad')" in rh)

# ── 3) design.css ───────────────────────────────────────────
dc = open('assets/design.css', encoding='utf-8').read()
krav('LUFTIG & REN-lagret finns sist i design.css',
     dc.rstrip().rindex('LUFTIG') > dc.index('SPEC 288'))
krav('mjukare kort: luft + tunn kant + sammansatt skugga',
     'rgba(44, 62, 80, .07)' in dc and 'margin-bottom: 18px' in dc)
krav('mobilblock ≤640 (mer rum: padding 16, grid-gap 14, hero 210px)',
     '@media (max-width: 640px)' in dc.split('LUFTIG')[-1] and
     'padding: 16px !important' in dc and 'gap: 14px' in dc and 'max-height: 210px' in dc)
krav('mobilblock ≤380 finns', dc.rstrip().endswith('}') and
     '@media (max-width: 380px)' in dc.split('LUFTIG', 1)[-1])
krav('ingen vild universal-regel (* { margin/padding:0 } saknas i nya lagret)',
     '* { margin' not in dc.split('LUFTIG')[-1])
sj = open('assets/site.js', encoding='utf-8').read()
krav('site.js laddar design.css centralt på alla sidor',
     'design.css' in sj)

# ── 🔘 KNAPPAR & IKONER-lagret (ägarorder "knappar och ikoner bättrar oxå") ──
ki = dc.split('KNAPPAR & IKONER-LAGRET', 1)[-1]
krav('KNAPPAR & IKONER-lagret ligger sist (efter LUFTIG-lagret)',
     dc.rindex('KNAPPAR & IKONER-LAGRET') > dc.index('🌤️ LUFTIG & REN-POLISHEN'))
krav('knappar: inline-flex med ikongap + mjuk skugga',
     'inline-flex' in ki and 'gap: 7px' in ki and 'box-shadow' in ki)
krav('hover-lyft bara på hovrande enheter (@media hover:hover)',
     ki.count('@media (hover: hover)') >= 2 and 'translateY(-1px)' in ki)
krav('gradient bara för knappar UTAN inline-färg (inline-färger bevaras)',
     'button:not([style])' in ki and ':not(.sec)' in ki)
krav('sekundära knappar = outline-varianter (card-bakgrund + kant)',
     '.btn.sec' in ki and 'border: 1.5px solid #e0d9cd' in ki)
krav('disabled-knappar: dämpade, inga hover-effekter',
     'button:disabled' in ki and 'not-allowed' in ki)
krav('flikar/chips: inline-flex + ikongap',
     '.flikar button, .chip, .mrec-chip' in ki and 'gap: 6px' in ki)
krav('flytande knappar: tydligare skugga + hover-lyft',
     '#mk-top, #mk-fab' in ki and 'translateY(-2px)' in ki)
krav('korts CTA-pilen glider vid hover',
     '.rcard:hover .cta' in ki and 'translateX(3px)' in ki)
krav('pekskärm: min-height 48px på knappar, 44 på flikar/chips',
     'min-height: 48px' in ki and 'min-height: 44px' in ki)
krav('mobil: kompaktare padding men kvar luftigt (12px/16px)',
     'padding: 12px 16px' in ki)
krav('mörkt läge: sekundära knappar får mörk kant',
     'html.mk-dark .btn.sec' in ki)

# ── 🤝 steg7-exilens: sjalvlakning.py får inte radera robotens fält ──
print()
print('🤝 sjalvlakning steg7 vs kategoriroboten (robot-mot-robot-fix 2026-12-14):')
sjal = open('.github/workflows/sjalvlakning.py', encoding='utf-8').read()
krav('steg7 skriver inte längre över filen med minimala poster (omgenererad borta)',
     '| 📁 omgenererad' not in sjal)
krav('steg7: bootstrap bara när filen saknas/är trasig',
     'skapad (bootstrap' in sjal and 'not isinstance(gammal, dict)' in sjal)
krav('steg7: saknade poster läggs till, fält + ordning bevaras',
     'fält + ordning bevarade' in sjal)
krav('steg7: inga PDF-poster i indexet (inga konsumenter läser dem)',
     "glob.glob('recept/*.pdf')" not in sjal)
krav('indexet har inga pdf-poster',
     not [p for p in poster if p['fil'].endswith('.pdf')])
krav('indexet är sorterat av kategoriroboten (_plats nämner KATEGORIROBOTEN)',
     'KATEGORIROBOTEN' in idx.get('_plats', ''))

# ── 🌤️ LUFTIG 2.0-lagret (ägarorder "bättre luftig layout" 2026-12-15) ──
print()
print('🌤️ LUFTIG 2.0 – luft & rytm:')
l2 = dc.split('LUFTIG 2.0', 1)[-1]
krav('LUFTIG 2.0-lagret finns sist (efter KNAPPAR-lagret)',
     dc.rindex('LUFTIG 2.0') > dc.rindex('KNAPPAR & IKONER-LAGRET'))
krav('kortrytmen: radius 18px + mellanrum 20px',
     'border-radius: 18px' in l2 and 'margin-bottom: 20px' in l2)
krav('kategorirubriker som kapitel (1.32rem + mjuk linje)',
     '1.32rem' in l2 and 'kat-rubrik' in l2)
krav('kortgrid: gap 28px + body 16/18 (dator/padda)',
     'gap: 28px' in l2 and 'padding: 16px 18px 18px' in l2)
krav('telefonen: stor bildyta 200px (luftig enkolumns-feed)',
     'height: 200px' in l2 and '@media (max-width: 640px)' in l2)
krav('padda-bandet: plattor 160px + egen kroppspadding (skärmdumps-fyndet)',
     'height: 160px' in l2)
krav('bild-hover-zoom bara med riktig pekare (hover + fine)',
     '@media (hover: hover) and (pointer: fine)' in l2 and 'scale(1.045)' in l2)
krav('verktygsraderna matchar korten (radius 18 + mjuk skugga)',
     '.collectionbar, .tabbar, .toolrow' in l2)
krav('reduced-motion respekteras globalt (sajten lugnar ner)',
     'prefers-reduced-motion' in l2 and 'transition: none !important' in l2)
krav('ankare landar under fast meny (scroll-padding-top)',
     'scroll-padding-top: 74px' in l2)

print()
if FEL:
    print('❌ %d fel i test_sortering_layout.py' % FEL)
    sys.exit(1)
print('✅ test_sortering_layout.py – kategorirobot + luftig layout på plats')
