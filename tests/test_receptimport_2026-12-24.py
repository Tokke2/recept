#!/usr/bin/env python3
# ============================================================
# tests/test_receptimport_2026-12-24.py
# – 🌐📷 Receptroboten (ägarens order 2026-12-24): recept från
#   länk eller bilder → KONVERTERAS TILL GRAM + engelska → svenska
# · receptimport.py: enhetsomvandling (cups/oz/tbsp/dl/msk → g),
#   densitetstabell, °F → °C, EN→SV-ordbok, tolka_text (OCR-vägen),
#   JSON-LD-vägen, utkast-format (rubrik + Ingredienser + Gör så här)
# · nytt-recept.html: 🌐📷-modal (länk + bild + utkastlista)
# · recept-import.yml: tesseract swe+eng + pill/pillow + utkast-commit
# · json/recept-import.json + json/recept-utkast.json (ny format)
# Kör: python3 tests/test_receptimport_2026-12-24.py
# ============================================================
import json
import os
import re
import sys

sys.path.insert(0, '.github/workflows')
import receptimport as R

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


def gram_i(s):
    m = re.match(r'^(\d+)[,\.]?(\d+)?\s*g\b', s)
    return float(m.group(1) + '.' + (m.group(2) or '0')) if m else None


print('test_receptimport_2026-12-24.py')

# ---------- 1) ENHETER → GRAM (engelska) ----------
r1 = R.tolka_ingrediens('2 cups all-purpose flour', False)
krav('2 cups vetemjöl → ~290 g vetemjöl (svenska!)',
     'vetemjöl' in r1 and gram_i(r1) and abs(gram_i(r1) - 290) <= 10, r1)
r2 = R.tolka_ingrediens('1 1/2 cups sugar', False)
krav('1 1/2 cups sugar → ~325 g socker',
     'socker' in r2 and gram_i(r2) and abs(gram_i(r2) - 325) <= 10, r2)
r3 = R.tolka_ingrediens('8 oz butter', False)
krav('8 oz butter → ~225 g smör',
     'smör' in r3 and gram_i(r3) and abs(gram_i(r3) - 227) <= 10, r3)
r4 = R.tolka_ingrediens('1 lb flour', False)
krav('1 lb → 453,6 g', gram_i(r4) and abs(gram_i(r4) - 455) <= 10, r4)
r5 = R.tolka_ingrediens('2 large eggs', False)
krav('2 large eggs → stora ägg (antal bevaras)', '2 stora ägg' in r5, r5)
r6 = R.tolka_ingrediens('1 tbsp baking powder', False)
krav('1 tbsp bakpulver → ~12 g', gram_i(r6) and abs(gram_i(r6) - 12) <= 3, r6)
r7 = R.tolka_ingrediens('Salt to taste', False)
krav('ingen mängd → "Salt efter smak"', 'efter smak' in r7, r7)

# ---------- 2) SVENSKA → GRAM ----------
r8 = R.tolka_ingrediens('3 dl vetemjöl', True)
krav('3 dl vetemjöl → 180 g', gram_i(r8) == 180, r8)
r9 = R.tolka_ingrediens('2 tsk bakpulver', True)
krav('2 tsk bakpulver → 8 g', gram_i(r9) == 8, r9)
r10 = R.tolka_ingrediens('75 g smör', True)
krav('75 g smör förblir 75 g smör', r10 == '75 g smör', r10)
r11 = R.tolka_ingrediens('2 ägg', True)
krav('svenska antal ("2 ägg") röras ej', '2 ägg' in r11, r11)

# ---------- 3) TEMPERATUR + STEG ----------
s1 = R.konvertera_steg('1. Preheat oven to 350°F and mix 1 cup of flour with 2 cups milk.', False)
krav('350°F → 175°C', '175°C' in s1, s1)
krav('1 cup flour i steg → gram', 'vetemjöl' in s1 and re.search(r'\d+ g vetemjöl', s1), s1)
krav('med-mellanslag bevarat ("med 500 g mjölk")', ' med ' in s1, s1)
s2 = R.konvertera_steg('2. Bake for 30 minutes until golden brown.', False)
krav('Bake → Grädda, minutes → minuter', 'Grädda' in s2 and 'minuter' in s2, s2)
s3 = R.konvertera_steg('1. Blanda mjöl och bakpulver.', True)
krav('svenska steg röras ej', s3 == 'Blanda mjöl och bakpulver.', s3)
s4 = R.konvertera_steg('3. Season with salt to taste.', False)
krav('Season → Krydda + efter smak', 'Krydda' in s4 and 'efter smak' in s4, s4)

