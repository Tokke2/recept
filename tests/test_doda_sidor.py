#!/usr/bin/env python3
# ============================================================
# tests/test_doda_sidor.py – 🪦 INGA DÖDA SIDOR (ägarens order)
# Skannar ALLA sajtsidor (roten, recept/**, ratter/**) efter
# interna länkar/bilder som inte löser sig i repot. JS-mallar
# (byggs i runtime) och rot-absoluta /recept/-sökvägar (korrekta
# på live) behandlas rätt. Kollar också maskinbilderna i JSON.
# Kör: python3 tests/test_doda_sidor.py
# ============================================================
import glob
import json
import os
import re
import sys
from urllib.parse import unquote

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


ROT = os.getcwd()
SIDOR = sorted(glob.glob('*.html')
               + glob.glob('recept/**/*.html', recursive=True)
               + glob.glob('ratter/*.html'))


def mal_finns(href, fran_fil):
    """True/False om målet går att avgöra i repot; None = extern/dynamisk."""
    h = unquote(href.split('#')[0].split('?')[0])
    if not h:
        return True                      # ren #ankare redan avskilt
    if h.startswith('https://tokke2.github.io/recept/'):
        h = h[len('https://tokke2.github.io/recept/'):]
        mal = os.path.join(ROT, h)
    elif h.startswith('http'):
        return None                      # extern länk – inte vår koll
    elif h.startswith('/recept/'):
        mal = os.path.join(ROT, h[len('/recept/'):])   # live: sajtroten = /recept/
    elif h.startswith('/'):
        mal = os.path.join(ROT, h.lstrip('/'))
    else:
        mal = os.path.normpath(os.path.join(os.path.dirname(fran_fil), h))
    if h.endswith('/'):
        mal = os.path.join(mal, 'index.html') if os.path.isdir(mal) else mal + 'index.html'
    return os.path.exists(mal)


def skanna():
    döda = []
    for fil in SIDOR:
        html = open(fil, encoding='utf-8').read()
        # JS-backtick-mallar bygger sidor för ANDRA mappar (t.ex.
        # byggRattSida → ratter/) – de är inte statiska länkar.
        chunker = html.split('`')
        statiskt = ''.join(chunker[i] for i in range(0, len(chunker), 2))
        for m in re.finditer(r'(?:href|src)="([^"]+)"', statiskt):
            href = m.group(1)
            if href.startswith('#'):
                continue
            if href.startswith('https://api.qrserver.com') or href.startswith('https://www.w3.org'):
                continue
            if '${' in href or "' +" in href:
                continue                 # JS-mall – byggs i runtime
            if mal_finns(href, fil) is False:
                döda.append((fil, href))
    return döda


print('test_doda_sidor.py')

döda = skanna()
krav('0 döda interna länkar/bilder på %d sidor' % len(SIDOR),
     not döda, 'döda: %s' % döda[:10])

# maskinbilderna (maskindatabas-korten)
saknade_bilder = []
for f in glob.glob('json/maskiner/*.json'):
    d = json.load(open(f, encoding='utf-8'))
    b = d.get('bild')
    if b and not os.path.exists(b):
        saknade_bilder.append((os.path.basename(f), b))
krav('alla maskiners bildfiler finns', not saknade_bilder,
     'saknas: %s' % saknade_bilder)

# recept-index pekar bara på filer som finns
idx = json.load(open('json/recept-index.json', encoding='utf-8'))['recept']
saknade_rec = [r['fil'] for r in idx if not os.path.exists(os.path.join('recept', r['fil']))]
krav('alla %d recept i indexet finns som filer' % len(idx), not saknade_rec)

# sitemap pekar bara på filer som finns
sm = open('sitemap.xml', encoding='utf-8').read()
lok = [u.replace('https://tokke2.github.io/recept/', '') for u in re.findall(r'<loc>([^<]+)</loc>', sm)]
saknade_sm = [u for u in lok if u and not os.path.exists(unquote(u))]
krav('alla %d sitemap-adresser finns som filer' % len(lok), not saknade_sm,
     'saknas: %s' % saknade_sm[:6])

# 404-sidan bjuder vidare fel-skrivna admin-adresser till den hemliga panelen
fyra = open('404.html', encoding='utf-8').read()
krav('404.html vidarebefordrar bw-admin-adresser (t.ex. index.html/bw-admin)',
     "p.indexOf('bw-admin')" in fyra and "location.replace(mal)" in fyra)
krav('vidarebefordran pekar på /recept/bw-admin/ (panelen är PIN-låst som vanligt)',
     "'/recept/bw-admin/'" in fyra)

print()
if FEL:
    print('❌ %d fel i test_doda_sidor.py' % FEL)
    sys.exit(1)
print('✅ test_doda_sidor.py – inga döda sidor')
