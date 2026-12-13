#!/usr/bin/env python3
# ============================================================
# tests/test_seo_ai.py – 🔍 SEO & AI-synlighet ("nr 1 på Google,
# Bing & AI" – tekniska grunden)
# 1) ALLA aktiva recept har Recipe-JSON-LD med namn, ingredienser,
#    steg, url & bild (Google rich results + AI-fakta)
# 2) llms.txt + llms-full.txt (AI-crawlernas markdown-fakta)
#    täcker alla recept & maskiner
# 3) robots.txt: Sitemap + uttryckligt AI-robot-välkomnande
# 4) tillverkare.html (tillverkare ska kontakta ägaren): finns,
#    indexeras, sitemapas, länkas från huvudsidorna, mejlar via
#    Web3Forms
# 5) seo-roboten finns och kompilerar
# Kör: python3 tests/test_seo_ai.py
# ============================================================
import glob
import json
import py_compile
import re
import sys
from urllib.parse import unquote

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_seo_ai.py')

BAS = 'https://tokke2.github.io/recept/'

# ── 1) Recipe-JSON-LD i alla aktiva recept ──────────────────
utan_schema, utan_steg, utan_ing, fel_url = [], [], [], []
aktiva = []
for f in sorted(glob.glob('recept/*/*.html') + glob.glob('recept/*.html')):
    if 'MALL' in os.path.basename(f).upper() if (os := __import__('os')) else '':
        continue
    s = open(f, encoding='utf-8').read()
    if 'STUB - receptet har flyttat' in s[:400]:
        continue
    aktiva.append(f)
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    if not m:
        utan_schema.append(f)
        continue
    try:
        d = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        utan_schema.append('%s (ogiltig JSON: %s)' % (f, e))
        continue
    if d.get('@type') != 'Recipe':
        utan_schema.append(f)
        continue
    if not d.get('recipeInstructions'):
        utan_steg.append(f)
    if not d.get('recipeIngredient'):
        utan_ing.append(f)
    if not str(d.get('url', '')).startswith(BAS + 'recept/'):
        fel_url.append(f)

krav('alla %d aktiva recept har Recipe-JSON-LD' % len(aktiva), not utan_schema,
     str(utan_schema[:4]))
krav('alla scheman har instruktionssteg', not utan_steg, str(utan_steg[:4]))
krav('alla scheman har ingredienser', not utan_ing, str(utan_ing[:4]))
krav('alla schema-URL:er pekar på live-sökvägen (/recept/recept/…)', not fel_url,
     str(fel_url[:4]))
markerade = sum(1 for f in aktiva
                if 'Recipe-JSON-LD auto av seo-robot.py' in open(f, encoding='utf-8').read())
krav('robot-ägda scheman är markerade (%d st – panelens egna lämnas orörda)' % markerade,
     markerade >= 20)

# ── 2) llms.txt + llms-full.txt ─────────────────────────────
for namn in ('llms.txt', 'llms-full.txt'):
    krav('%s finns' % namn, __import__('os').path.exists(namn))
try:
    full = open('llms-full.txt', encoding='utf-8').read()
    saknade_rec = [f for f in aktiva
                   if ('recept/' + f.split('/', 1)[1]) not in unquote(full)]
    saknade_mask = [m for m in ('clatronic-bba3774', 'cosori-twinfry-10l',
                                'midea-mb-fs5017', 'ninja-af500eucp', 'yumasia-sakura')
                    if '#%s' % m not in full]
    krav('llms-full täcker alla %d recept' % len(aktiva), not saknade_rec,
         str(saknade_rec[:3]))
    krav('llms-full täcker maskinerna', not saknade_mask, str(saknade_mask))
    krav('llms-full saknar stubbar (baconmuffins-saft-stub borta)',
         'saft/baconmuffins-med-turkisk-yoghurt' not in full)
except OSError:
    pass
try:
    ov = open('llms.txt', encoding='utf-8').read()
    krav('llms.txt (kuraterad) nämner För tillverkare + llms-full',
         'tillverkare.html' in ov and 'llms-full.txt' in ov)
    krav('llms.txt bevarar husregeln & Livsmedelsverket-attribueringen',
         'Livsmedelsverkets' in ov and 'Husregel' in ov)