# ---------- 4) TOLKA_TEXT (OCR-vägen) ----------
EN_TXT = '''Classic White Bread
Servings: 10 slices
Prep Time: 20 minutes
INGREDIENTS
4 cups all-purpose flour
1 packet active dry yeast
1 cup warm milk
2 tbsp butter, softened
INSTRUCTIONS
1. Mix flour, sugar and yeast in a large bowl.
2. Preheat oven to 375°F.
3. Bake for 25 minutes until golden brown.'''
t = R.tolka_text(EN_TXT, 'test')
krav('namn hittat: "Classic White Bread"', t['namn'] == 'Classic White Bread', t['namn'])
krav('engelska upptäckt (sv=False)', t['sv'] is False)
krav('4 ingrediensrader', len(t['ings']) == 4, str(t['ings']))
krav('3 steg', len(t['steg']) == 3, str(t['steg']))
krav('skräprader (Servings/Prep Time) bort', all('Servings' not in x and 'Prep' not in x for x in t['ings'] + t['steg']))
krav('4 cups flour → 575 g vetemjöl', any('575 g vetemjöl' == x for x in t['ings']), str(t['ings']))
krav('375°F → 190°C i steg', any('190°C' in x for x in t['steg']), str(t['steg']))

SV_TXT = '''Smördeg
Ingredienser
3 dl vetemjöl
75 g smör
Gör så här
1. Blanda allt.
2. Grädda 10 min.'''
t2 = R.tolka_text(SV_TXT, 'test')
krav('svenska upptäckt (sv=True)', t2['sv'] is True)
krav('3 dl → 180 g även i fri text', any('180 g vetemjöl' in x for x in t2['ings']), str(t2['ings']))

# ---------- 5) JSON-LD-vägen (länkar) ----------
LD = '''<html><head><script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"WebSite","name":"x"},
{"@type":"Recipe","name":"Easy Pancakes","recipeYield":"8 pancakes","totalTime":"PT1H10M",
"recipeIngredient":["2 cups flour","1 1/2 cups milk","2 eggs","1 tbsp baking powder"],
"recipeInstructions":[{"@type":"HowToStep","text":"Mix everything."},
{"@type":"HowToStep","text":"Preheat to 350°F and cook until golden."}]}]}
</script></head><body>fallback</body></html>'''
rj = R.recept_ur_jsonld(LD)
krav('JSON-LD: receptet hittas i @graph', rj is not None and rj['namn'] == 'Easy Pancakes')
krav('JSON-LD: 4 ingredienser', rj and len(rj['ings']) == 4)
krav('JSON-LD: 2 steg ur HowToStep', rj and len(rj['steg']) == 2)
krav('JSON-LD: Portioner + Totaltid (PT1H10M → 1 h 10 min)',
     rj and any('1 h 10 min' in m for m in rj['meta']) and any('Portioner' in m for m in rj['meta']),
     str(rj['meta']) if rj else '')
R.hamta_url = lambda u: LD   # mocka nätverket – testet är offline
post = R.bearbeta_jobb({'id': 'TL1', 'datum': '2026-12-24', 'typ': 'lank',
                        'url': 'https://example.com/x'})
krav('länkjobb → utkast "klar" (mockad HTML)', post['status'] == 'klar', str(post)[:120])
krav('utkast-texten börjar med namn + har Ingredienser/Gör så här',
     post.get('text', '').startswith('Easy Pancakes') and 'Ingredienser' in post.get('text', '')
     and 'Gör så här' in post.get('text', ''), post.get('text', '')[:80])
