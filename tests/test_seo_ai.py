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

# ── 📰 RSS-flöde + 🖼️ sitemap-bilder + 🍽️ recipeCuisine (förslag 8+10, 2026-12-15) ──
print()
print('📰 RSS + 🖼️ sitemap-bilder + 🍽️ recipeCuisine:')
import xml.etree.ElementTree as ET
import glob as _glob
import urllib.parse
try:
    rss_trad = ET.parse('rss.xml').getroot()
    kanal = rss_trad.find('channel')
    items = kanal.findall('item')
    aktiva = [f for f in _glob.glob('recept/*/*.html')
              if 'STUB - receptet har flyttat' not in open(f, encoding='utf-8').read(400)
              and not f.split('/')[-1].upper().startswith('MALL')]
    krav('rss.xml är giltig RSS med channel', rss_trad.tag == 'rss' and kanal is not None)
    g_items = [i for i in items if (i.findtext('category') or '') == 'galleri']
    krav('rss.xml: 30 senaste recepten + galleri-robotens bilder (%d items, %d aktiva)' % (len(items), len(aktiva)),
         len(items) == 30 + len(g_items) and 30 <= len(items) <= 35)
    krav('rss.xml: varje item har title + link + guid',
         all(i.find('title') is not None and i.find('link') is not None and i.find('guid') is not None
             for i in items))
    krav('rss.xml: lastBuildDate är deterministisk (receptdatum, aldrig klockslag)',
         kanal.find('lastBuildDate') is not None and kanal.find('lastBuildDate').text.endswith('+0000'))
    from email.utils import parsedate_to_datetime
    pub = [parsedate_to_datetime(i.findtext('pubDate')) for i in items
           if i.findtext('pubDate')]
    krav('rss.xml: items nyast först (pubDate fallande, äkta datum)',
         all(pub[i] >= pub[i + 1] for i in range(len(pub) - 1)))
except Exception as e:
    krav('rss.xml är giltig RSS med channel', False, str(e))
krav('index.html länkar RSS-flödet (rel=alternate)',
     'rel="alternate" type="application/rss+xml"' in open('index.html', encoding='utf-8').read())
krav('sjalvlakning steg8_rss bygger flödet (robot-underhåll)',
     'def steg8_rss()' in open('.github/workflows/sjalvlakning.py', encoding='utf-8').read()
     and 'steg8_rss()' in open('.github/workflows/sjalvlakning.py', encoding='utf-8').read())
try:
    sm_trad = ET.parse('sitemap.xml').getroot()
    krav('sitemap.xml har image-namespace',
         sm_trad.get('{http://www.w3.org/2000/xmlns/}image') is not None
         or 'xmlns:image=' in open('sitemap.xml', encoding='utf-8').read(400))
    bilder = sm_trad.findall('.//{http://www.google.com/schemas/sitemap-image/1.1}image')
    krav('sitemap.xml: receptens og-bilder som image:image (%d st)' % len(bilder),
         len(bilder) >= 20)
    import os as _os
    saknade = [b.findtext('{http://www.google.com/schemas/sitemap-image/1.1}loc')
               for b in bilder
               if not _os.path.exists(urllib.parse.unquote(
                   b.findtext('{http://www.google.com/schemas/sitemap-image/1.1}loc') or '')
                   .replace('https://tokke2.github.io/recept/', ''))]
    krav('alla image:loc pekar på bilder som finns', not saknade, str(saknade[:3]))
except Exception as e:
    krav('sitemap.xml med bilder', False, str(e))
seo = open('.github/workflows/seo-robot.py', encoding='utf-8').read()
krav('Recipe-schemat har recipeCuisine (svensk)', "'recipeCuisine': 'svensk'" in seo)
kanellimpa = open('recept/brod/kanellimpa.html', encoding='utf-8').read()
krav('receptens schema innehåller recipeCuisine på riktigt',
     '"recipeCuisine": "svensk"' in kanellimpa)

print()
if FEL:
    print('❌ %d fel i test_seo_ai.py' % FEL)
    sys.exit(1)
print('✅ test_seo_ai.py – Recipe-schema, llms.txt, AI-robotar & tillverkarsidan')
