#!/usr/bin/env python3
# ============================================================
# tests/test_ta_bort_recept.py – 🗑️ borttagningsroboten
# 1) robot + workflow finns, kompilerar och lyssnar på
#    repository_dispatch [ta-bort-recept] / workflow_dispatch
# 2) panelen (nytt-recept.html) har 🗑️-sektionen: lista ur
#    recept-index, bekräftelsedialog, dispatch-ordern, PIN-lås
# 3) funktionsprov på temp-kopia: stub med magic-markern
#    ( självläkningen hoppar över den ), posten ur recept-index,
#    sitemap-blocket ut, galleri-koppling rensad, sw-bump
# 4) säkerhet: ../, saknad fil och okänd fil nekas; redan
#    borttaget = idempotent (inget görs om)
# Kör: python3 tests/test_ta_bort_recept.py
# ============================================================
import importlib.util
import json
import os
import py_compile
import shutil
import sys
import tempfile

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_ta_bort_recept.py')

spec = importlib.util.spec_from_file_location(
    'ta_bort_recept', '.github/workflows/ta-bort-recept.py')
tb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tb)

# ── 1) roboten + workflown ──────────────────────────────────
try:
    py_compile.compile('.github/workflows/ta-bort-recept.py', doraise=True)
    krav('ta-bort-recept.py kompilerar', True)
except Exception as e:
    krav('ta-bort-recept.py kompilerar', False, str(e))
yml = open('.github/workflows/ta-bort-recept.yml', encoding='utf-8').read()
krav('yml lyssnar på dispatch-typen ta-bort-recept',
     'types: [ta-bort-recept]' in yml)
krav('yml har workflow_dispatch med fil-input',
     'workflow_dispatch' in yml and 'inputs:' in yml and "fil:" in yml)
krav('yml kör roboten och committar städat',
     'ta-bort-recept.py' in yml and 'git add -A recept/' in yml)
py = open('.github/workflows/ta-bort-recept.py', encoding='utf-8').read()
krav('stubben bär magic-markern (självläkningen hoppar över den)',
     "MARKER = 'STUB - receptet har flyttat'" in py)
krav('stubben är noindex + länkar till receptsamlingen',
     'name="robots" content="noindex"' in py and '/recept/recept.html' in py)

# ── 2) panelen har 🗑️-sektionen ─────────────────────────────
panel = open('bw-admin/nytt-recept.html', encoding='utf-8').read()
krav('panelen har ta-bort-sektionen med recept-lista',
     'id="taBortVal"' in panel and 'json/recept-index.json' in panel)
krav('panelen bekräftar innan ordern skickas',
     "confirm('🗑️ Ta bort" in panel)
krav('panelen kräver PIN-unlock före ordern',
     '__MK_SPARA.requireUnlock()' in panel)
krav('panelen skickar dispatch-ordern med filen',
     "event_type: 'ta-bort-recept'" in panel and 'client_payload: { fil: sel.value }' in panel)
krav('panelen talar om att roboten gör jobbet (ca 1 min)',
     'Roboten är igång' in panel)

# ── 3) funktionsprov på temp-kopia ──────────────────────────
rot = tempfile.mkdtemp(prefix='taborttest-')
os.makedirs(os.path.join(rot, 'json'))
os.makedirs(os.path.join(rot, 'recept', 'bakning'))
json.dump({'_plats': 'x', 'recept': [
    {'fil': 'bakning/kanellimpa.html', 'kategori': 'bakning'},
    {'fil': 'bakning/kaka.html', 'kategori': 'bakning'},
]}, open(os.path.join(rot, 'json', 'recept-index.json'), 'w'), ensure_ascii=False, indent=1)
open(os.path.join(rot, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset>\n'
    '  <url><loc>https://tokke2.github.io/recept/recept/bakning/kanellimpa.html</loc><lastmod>2026-12-13</lastmod></url>\n'
    '  <url><loc>https://tokke2.github.io/recept/recept/bakning/kaka.html</loc><lastmod>2026-12-13</lastmod></url>\n'
    '</urlset>\n')
json.dump({'_plats': 'x', 'bilder': [
    {'bild': 'images/galleri/a.jpg', 'recept': 'bakning/kanellimpa.html', 'text': 'x'},
    {'bild': 'images/galleri/b.jpg', 'text': 'y'},
]}, open(os.path.join(rot, 'json', 'galleri.json'), 'w'), ensure_ascii=False, indent=1)
open(os.path.join(rot, 'sw.js'), 'w', encoding='utf-8').write(
    "const VERSION = 'maskinkok-v276';\n")
open(os.path.join(rot, 'recept', 'bakning', 'kanellimpa.html'), 'w', encoding='utf-8').write(
    '<!DOCTYPE html><html lang="sv"><head><title>Kanellimpa med fyllning | x</title>'
    '<meta name="recept:namn" content="Kanellimpa med fyllning"></head>'
    '<body><h1>Kanellimpa</h1></body></html>')

ut = tb.ta_bort('bakning/kanellimpa.html', rot=rot)
stub = open(os.path.join(rot, 'recept', 'bakning', 'kanellimpa.html'), encoding='utf-8').read()
krav('stubben ersätter receptfilen och bär magic-markern',
     'STUB - receptet har flyttat' in stub[:400])
krav('stubben är noindex och innehåller receptets namn',
     'content="noindex"' in stub and 'Kanellimpa med fyllning' in stub)
krav('stubben länkar vidare till receptsamlingen',
     'href="/recept/recept.html"' in stub)
idx = json.load(open(os.path.join(rot, 'json', 'recept-index.json'), encoding='utf-8'))
krav('posten är borta ur recept-index (kaka kvar)',
     [r['fil'] for r in idx['recept']] == ['bakning/kaka.html'])
sm = open(os.path.join(rot, 'sitemap.xml'), encoding='utf-8').read()
krav('sitemap-blocket är borta (kaka kvar)',
     'kanellimpa' not in sm and 'bakning/kaka.html' in sm)
ga = json.load(open(os.path.join(rot, 'json', 'galleri.json'), encoding='utf-8'))
krav('galleri-kopplingen till receptet är rensad',
     'recept' not in ga['bilder'][0] and 'text' in ga['bilder'][0])
sw = open(os.path.join(rot, 'sw.js'), encoding='utf-8').read()
krav('sw-cachen bumpades (v276 → v277)', 'maskinkok-v277' in sw)
krav('sammanfattningen redovisar stegen',
     ut.get('stub') and ut.get('index') and ut.get('sitemap') == 1 and ut.get('galleri') == 1)

# ── 4) säkerhet & idempotens ────────────────────────────────
def nekas(fil):
    try:
        tb.ta_bort(fil, rot=rot)
        return False
    except ValueError:
        return True

krav('../-sökvägar nekas', nekas('../../sw.js'))
krav('icke-receptfiler nekas (sw.js)', nekas('sw.js'))
krav('saknade receptfiler nekas', nekas('bakning/finns-inte.html'))
ut2 = tb.ta_bort('bakning/kanellimpa.html', rot=rot)
krav('redan borttaget = idempotent (inget görs om)',
     ut2.get('redan_borttagen') is True)
sm2 = open(os.path.join(rot, 'sitemap.xml'), encoding='utf-8').read()
krav('idempotent körning ändrar inte sitemap igen', 'bakning/kaka.html' in sm2)
shutil.rmtree(rot, ignore_errors=True)

print()
if FEL:
    print('❌ %d fel i test_ta_bort_recept.py' % FEL)
    sys.exit(1)
print('✅ test_ta_bort_recept.py – ta bort recept via adminpanelen')