krav('utkast: cups → gram + svenska',
     'vetemjöl' in post.get('text', '') and re.search(r'\d+ g ', post.get('text', '')), post.get('text', ''))
krav('utkast: °F → °C i steg', '175°C' in post.get('text', ''), post.get('text', ''))
krav('anteckning: engelskt recept flaggat',
     'Engelskt recept' in post.get('anteckning', ''), post.get('anteckning', ''))
post_fel = R.bearbeta_jobb({'id': 'TF1', 'typ': 'lank', 'url': 'inte-en-url'})
krav('dålig länk → status "fel" med skäl', post_fel['status'] == 'fel' and 'url' in post_fel.get('fel', '').lower())
post_unk = R.bearbeta_jobb({'id': 'TU1', 'typ': 'turbo'})
krav('okänd jobtyp → fel', post_unk['status'] == 'fel')

# ---------- 6) avrundning + tal ----------
krav('tal("1 1/2") = 1,5', R.tal('1 1/2') == 1.5)
krav('tal("½") = 0,5', abs(R.tal('½') - 0.5) < 0.01)
krav('tal("2-3") = 2,5', R.tal('2-3') == 2.5)
krav('tal("1,5") = 1,5', R.tal('1,5') == 1.5)
krav('gramtxt(312) → "310" (närmast 5)', R.gramtxt(312) == '310')
krav('gramtxt(8) → "8"', R.gramtxt(8) == '8')
krav('gramtxt(7,5) → "7,5" (halvgram under 10)', R.gramtxt(7.5) == '7,5')

# ---------- 7) nytt-recept.html: modal + JS ----------
a = open('bw-admin/nytt-recept.html', encoding='utf-8').read()
krav('knappen "🌐📷 Från länk eller receptbild" finns', 'openImp2()' in a and 'Från länk eller receptbild' in a)
krav('modal: länkfält + bildväljare (kamera)', 'id="imp2Url"' in a and 'id="imp2Fil"' in a and 'capture="environment"' in a)
krav('utkastlista (imp2Lista) + uppdatera-knapp', 'id="imp2Lista"' in a and 'visaImp2Listor' in a)
krav('skickar jobb till json/recept-import.json', "'json/recept-import.json'" in a and "typ: 'lank'" in a and "typ: 'bild'" in a)
krav('bilder laddas till recept-inkorg/', 'recept-inkorg/' in a)
krav('klistra in fyller #src (utkast → analysera)', "imp2KlistraIn" in a and "getElementById('src').value = x.text" in a)
krav('radera utkast via S.save', 'imp2Radera' in a and "'json/recept-utkast.json'" in a)

# ---------- 8) adminpanelen + workflow + sw ----------
adm = open('bw-admin/index.html', encoding='utf-8').read()
krav('korslänk i adminpanelen (Bilder → 🍳 Recept → import)',
     'skapa ett <b>NYTT recept</b> från en länk eller receptbilder' in adm)
y = open('.github/workflows/recept-import.yml', encoding='utf-8').read()
krav('yml: triggar på kön + inkorgen + manuellt',
     "paths: ['json/recept-import.json', 'recept-inkorg/**']" in y and 'workflow_dispatch' in y)
krav('yml: tesseract-ocr-swe + eng + pytesseract',
     'tesseract-ocr-swe' in y and 'tesseract-ocr-eng' in y and 'pytesseract' in y)
krav('yml: commit av utkast + kön',
     'json/recept-utkast.json' in y and 'git commit' in y)
rp = open('.github/workflows/receptimport.py', encoding='utf-8').read()
krav('robot: max 5 jobb/körning + klara ur kön', 'MAX_PER_KORNING = 5' in rp and 'kvar' in rp)
krav('robot: OCR med swe+eng', "lang='swe+eng'" in rp)
krav('robot: densitetstabell + vattendensitet-fallback', 'DENS_FALBACK' in rp and 'DENSITET' in rp)
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v304)', bool(re.search(r'maskinkok-v(30[4-9]|3[1-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_receptimport_2026-12-24.py' % FEL)
    sys.exit(1)
print('✅ test_receptimport_2026-12-24.py – länk/bild-import → gram & svenska komplett')
