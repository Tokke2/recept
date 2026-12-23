#!/usr/bin/env python3
# ============================================================
# tests/test_lcp_cls.py – 🖼️ bildoptimering + LCP/CLS
# 1) og-bilder är JPG (PNG var 3× tyngre), roboten ogbilder.py
#    producerar JPG, alla meta-URL:er pekar på filer som finns
# 2) recept-omslag ≤ 350 KB (bildvakten komprimerar robotiskt)
# 3) hero-bilder: width/height (stabil layout) + fetchpriority +
#    preload (LCP), på alla 40 aktiva recept
# 4) bildvakt.py + bildvakt.yml finns och är py-kompatibla
# Kör: python3 tests/test_lcp_cls.py
# ============================================================
import glob
import os
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_lcp_cls.py')

# ── 1) og-bilder: inga PNG-filer, alla referenser → .jpg som finns ──
krav('inga PNG-filer kvar i images/og/', not glob.glob('images/og/*.png'))
og = glob.glob('images/og/*.jpg')
krav('og-bilder finns som JPG (%d st)' % len(og), len(og) >= 40)
og_jpg_stor = sum(os.path.getsize(p) for p in og) / 1024 / 1024
# 📸 FOTO-FÖRST (förslag 13): og-korten är nu receptens RIKTIGA foton
# (inte titel-kort) – ~140 kB/bild. Gränsen skyddar mot AWAY-storlekar,
# inte mot foto-kortens normalvikt.
krav('og-katalogen ≤ 12 MB (foto-kort, ~140 kB/bild)', og_jpg_stor <= 12,
     '%.1f MB' % og_jpg_stor)
og_tunga = [p for p in og if os.path.getsize(p) > 400 * 1024]
krav('ingen enskild og-bild > 400 kB', not og_tunga, str(og_tunga[:3]))

ref_trasiga, ref_png = [], []
for f in glob.glob('*.html') + glob.glob('recept/**/*.html', recursive=True) + glob.glob('ratter/*.html'):
    s = open(f, encoding='utf-8').read()
    for m in re.finditer(r'images/og/([^"\s<>]+)', s):
        ref = m.group(1)
        if ref.endswith('.png'):
            ref_png.append((f, ref)); continue
        if not os.path.exists('images/og/' + os.path.basename(__import__('urllib.parse', fromlist=['unquote']).unquote(ref))):
            ref_trasiga.append((f, ref))
krav('inga og-referenser till .png', not ref_png, str(ref_png[:4]))
krav('alla og-referenser pekar på filer som finns', not ref_trasiga, str(ref_trasiga[:4]))

# roboten producerar JPG
ob = open('.github/workflows/ogbilder.py', encoding='utf-8').read()
krav('ogbilder.py sparar JPEG (q82)', "im.save(ut, 'JPEG', quality=82" in ob)
krav('ogbilder.py skriver .jpg-filer', "images/og/' + slug + '.jpg'" in ob)
krav('ogbilder.py skriver .jpg-URL:er (quote-kodade)',
     "BAS + 'images/og/' + quote(slug) + '.jpg'" in ob)

# ── 2) recept-omslag ≤ 350 KB ──
tunga = [p for p in glob.glob('images/recept/*.jpg') if os.path.getsize(p) > 350 * 1024]
krav('inga recept-omslag > 350 KB', not tunga, str([(os.path.basename(p), os.path.getsize(p)) for p in tunga[:4]]))

# ── 3) LCP/CLS på alla aktiva recept ──
idx = [r['fil'] for r in __import__('json').load(open('json/recept-index.json', encoding='utf-8'))['recept']]
utan_wh, utan_fp, utan_preload, utan_bild = [], [], [], []
for f in idx:
    p = os.path.join('recept', f)
    s = open(p, encoding='utf-8').read()
    m = re.search(r'<img class="hero-img" src="([^"]+)"([^>]*)>', s)
    if not m:
        utan_bild.append(f); continue
    if 'width="' not in m.group(2) or 'height="' not in m.group(2):
        utan_wh.append(f)
    if 'fetchpriority="high"' not in m.group(2):
        utan_fp.append(f)
    if 'rel="preload" as="image"' not in s:
        utan_preload.append(f)
krav('alla %d aktiva recept har hero-bild' % len(idx), not utan_bild, str(utan_bild[:4]))
krav('alla hero-bilder har width/height (ingen layout-hopp/CLS)', not utan_wh, str(utan_wh[:4]))
krav('alla hero-bilder har fetchpriority="high" (LCP)', not utan_fp, str(utan_fp[:4]))
krav('alla recept preloader sin hero-bild', not utan_preload, str(utan_preload[:4]))

# ── 4) bildvakten ──
krav('bildvakt.py finns', os.path.exists('.github/workflows/bildvakt.py'))
krav('bildvakt.yml finns', os.path.exists('.github/workflows/bildvakt.yml'))
try:
    import py_compile
    py_compile.compile('.github/workflows/bildvakt.py', doraise=True)
    py_compile.compile('.github/workflows/ogbilder.py', doraise=True)
    krav('bildvakt.py + ogbilder.py kompilerar', True)
except Exception as e:
    krav('bildvakt.py + ogbilder.py kompilerar', False, str(e))

print()
if FEL:
    print('❌ %d fel i test_lcp_cls.py' % FEL)
    sys.exit(1)
print('✅ test_lcp_cls.py – bildoptimering + LCP/CLS på plats')
