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
import urllib.error
import urllib.request
from urllib.parse import quote

ROT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BAS = 'https://tokke2.github.io/recept/'
STUB_MÄRK = 'STUB - receptet har flyttat'
LD = 'application/ld+json'

KATEGORI = {
    'bakning': 'Bakning', 'brod': 'Bröd', 'deg': 'Deg', 'glass': 'Glass & desserter',
    'efterratt': 'Efterrätt', 'husdjur': 'Husdjur', 'ovrigt': 'Övrigt', 'saft': 'Drycker & shakes',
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
    for rad in re.findall(r'<tr[^>]*>(.*?)</tr>', m.group(0), re.S):   # tål data-attribut (kalkyl-tabellens data-namn/data-mangd)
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


BETYG_NS = 'mitt-maskinkok-tokke2'          # samma namnrymd som assets/betyg.js
BETYG_MIN_ROSTER = 1                        # ärlighet: visas bara om widgeten visar (cnt >= 1)


def _betyg_slug(filnamn):
    """SAMMA slug-regel som assets/betyg.js (56 tecken, SPEC 231)."""
    s = os.path.splitext(os.path.basename(filnamn))[0].lower()
    s = s.replace('å', 'a').replace('ä', 'a').replace('ö', 'o')
    s = re.sub(r'[^a-z0-9]+', '-', s)
    return s.strip('-')[:56].rstrip('-')


def _abacus_get(nyckel):
    """GET räknarvärdet (ökar INTE). 404 = oanvänd → 0. Annat fel → None."""
    try:
        with urllib.request.urlopen(
                'https://abacus.jasoncameron.dev/get/%s/%s' % (BETYG_NS, nyckel), timeout=10) as r:
            return int(json.load(r).get('value') or 0)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 0
        return None
    except Exception:
        return None


def _aggregate_rating(filnamn):
    """Betyg ur Abacus (samma data som betyg.js visar på sidan) →
    AggregateRating för Googles stjärnsnitt. Roster saknas → None."""
    sl = _betyg_slug(filnamn)
    if not sl:
        return None
    cnt = _abacus_get(sl + '-cnt')
    total = _abacus_get(sl + '-sum')
    if cnt is None or total is None or cnt < BETYG_MIN_ROSTER or total <= 0:
        return None
    return {'@type': 'AggregateRating',
            'ratingValue': round(total / cnt, 1),
            'ratingCount': cnt,
            'bestRating': '5',
            'worstRating': '1'}


def _kcal(s):
    m = re.search(r'(\d[\d\s]*)\s*kcal/portion', s)
    return re.sub(r'\s', '', m.group(1)) + ' kcal' if m else ''


def recept_schema(rel, s):
    """Bygger Recipe-JSON-LD-dict ur recept-HTML:n (rel = 'bakning/x.html')."""
    namn = _meta(s, 'recept:namn') or _meta(s, 'description')
    if not namn:
        return None
    kat = _meta(s, 'recept:kategori')
    url = BAS + '/'.join(quote(x) for x in rel.split('/'))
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
        'recipeCuisine': 'svensk',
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
    aggr = _aggregate_rating(rel)   # ⭐ mer besökare: stjärnor i sökresultaten
    if aggr:
        d['aggregateRating'] = aggr
    return d


MARKER = '<!-- Recipe-JSON-LD auto av seo-robot.py -->'
FAQ_MARK = '<!-- FAQ-JSON-LD auto av seo-robot.py -->'


def _faq_schema(s):
    """FAQPage-JSON-LD ur SYNLIKA .mk-faq-sektioner (details/summary).
    Googles FAQ-regel: frågan & svaret måste VARA PÅ SIDAN – därför
    parsas alltid den synliga sektionen, aldrig något gömt. Sektioner
    saknas → None."""
    fragor = []
    for blk in re.findall(r'<div class="[^"]*mk-faq[^"]*"[^>]*>([\s\S]*?)</div>', s):
        for m in re.finditer(r'<details[^>]*>\s*<summary[^>]*>([\s\S]*?)</summary>([\s\S]*?)</details>', blk):
            f = _rensa(m.group(1))
            sv = _rensa(m.group(2))
            if len(f) > 3 and len(sv) > 3:
                fragor.append({'@type': 'Question', 'name': f,
                               'acceptedAnswer': {'@type': 'Answer', 'text': sv}})
    if not fragor:
        return None
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'inLanguage': 'sv', 'mainEntity': fragor[:30]}