except OSError:
    pass

# ── 3) robots.txt ───────────────────────────────────────────
rb = open('robots.txt', encoding='utf-8').read()
krav('robots.txt har Sitemap-rad', 'Sitemap:' in rb and '/sitemap.xml' in rb)
for bot in ('GPTBot', 'OAI-SearchBot', 'ClaudeBot', 'PerplexityBot',
            'Google-Extended', 'Bytespider'):
    krav('robots.txt tillåter uttryckligen %s' % bot,
         ('User-agent: %s' % bot) in rb)

# ── 4) tillverkare.html ─────────────────────────────────────
tv = open('tillverkare.html', encoding='utf-8').read()
krav('tillverkare.html finns och är indexbar (ingen noindex)',
     'noindex' not in tv.lower())
krav('tillverkare-sidan har Web3Forms-kontaktformulär',
     'api.web3forms.com/submit' in tv and 'web3forms_nyckel' in tv)
krav('tillverkare-sidan frågar efter företag + maskin/modell',
     'fForetag' in tv and 'fMaskin' in tv)
lankad = [f for f in ('index.html', 'recept.html', 'maskindatabas.html',
                      'matratter.html')
          if 'tillverkare.html' in open(f, encoding='utf-8').read()]
krav('länkad från index + recept + maskindatabas + maträtter', len(lankad) == 4,
     str(lankad))
sm = open('sitemap.xml', encoding='utf-8').read()
krav('tillverkare.html finns i sitemap', 'tillverkare.html' in sm)
krav('sjalvlakning lägger tillverkare.html i sitemap-rotsidorna',
     "'tillverkare.html'" in open('.github/workflows/sjalvlakning.py',
                                  encoding='utf-8').read())

# ── 4b) breadcrumb + WebSite-schema (robotägda) ─────────────
utan_bc, fel_kat = [], []
for f in aktiva:
    sc = open(f, encoding='utf-8').read()
    if 'Recipe-JSON-LD auto av seo-robot.py' not in sc:
        continue
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>\s*\n<script type="application/ld\+json">(.*?)</script>', sc, re.S)
    if not m:
        utan_bc.append(f)
        continue
    d = json.loads(m.group(2))
    if d.get('@type') != 'BreadcrumbList':
        utan_bc.append(f)
        continue
    kat = d['itemListElement'][1]
    if kat['name'] == 'recept' or kat['name'].islower():
        fel_kat.append((f, kat['name']))
krav('robotrecepten har BreadcrumbList direkt efter Recipe',
     not utan_bc, str(utan_bc[:3]))
krav('breadcrumbs har riktiga kategorinamn (inte "recept")', not fel_kat,
     str(fel_kat[:3]))
idx_html = open('index.html', encoding='utf-8').read()
typer = [json.loads(b).get('@type')
         for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>',
                             idx_html, re.S)]
krav('index.html har WebSite + Organization JSON-LD (markerat block)',
     'WebSite' in typer and 'Organization' in typer and
     'SEO-JSON-LD auto av seo-robot.py' in idx_html)

# ── 5) seo-roboten ──────────────────────────────────────────
try:
    py_compile.compile('.github/workflows/seo-robot.py', doraise=True)
    krav('seo-robot.py kompilerar', True)
except Exception as e:
    krav('seo-robot.py kompilerar', False, str(e))
yml = open('.github/workflows/seo.yml', encoding='utf-8').read()
krav('seo.yml kör roboten + committar recept/ & llms-filer',
     'seo-robot.py' in yml and 'llms.txt' in yml)
krav('seo.yml har push-trigger + nattlig cron',
     'push:' in yml and 'cron:' in yml)
krav('roboten rör inte kanoniska mängder (bara läser – ingen skrivning av json/ingredienser)',
     'ingredienser.json' not in open('.github/workflows/seo-robot.py',
                                     encoding='utf-8').read())

print()
if FEL:
    print('❌ %d fel i test_seo_ai.py' % FEL)
    sys.exit(1)
print('✅ test_seo_ai.py – Recipe-schema, llms.txt, AI-robotar & tillverkarsidan')
