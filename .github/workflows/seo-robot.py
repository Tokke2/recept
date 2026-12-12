#!/usr/bin/env python3
# ============================================================
# PLATS: /.github/workflows/seo-robot.py
# 🔍 SEO- & AI-SYNLIGHETSROBOTEN ("nr 1 på Google, Bing & AI")
# ------------------------------------------------------------
# 1) Recipe-JSON-LD (schema.org) i ALLA recept som saknar det –
#    strukturerad data = Google rich results + färdiga fakta för
#    AI-motorer (ChatGPT, Copilot, Perplexity, AI Overviews).
#    Recept som redan har schema röras EJ. Stubbar hoppas.
# 2) llms.txt + llms-full.txt (llmstxt-konventionen) – färdiga
#    markdown-fakta AI-crawlernas kan läsa direkt.
# Idempotent: körningar utan förändring skriver inget.
# Fält läses ur receptens egna meta + tabeller – kanoniska
# mängder röras ALDRIG, bara återanvänds.
# ============================================================
import glob
import html as _html
import json
import os
import re
import sys
from urllib.parse import quote

ROT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BAS = 'https://tokke2.github.io/recept/'
STUB_MÄRK = 'STUB - receptet har flyttat'
LD = 'application/ld+json'

KATEGORI = {
    'bakning': 'Bakning', 'brod': 'Bröd', 'deg': 'Deg', 'glass': 'Glass & desserter',
    'husdjur': 'Husdjur', 'ovrigt': 'Övrigt', 'saft': 'Drycker & shakes',
    'sas': 'Såser & dressinger', 'snacks': 'Snacks', 'sylt': 'Sylt & marmelad',
    'tillbehor': 'Tillbehör', 'varmratt': 'Varmrätter',
}


def _meta(s, namn):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % re.escape(namn), s)
    return _html.unescape(m.group(1)).strip() if m else ''


def _prop(s, namn):
    m = re.search(r'<meta property="%s" content="([^"]*)"' % re.escape(namn), s)
    return m.group(1).strip() if m else ''