def _ld(d):
    return ('<script type="application/ld+json">\n'
            + json.dumps(d, ensure_ascii=False, indent=1) + '\n</script>')


def _ld_block(d):
    """Ett markerat block (kompatibilitet – index.html-web-schemat)."""
    return MARKER + '\n' + _ld(d)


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
            # robotägd REGION: från markern till </head> tas bort HELT, plus
            # ev. föräldrade robotblock från äldre buggiga körningar (block
            # med @type Recipe/BreadcrumbList utan markern före sig).
            j = s.find('</head>')
            if j > s.find(MARKER):
                s = s[:s.find(MARKER)] + s[j:]
            droppa = []
            for m2 in re.finditer(r'<script type="application/ld\+json">(.*?)</script>\n?', s, re.S):
                try:
                    d2 = json.loads(m2.group(1))
                except Exception:
                    continue
                if d2.get('@type') in ('Recipe', 'BreadcrumbList'):
                    droppa.append(m2.span())
            if droppa:
                ut2, sist = [], 0
                for a, b in droppa:
                    ut2.append(s[sist:a]); sist = b
                ut2.append(s[sist:])
                s = ''.join(ut2)
        elif LD in s:
            # Föräldrade robotblock (Recipe/Breadcrumb utan markern – äldre
            # körningar) adopteras: alla block måste vara sådana, annars är
            # schemat främmande och filen rör inte.
            block = []
            for m2 in re.finditer(r'<script type=\"application/ld\+json\">(.*?)</script>\n?', s, re.S):
                try:
                    block.append((m2.span(), json.loads(m2.group(1)).get('@type')))
                except Exception:
                    block = None
                    break
            if not block or any(t not in ('Recipe', 'BreadcrumbList') for _, t in block):
                continue                 # främmande schema – rör inte
            ut2, sist = [], 0
            for (a, b), _t in block:
                ut2.append(s[sist:a]); sist = b
            ut2.append(s[sist:])
            s = ''.join(ut2)
        ut.append((f, s))
    return ut


def _breadcrumb(rel, namn):
    """BreadcrumbList: Hem → Receptsamlingen (kategori) → Receptet.
    rel innehåller redan 'recept/'-prefixet (glob utgår från repo-roten)."""
    delar = rel.split('/')
    kat = delar[1] if delar[0] == 'recept' and len(delar) > 2 else (delar[0] if '/' in rel else '')
    items = [
        {'@type': 'ListItem', 'position': 1, 'name': 'Hem', 'item': BAS},
        {'@type': 'ListItem', 'position': 2, 'name': KATEGORI.get(kat, kat or 'Recept'),
         'item': BAS + 'recept.html' + ('#' + kat if kat else '')},
        {'@type': 'ListItem', 'position': 3, 'name': namn},
    ]
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items}


def _web_organisation():
    """WebSite + Organization för startsidan (index.html)."""
    org = {'@type': 'Organization', 'name': 'Mitt Maskinkök', 'url': BAS,
           'logo': {'@type': 'ImageObject', 'url': BAS + 'images/logo.png'}}
    web = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Mitt Maskinkök',
           'url': BAS, 'inLanguage': 'sv',
           'description': 'Svensk receptsamling med verifierade recept för specifika '
                          'köksmaskiner – bakmaskin, airfryer, riskokare, glassmaskin m.fl.',
           'publisher': org}
    orgd = dict(org)
    orgd['@context'] = 'https://schema.org'
    return [web, orgd]


def _satt_block(rot, fil, block_html):
    """Ersätter/sätter det markerade blocket i filen (idempotent, indexbaserad)."""
    full = os.path.join(rot, fil)
    try:
        s = open(full, encoding='utf-8').read()
    except OSError:
        return False
    i = s.find(MARKER)
    if i >= 0:
        j = s.find('</head>', i)
        if j < 0:
            return False
        ny = s[:i] + block_html + '\n' + s[j:]
    else:
        ny = s.replace('</head>', block_html + '\n</head>', 1)
    if ny != s:
        open(full, 'w', encoding='utf-8').write(ny)
        return True
    return False


def injecera_schema():
    """Sätter Recipe-JSON-LD + BreadcrumbList i recept som saknar/är markerade.
    → antal ändrade recept."""
    antal = 0
    for rel, s in aktiv_recept():
        d = recept_schema(rel, s)
        if not d:
            continue
        m = re.search(r'<meta name="recept:namn" content="([^"]+)"', s)
        region = (MARKER + '\n' + _ld(d) + '\n'
                  + _ld(_breadcrumb(rel, m.group(1) if m else rel)))
        # 🔗 CANONICAL (förslag 2026-12-26): recepten saknade canonical –
        # roboten äger blocket och sätter den idempotent varje körning
        if 'rel="canonical"' not in s:
            region += '\n<link rel="canonical" href="' + BAS + '/'.join(
                quote(x) for x in rel.split('/')) + '">' 
        fq = _faq_schema(s)   # ❓ FAQPage om receptet har synliga vanliga frågor
        if fq:
            region += '\n' + _ld(fq)
        # allt från MARKER fram till </head> är robotägt → byts HELT (tar
        # bort ev. dubbletter från äldre körningar)
        i = s.find(MARKER)
        j = s.find('</head>')
        if i >= 0 and j > i:
            ny = s[:i] + region + '\n' + s[j:]
        else:
            ny = s.replace('</head>', region + '\n</head>', 1)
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


def synka_index_raknare(n_rec, n_mask):
    """🧮 FAQ-SIFFRORNA PÅ STARTSIDAN HÅLLS ALLTID RÄTT (förslag
    2026-12-26: FAQ:sade "44 recept" men det är 42). Alla
    "N maskiner" och "N recept" i index.html synkas mot verkligheten
    varje körning – aldrig fel igen när recept 43 landar."""
    ix = os.path.join(ROT, 'index.html')
    s = open(ix, encoding='utf-8').read()
    ny = re.sub(r'\d+( maskiner\b)', str(n_mask) + r'\1', s)
    ny = re.sub(r'\d+( recept\b)', str(n_rec) + r'\1', ny)
    if ny != s:
        open(ix, 'w', encoding='utf-8').write(ny)
        return True
    return False


def kör():
    ändrade = injecera_schema()
    # WebSite + Organization på startsidan (markerat block – idempotent)
    block = '\n'.join(_ld_block(d) for d in _web_organisation())
    try:
        _idx = open(os.path.join(ROT, 'index.html'), encoding='utf-8').read()
        _fq = _faq_schema(_idx)   # ❓ startsidans synliga vanliga frågor
        if _fq:
            block += '\n' + _ld(_fq)
    except OSError:
        pass
    index_fixad = _satt_block(ROT, 'index.html',
                              '<!-- SEO-JSON-LD auto av seo-robot.py -->\n' + block)
    n_rec, n_mask = skriv_llms()
    raknare = synka_index_raknare(n_rec, n_mask)
    print('🔍 SEO-roboten: schema i %d recept · WebSite-schema på index: %s · '
          'llms-full (%d recept, %d maskiner) · FAQ-siffror: %s'
          % (ändrade, 'uppdaterad' if index_fixad else 'orörd', n_rec, n_mask,
             'synkade' if raknare else 'rätta redan'))
    return ändrade


def main(argv):
    os.chdir(ROT)
    kör()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