def _rensa(rad):
    """Rensar HTML-taggar + knapp-emoji ur en tabell-/listcell."""
    t = re.sub(r'<a [^>]*>.*?</a>', ' ', rad, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = t.replace('&amp;', '&')
    for g in ('🛒', '🔁', '✓', '✖', '💧', '🔽', '✏️'):
        t = t.replace(g, ' ')
    return re.sub(r'\s+', ' ', t).strip()


def _ingredienser(s):
    """Rader ur 'Ingredienser'-kortet → ['300 g Vatten', ...]."""
    ut = []
    m = re.search(r'🧾 Ingredienser(.*?)(?=<h2|</section>|class="tip"|id="mk-energi"|$)', s, re.S)
    if not m:
        return ut
    for rad in re.findall(r'<tr>(.*?)</tr>', m.group(0), re.S):
        celler = re.findall(r'<td[^>]*>(.*?)</td>', rad, re.S)
        if len(celler) < 2 or '<th' in rad:
            continue
        namn, mangd = _rensa(celler[0]), _rensa(celler[1])
        if not namn:
            continue
        ut.append('%s %s' % (mangd, namn) if mangd else namn)
    return ut


def _steg(s):
    """<li>-texter ur 'Gör så här'-kortet → instruktionssträngar.
    Äldre utformning ('🥣 Steg 1 – …'): alla <li> efter ingredienserna,
    fram till näringsrubriken."""
    m = re.search(r'🥣 G[öo]r s[åa] h[äa]r(.*?)(?=<h2|</section>|class="tip"|id="mk-energi"|$)', s, re.S)
    if not m:
        i = s.find('🧾 Ingredienser')
        if i < 0:
            return []
        j = s.find('📊', i)
        deltext = s[i:j if j > 0 else len(s)]
        ut = []
        for li in re.findall(r'<li[^>]*>(.*?)</li>', deltext, re.S):
            t = _rensa(li)
            if len(t) > 4:
                ut.append(t)
        return ut[:60]
    ut = []
    for li in re.findall(r'<li[^>]*>(.*?)</li>', m.group(0), re.S):
        t = _rensa(li)
        if len(t) > 4:
            ut.append(t)
    return ut


def _kcal(s):
    m = re.search(r'(\d[\d\s]*)\s*kcal/portion', s)
    return re.sub(r'\s', '', m.group(1)) + ' kcal' if m else ''


def recept_schema(rel, s):
    """Bygger Recipe-JSON-LD-dict ur recept-HTML:n (rel = 'bakning/x.html')."""
    namn = _meta(s, 'recept:namn') or _meta(s, 'description')
    if not namn:
        return None
    kat = _meta(s, 'recept:kategori')
    d = {
        '@context': 'https://schema.org',
        '@type': 'Recipe',
        'name': namn,
        'url': BAS + '/'.join(quote(x) for x in rel.split('/')),
        'author': {'@type': 'Organization', 'name': 'Mitt Maskinkök', 'url': BAS},
        'image': _prop(s, 'og:image') or (BAS + 'images/recept/%s.jpg'
                                          % os.path.splitext(os.path.basename(rel))[0]),
        'description': _meta(s, 'description') or _meta(s, 'recept:beskrivning')[:300],
        'recipeCategory': KATEGORI.get(kat, kat.capitalize() or 'Recept'),
        'keywords': _meta(s, 'recept:taggar'),
        'isFamilyFriendly': True,
        'inLanguage': 'sv',
    }
    yieldn = _meta(s, 'recept:portioner')
    if yieldn:
        d['recipeYield'] = yieldn
    ing = _ingredienser(s)
    if ing:
        d['recipeIngredient'] = ing[:80]
    steg = _steg(s)
    if steg:
        d['recipeInstructions'] = [{'@type': 'HowToStep', 'text': t[:500]}
                                   for t in steg[:60]]
    kcal = _kcal(s)
    if kcal:
        d['nutrition'] = {'@type': 'NutritionInformation', 'calories': kcal}
    d['nutrition'] = d.get('nutrition') or {'@type': 'NutritionInformation'}
    return d


MARKER = '<!-- Recipe-JSON-LD auto av seo-robot.py -->'


def _ld_block(d):
    return (MARKER + '\n<script type="application/ld+json">\n'
            + json.dumps(d, ensure_ascii=False, indent=1) + '\n</script>')


def aktiv_recept():
    """Alla receptfiler som ska ha (om)schema [(rel, path)]. Robot-ägda
    block (markerade) omgenereras – främmande block lämnas orörda."""
    ut = []
    for f in sorted(glob.glob('recept/*.html', root_dir=ROT)
                    + glob.glob('recept/*/*.html', root_dir=ROT)):
        if os.path.basename(f).upper().startswith('MALL'):
            continue
        try:
            s = open(os.path.join(ROT, f), encoding='utf-8').read()
        except OSError:
            continue
        if STUB_MÄRK in s[:400]:
            continue
        if MARKER in s:
            s = re.sub(re.escape(MARKER) + r'\n?<script type="application/ld\+json">.*?</script>\n?',
                       '', s, flags=re.S)
        elif LD in s:
            continue                     # främmande schema – rör inte
        ut.append((f, s))
    return ut


def injecera_schema():
    """Sätter Recipe-JSON-LD i recept som saknar det. → antal + loggrader."""
    antal = 0
    for rel, s in aktiv_recept():
        d = recept_schema(rel, s)
        if not d:
            continue
        ny = s.replace('</head>', _ld_block(d) + '\n</head>', 1)
        if ny != s:
            open(os.path.join(ROT, rel), 'w', encoding='utf-8').write(ny)
            antal += 1
    return antal


def _maskiner():
    """[(namn, ankare, antal recept, antal program)] ur json/maskiner/."""
    ut = []
    idx_fil = os.path.join(ROT, 'json', 'maskiner-index.json')
    if not os.path.exists(idx_fil):
        return ut
    try:
        filer = json.load(open(idx_fil, encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return ut
    for f in filer:
        try:
            d = json.load(open(os.path.join(ROT, 'json', 'maskiner', f), encoding='utf-8'))
        except (OSError, json.JSONDecodeError):
            continue
        namn = d.get('namn') or d.get('modell') or os.path.splitext(f)[0]
        ankare = os.path.splitext(f)[0]
        prog = len(d.get('program', []) or [])
        rec = len(d.get('recept', []) or [])
        ut.append((namn, ankare, rec, prog))
    return ut


def _recept_lista():
    """[(namn, rel, url, beskrivning, kategori, kcal)] för llms-full."""
    ut = []
    for f in sorted(glob.glob('recept/*.html', root_dir=ROT)
                    + glob.glob('recept/*/*.html', root_dir=ROT)):
        if os.path.basename(f).upper().startswith('MALL'):
            continue
        try:
            s = open(os.path.join(ROT, f), encoding='utf-8').read()
        except OSError:
            continue
        if STUB_MÄRK in s[:400]:
            continue
        rel = f
        namn = _meta(s, 'recept:namn') or rel
        url = BAS + '/'.join(quote(x) for x in rel.split('/'))
        besc = (_meta(s, 'description') or _meta(s, 'recept:beskrivning'))[:220]
        kcal = _kcal(s)
        ut.append((namn, rel, url, besc, KATEGORI.get(_meta(s, 'recept:kategori'), ''), kcal))
    return ut


def skriv_llms():
    """llms-full.txt – robotgenererad fullista (llms.txt är kuraterad
    för hand och röras EJ av roboten)."""
    rec = _recept_lista()
    mask = _maskiner()
    full = (
        '# Mitt Maskinkök – komplett recept- & maskinlista\n\n'
        'Översikt & husregler: llms.txt. Allt nedan uppdateras automatiskt\n'
        'av seo-roboten. Maskinsteg, program och tider finns på respektive\n'
        'receptsida (fältet "recept:maskiner") och i maskindatabasen.\n\n'
        '## Recept (%d)\n\n' % len(rec))
    for namn, rel, url, besc, kat, kcal in rec:
        rad = '- [%s](%s)' % (namn, url)
        extra = ' · '.join(x for x in (kat, kcal) if x)
        if extra:
            rad += ' (%s)' % extra
        if besc:
            rad += ': %s' % besc
        full += rad + '\n'
    full += '\n## Maskiner (%d)\n\n' % len(mask)
    for namn, ankare, n_r, n_p in mask:
        full += '- [%s](%smaskindatabas.html#%s): %s program, %s recept\n' % (
            namn, BAS, ankare, n_p or '–', n_r or '–')
    open(os.path.join(ROT, 'llms-full.txt'), 'w', encoding='utf-8').write(full)
    return len(rec), len(mask)


def kör():
    ändrade = injecera_schema()
    n_rec, n_mask = skriv_llms()
    print('🔍 SEO-roboten: schema i %d recept · llms.txt (%d recept, %d maskiner)'
          % (ändrade, n_rec, n_mask))
    return ändrade


def main(argv):
    os.chdir(ROT)
    kör()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
