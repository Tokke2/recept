# ============================================================
# PLATS: /.github/workflows/sjalvlakning.py
# ============================================================
# 🩹 SJÄLVLÄKNINGSROBOT – Mitt Maskinkök
# ============================================================
# Gör sajten SJÄLVSTYRD: hittar och lagar datahål automatiskt.
# Körs varje natt + vid push av recept/maskiner + manuellt.
#
#   1. ⚡ EFFEKT_W-VAKT: maskinfil saknar effekt_w? → hämtas ur
#      central reservtabell (kända maskiner) eller typ-standard,
#      märkt med källa. ALDRIG skriva över befintligt värde.
#   2. ⚡ ENERGI-BERÄKNING PER RECEPT: recept som saknas i
#      json/energi.json får poster automatiskt:
#      · recept:maskiner-metan tolkas ("Tillagning: Clatronic
#        BBA 3774 · 11. Sandwich 3:00 h") → maskin-id matchas
#        (namn/modell/alias) + tid ur metan (3:00 h → 180 min)
#      · ingen tid i metan? → programmets standardtid ur
#        maskinfilen · annars hoppas över (aldrig gissa vilt)
#   3. 🖼️ BILDVÄGS-VAKT: maskinfilens "bild" pekar på fil som
#      inte finns men annan ändelse finns (jpg/png/webp) → rättas.
#   4. 🗑️ VERIFIERINGSFILER i recept/ (google*/bing*) → tas bort
#      (de hör hemma i roten; kopior blir trasiga "recept").
#   5. 🍽️ MATRÄTTSSIDOR: rätt i json/matratter.json saknar sin
#      ratter/<id>.html? → sidan byggs automatiskt (samma skelett
#      som matratter.html:s byggRattSida). Sidor vars rätt tagits
#      bort ur JSON:en städas bort. Körs även vid push av
#      json/matratter.json → sidan finns inom ~30 sek.
# FÖRBÄTTRAR ENDAST – skriver aldrig över ägarens data.
# Logg: backup/sjalvlakning-LOGG.md
# ============================================================
import glob
import json
import os
import re
from datetime import date

LOGG = 'backup/sjalvlakning-LOGG.md'
rader = []

# Reservtabell: kända maskiners effekter (om filen tappat värdet)
KANDA_EFFEKTER = {
    'clatronic-bba3774': 550, 'cosori-twinfry-10l': 2400, 'greenpan-frost': 190,
    'klaif-pizzaugn': 1200, 'krups-fdk452': 850, 'linkchef-grinder': 300,
    'midea-mb-fs5017': 860, 'ninja-af500eucp': 2470, 'ninja-detect-power': 1200,
    'ninja-nc502eu': 800, 'silonn-ismaskin': 160, 'wmf-snacktogo': 250,
    'yumasia-sakura': 610,
}
TYP_STANDARD = [
    (r'airfry', 1800), (r'riskokare|multikok', 700), (r'bakmaskin|bröd', 600),
    (r'glassmaskin|frozen', 200), (r'torkautomat|dehydrator', 300),
    (r'ismaskin', 150), (r'pizzaugn', 1300), (r'blender|mixer', 1000),
    (r'smörgåsgrill', 800), (r'kvarn', 200),
]


def lasta_maskiner():
    ut = {}
    for f in glob.glob('json/maskiner/*.json'):
        if 'MALL' in f.upper():
            continue
        try:
            ut[f] = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            rader.append('| %s | ❌ trasig JSON: %s |' % (os.path.basename(f), e))
    return ut


def steg1_effekt(maskiner):
    for f, m in maskiner.items():
        if m.get('effekt_w'):
            continue
        mid = m.get('id', '')
        w = KANDA_EFFEKTER.get(mid, 0)
        kalla = 'central reservtabell'
        if not w:
            typ = str(m.get('typ', '')).lower()
            for monster, std in TYP_STANDARD:
                if re.search(monster, typ):
                    w = std
                    kalla = 'typstandard (%s) – UPPSKATTAD' % m.get('typ', '')
                    break
        if not w:
            continue
        m['effekt_w'] = w
        m['effekt_kalla'] = 'självläkning: ' + kalla
        json.dump(m, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        rader.append('| %s | ⚡ effekt_w %d W ifylld (%s) |' % (os.path.basename(f), w, kalla))


def tid_till_min(s):
    """'3:00 h'→180 · '1:30 h'→90 · '90 min'→90 · '8 h'→480 · '45–90 min'→snitt 68"""
    s = s.replace(',', '.')
    m = re.search(r'(\d+):(\d+)\s*h', s)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    m = re.search(r'(\d+(?:\.\d+)?)\s*[–\-]\s*(\d+(?:\.\d+)?)\s*(min|h|tim)', s)
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        snitt = (a + b) / 2
        return round(snitt * 60) if m.group(3) != 'min' else round(snitt)
    m = re.search(r'(\d+(?:\.\d+)?)\s*(min)\b', s)
    if m:
        return round(float(m.group(1)))
    m = re.search(r'(\d+(?:\.\d+)?)\s*(h|tim)\b', s)
    if m:
        return round(float(m.group(1)) * 60)
    return 0


def matcha_maskin(text, maskiner):
    """Matcha maskintext mot id via namn/varumärke+modell/alias."""
    t = text.lower()
    bast, poang = None, 0
    for m in maskiner.values():
        kandidater = [
            ((m.get('varumarke', '') + ' ' + m.get('modellnamn', '')).strip(), 3),
            (m.get('namn', ''), 2),
        ] + [(a, 3) for a in m.get('alias', [])]
        for namn, p in kandidater:
            n = namn.lower().strip()
            if n and len(n) >= 5 and n in t and p > poang:
                bast, poang = m.get('id'), p
    return bast


def steg2_energi(maskiner):
    try:
        energi = json.load(open('json/energi.json', encoding='utf-8'))
    except Exception:
        energi = {'_plats': '/json/energi.json  (central energidata per recept)', 'recept': {}}
    rec = energi.setdefault('recept', {})
    andrad = False

    for f in glob.glob('recept/*.html') + glob.glob('recept/*/*.html'):
        namn = os.path.basename(f)
        if 'MALL' in namn.upper() or re.match(r'^(google|bingsiteauth|yandex_)', namn, re.I):
            continue
        if namn in rec:
            continue
        try:
            html = open(f, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        mm = re.search(r'name="recept:maskiner"\s+content="([^"]*)"', html)
        if not mm:
            continue
        poster = []
        for del_ in mm.group(1).split('|'):
            del_ = del_.strip()
            if not del_:
                continue
            moment = del_.split(':')[0].strip() if ':' in del_ else 'Tillagning'
            mid = matcha_maskin(del_, maskiner)
            if not mid:
                continue
            minuter = tid_till_min(del_)
            if not minuter:
                # programmets standardtid ur maskinfilen
                mfil = next((m for m in maskiner.values() if m.get('id') == mid), None)
                if mfil:
                    for p in mfil.get('program', []):
                        pn = str(p.get('namn', '')).lower()
                        if pn and any(o in del_.lower() for o in pn.split() if len(o) > 3):
                            minuter = tid_till_min(str(p.get('standardtid', '')))
                            if minuter:
                                break
            if minuter:
                poster.append({'maskin': mid, 'min': minuter,
                               'moment': moment + ' (🤖 auto ur receptets meta)'})
        if poster:
            rec[namn] = poster
            andrad = True
            rader.append('| %s | ⚡ energidata skapad: %s |' %
                         (namn, ', '.join('%s %d min' % (p['maskin'], p['min']) for p in poster)))

    if andrad:
        json.dump(energi, open('json/energi.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def steg3_bildvagar(maskiner):
    for f, m in maskiner.items():
        bild = m.get('bild', '')
        if bild and os.path.exists(bild):
            continue
        mid = m.get('id', '')
        for and_ in ('jpg', 'png', 'webp'):
            kandidat = 'images/%s.%s' % (mid, and_)
            if os.path.exists(kandidat):
                if m.get('bild') != kandidat:
                    m['bild'] = kandidat
                    json.dump(m, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                    rader.append('| %s | 🖼️ bildväg rättad → %s |' % (os.path.basename(f), kandidat))
                break


def steg4_verifieringsfiler():
    for f in glob.glob('recept/*') + glob.glob('recept/*/*'):
        if re.match(r'^(google|bingsiteauth|yandex_)', os.path.basename(f), re.I):
            os.remove(f)
            rader.append('| %s | 🗑️ verifieringsfil borttagen ur recept/ (hör hemma i roten) |' % os.path.basename(f))


RATT_MALL = '''<!DOCTYPE html>
<!-- PLATS: /ratter/{id}.html  (ratter-mappen - matratt, renderas av assets/ratt.js) -->
<html lang="sv">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{emoji} {namn} - Matratt</title>
<meta name="ratt:namn" content="{namn}">
<meta name="ratt:emoji" content="{emoji}">
<meta name="ratt:delar" content="{delar}">
<style>
  :root {{ --bg:#f6f3ee; --card:#fff; --accent:#c0392b; --accent2:#e67e22; --dark:#2c3e50; --muted:#7f8c8d; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:'Segoe UI',system-ui,sans-serif; background:var(--bg); color:var(--dark); padding:24px; max-width:900px; margin:0 auto; }}
  header {{ background:linear-gradient(135deg,#e67e22,#f1c40f); color:#fff; border-radius:16px; padding:26px 30px; margin-bottom:20px; }}
  header h1 {{ font-size:1.6rem; margin-bottom:4px; }}
  header p {{ opacity:.95; font-size:.92rem; }}
  .card {{ background:var(--card); border-radius:14px; padding:20px 24px; margin-bottom:16px; box-shadow:0 2px 8px rgba(0,0,0,.07); }}
  h2 {{ font-size:1.1rem; margin-bottom:10px; }}
  td.num, th.num {{ text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }}
  td {{ padding:7px 10px; border-bottom:1px solid #eee; }}
  a {{ color:var(--accent); }}
  footer {{ text-align:center; color:var(--muted); font-size:.8rem; margin-top:20px; }}
</style>
</head>
<body>

<header>
  <h1>{emoji} {namn}</h1>
  <p>Komplett matratt &middot; delar &amp; naring raknas live nedan</p>
</header>

<div id="ratt-innehall"><p style="color:var(--muted);">&#9203; Raknar naring &amp; pris live...</p></div>

<footer>Matratt ur Mitt Maskinkok &middot; <a href="../matratter.html">Alla matratter</a></footer>

<script src="../assets/site.js"></script>
</body>
</html>
'''


def steg5_matrattssidor():
    """🍽️ Bygg saknade ratter/<id>.html ur json/matratter.json + städa
    sidor vars rätt tagits bort. Sidan innehåller endast metadata –
    assets/ratt.js ritar allt (Centralt-principen)."""
    if not os.path.exists('json/matratter.json'):
        return
    try:
        with open('json/matratter.json', encoding='utf-8') as fp:
            db = json.load(fp)
    except (json.JSONDecodeError, OSError):
        return
    ratter = db.get('ratter') or []
    os.makedirs('ratter', exist_ok=True)
    ids = set()
    for r in ratter:
        rid = str(r.get('id') or '').strip()
        namn = str(r.get('namn') or '').strip()
        delar = r.get('delar') or []
        if not rid or not namn or not delar:
            continue
        ids.add(rid)
        mal = 'ratter/%s.html' % rid
        if os.path.exists(mal):
            continue  # aldrig skriva över befintlig sida (kan vara handjusterad)
        delstr = '|'.join('%s:%s' % (d.get('fil', ''), d.get('g', 0))
                          for d in delar if d.get('fil') and d.get('g'))
        if not delstr:
            continue
        html = RATT_MALL.format(
            id=rid,
            namn=namn.replace('"', '&quot;'),
            emoji=str(r.get('emoji') or '\U0001F37D\uFE0F'),
            delar=delstr.replace('"', '&quot;'))
        with open(mal, 'w', encoding='utf-8') as fp:
            fp.write(html)
        rader.append('| ratter/%s.html | 🍽️ maträttssida byggd (saknades för "%s") |' % (rid, namn))
    # städa sidor vars rätt inte längre finns i JSON:en
    for f in glob.glob('ratter/*.html'):
        base = os.path.splitext(os.path.basename(f))[0]
        if base not in ids:
            os.remove(f)
            rader.append('| ratter/%s.html | 🗑️ borttagen (rätten finns ej i matratter.json) |' % base)


def steg6_sitemap():
    """🗺️ SITEMAP AUTOUPPDATERAS (användarens fråga "autoupdateras?"
    → nu JA): sitemap.xml byggs om ur filerna som faktiskt finns –
    rotsidor + recept/*.html + ratter/*.html. lastmod = filens senaste
    git-datum (reserv: dagens datum). Skrivs ENDAST om innehållet
    ändrats (ingen onödig commit). Pensionerade sidor (generator.html)
    och mallar tas aldrig med."""
    bas = 'https://tokke2.github.io/recept/'
    rotsidor = ['', 'recept.html', 'matratter.html', 'maskindatabas.html', 'koksskarm.html',
                'ingredienser.html', 'maskin-import.html',
                'forslag.html', 'status.html', 'stod.html', 'kopguide.html', 'printables.html', 'tillbehor.html',
                'kokbok.html',   # 📔 e-kokboken (SPEC 251)
                'nyheter.html', 'galleri.html',   # 📰🖼️ SPEC 276 (admin.html/merch.html hålls MEDVETET utanför)
                'tillverkare.html']   # 🎁 för tillverkare (kontaktvägen)

    def gitdatum(path):
        try:
            import subprocess
            d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path],
                               capture_output=True, text=True, timeout=10).stdout.strip()
            return d or str(date.today())
        except Exception:
            return str(date.today())

    # 🛍️ SPEC 281: butiken länkas ENDAST när ägaren lanserat OCH minst 1 aktiv vara finns
    try:
        _m = json.load(open('json/merch.json', encoding='utf-8'))
        if _m.get('lanserad') and any(v.get('status') == 'aktiv' for v in _m.get('varor', [])):
            rotsidor.append('merch.html')
    except Exception:
        pass
    poster = []
    IMG = {}   # loc → färdig <image:image>-block (receptens og-bilder)
    from urllib.parse import quote, unquote
    for p in rotsidor:
        fil = p or 'index.html'
        if os.path.exists(fil):
            poster.append((bas + p, gitdatum(fil)))
    for mapp in ('recept', 'ratter'):
        for f in sorted(glob.glob('%s/*.html' % mapp) + glob.glob('%s/*/*.html' % mapp)):
            namn = os.path.basename(f)
            if namn.upper().startswith('MALL'):
                continue
            huvud = ''
            try:  # 📁 stubbar (flytt-vidarebefordringar) ska inte indexeras
                with open(f, encoding='utf-8') as fp2:
                    huvud = fp2.read(2000)
                    if 'STUB - receptet har flyttat' in huvud[:400]:
                        continue
            except OSError:
                pass
            rel = f.split('/', 1)[1]
            u = bas + mapp + '/' + '/'.join(quote(x) for x in rel.split('/'))
            poster.append((u, gitdatum(f)))
            # 🖼️ sitemap-bilder (ägarens order 2026-12-15, förslag 10):
            # receptens og-bilder som <image:image> → Google visar bild
            # direkt i träfflistan. Bara recept (ratter saknar egna bilder).
            if mapp == 'recept' and '/' in rel:
                kat = rel.split('/')[0]
                slug = kat + '--' + rel.split('/', 1)[1][:-5]
                if os.path.exists('images/og/%s.jpg' % slug):
                    m2 = re.search(r'<meta name="recept:namn" content="([^"]+)"', huvud)
                    tit = (m2.group(1) if m2 else slug.split('--', 1)[1])
                    tit = tit.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"')
                    tit = tit.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    IMG[u] = ('<image:image><image:loc>%simages/og/%s.jpg</image:loc>'
                              '<image:title>%s</image:title></image:image>'
                              % (bas, quote(slug), tit))

    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<!-- PLATS: /sitemap.xml (AUTOGENERERAD av sjalvlakning.py steg6 - redigera inte for hand) -->\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
           '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' +
           ''.join('  <url><loc>%s</loc><lastmod>%s</lastmod>%s</url>\n' % (u, d, IMG.get(u, ''))
                   for u, d in poster) +
           '</urlset>\n')
    gammal = ''
    if os.path.exists('sitemap.xml'):
        with open('sitemap.xml', encoding='utf-8') as fp:
            gammal = fp.read()
    if xml != gammal:
        with open('sitemap.xml', 'w', encoding='utf-8') as fp:
            fp.write(xml)
        rader.append('| sitemap.xml | 🗺️ omgenererad (%d adresser) |' % len(poster))


def steg7_receptindex():
    """📁 json/recept-index.json AUTOUNDERHÅLLS: central fillista med
    kategorisökvägar ("deg/pizzadeg...html") som ALLA moduler läser
    (GitHub-API:t är bara reserv). Stubbar/MALL hoppas. Skrivs endast
    vid ändring.

    🐛 BUGGFIX (2026-12-14): steg7 skrev tidigare om FILEN HELT med
    minimala poster (fil+kategori) och raderade därmed kategorirobotens
    berikade fält (namn/laggd/verifierad/verif_datum) varje natt –
    robot-mot-robot, och receptsamlingens sortering/🆕 förlorade sina data.
    Nu (🤝 samexistens):
    · filen saknas/är trasig → minimal bootstrap-lista skapas
    · annars: saknade recept LÄGGS TILL (minimal post), poster för
      borttagna filer RADERAS – övriga fält + ordningen rörs EJ
      (kategoriroboten kategori-sort.py äger fälten + sorteringen)
    · PDF-poster tas inte längre med (inga konsumenter läser dem)."""
    poster = []
    for f in sorted(glob.glob('recept/*.html') + glob.glob('recept/*/*.html')):
        namn = os.path.basename(f)
        if namn.upper().startswith('MALL'):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                if 'STUB - receptet har flyttat' in fp.read(400):
                    continue
        except OSError:
            continue
        rel = f.split('/', 1)[1]
        kat = rel.split('/')[0] if '/' in rel else ''
        poster.append({'fil': rel, 'kategori': kat})
    gammal = None
    if os.path.exists('json/recept-index.json'):
        try:
            with open('json/recept-index.json', encoding='utf-8') as fp:
                gammal = json.load(fp)
        except (json.JSONDecodeError, OSError):
            pass
    if not isinstance(gammal, dict) or not isinstance(gammal.get('recept'), list):
        ny = {'_plats': '/json/recept-index.json (AUTOGENERERAD av sjalvlakning.py steg7)',
              'recept': poster}
        with open('json/recept-index.json', 'w', encoding='utf-8') as fp:
            json.dump(ny, fp, ensure_ascii=False, indent=1)
        rader.append('| json/recept-index.json | 📁 skapad (bootstrap, %d recept) |' % len(poster))
        return
    disk = {p['fil'] for p in poster}
    antal_före = len(gammal['recept'])
    befintliga = [p for p in gammal['recept'] if isinstance(p, dict) and p.get('fil') in disk]
    saknas = [p for p in poster if not any(q.get('fil') == p['fil'] for q in gammal['recept'])]
    if saknas or len(befintliga) != antal_före:
        gammal['recept'] = befintliga + saknas
        with open('json/recept-index.json', 'w', encoding='utf-8') as fp:
            json.dump(gammal, fp, ensure_ascii=False, indent=1)
        rader.append('| json/recept-index.json | 🤝 steg7: +%d saknade, -%d borta '
                     '(fält + ordning bevarade – kategoriroboten sorterar)' %
                     (len(saknas), antal_före - len(befintliga)))


def steg8_rss():
    """📰 RSS-FLÖDE (ägarens order 2026-12-15, förslag 8): rss.xml med
    de 30 senaste recepten (laggd-datum, nyast först) – prenumererbart
    flöde för besökare + AI/nyhetsläsare. Robot-underhåll: byggs om
    automatiskt. Idempotent: lastBuildDate härleds ur senaste receptet
    (aldrig klockslaget) → skrivs ENDAST när recepten ändrats."""
    from email.utils import format_datetime
    from datetime import datetime, timezone
    from urllib.parse import quote
    bas = 'https://tokke2.github.io/recept/'
    index_laggd = {}
    try:
        d = json.load(open('json/recept-index.json', encoding='utf-8'))
        for p in d.get('recept', []):
            index_laggd[p.get('fil')] = p.get('laggd') or ''
    except Exception:
        pass
    poster = []
    for f in sorted(glob.glob('recept/*.html') + glob.glob('recept/*/*.html')):
        namn_f = os.path.basename(f)
        if namn_f.upper().startswith('MALL'):
            continue
        try:
            s = open(f, encoding='utf-8').read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in s[:400]:
            continue
        rel = f.split('/', 1)[1]
        m = re.search(r'<meta name="recept:namn" content="([^"]+)"', s)
        titel = m.group(1) if m else namn_f[:-5].replace('-', ' ')
        m = re.search(r'<meta name="recept:beskrivning" content="([^"]+)"', s)
        besk = m.group(1) if m else ''
        poster.append({
            'titel': titel,
            'besk': besk[:300],
            'kat': rel.split('/')[0],
            'laggd': index_laggd.get(rel) or '',
            'lank': bas + 'recept/' + '/'.join(quote(x) for x in rel.split('/')),
        })
    poster.sort(key=lambda p: p['laggd'] or '', reverse=True)
    senaste = poster[:30]

    # 🖼️ GALLERI-ROBOTENS BILDER (förslag 20): robotens "_auto"-poster
    # ur json/galleri.json blir "Ny bild"-poster i flödet (de 5 senaste).
    # Galleri-roboten äger galleri.json – steg8 skriver bara rss.xml.
    galleri_poster = []
    try:
        for b in json.load(open('json/galleri.json', encoding='utf-8')).get('bilder', []):
            if b.get('_auto') and b.get('datum') and b.get('recept') and b.get('src'):
                galleri_poster.append(b)
    except Exception:
        pass
    galleri_poster.sort(key=lambda b: b.get('datum') or '', reverse=True)
    galleri_poster = galleri_poster[:5]
    g_bild_max = max((b.get('datum') or '' for b in galleri_poster), default='')

    def xml_t(t):
        return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    def pub_datum(laggd):
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', laggd or ''):
            return format_datetime(datetime(*[int(x) for x in laggd.split('-')],
                                           12, 0, tzinfo=timezone.utc))
        return ''

    item_rader = []
    flode = []   # (sorteringsdatum, xml) – recept + bilder blandas, nyast först
    for p in senaste:
        pub = pub_datum(p['laggd'])
        flode.append((p['laggd'] or '',
            '    <item>\n'
            '      <title>%s</title>\n'
            '      <link>%s</link>\n'
            '      <guid isPermaLink="true">%s</guid>\n'
            '%s%s'
            '      <category>%s</category>\n'
            '    </item>\n'
            % (xml_t(p['titel']), p['lank'], p['lank'],
               ('      <description>%s</description>\n' % xml_t(p['besk'])) if p['besk'] else '',
               ('      <pubDate>%s</pubDate>\n' % pub) if pub else '',
               xml_t(p['kat']))))
    for b in galleri_poster:
        pub = pub_datum(b.get('datum'))
        flode.append((b.get('datum') or '',
            '    <item>\n'
            '      <title>%s</title>\n'
            '      <link>%s</link>\n'
            '      <guid isPermaLink="true">%s</guid>\n'
            '      <description>Ny receptbild i galleriet: %s</description>\n'
            '%s'
            '      <category>galleri</category>\n'
            '    </item>\n'
            % (xml_t('🖼️ Ny bild: ' + (b.get('text') or 'Receptbild')),
               bas + b['recept'], xml_t(bas + b['src']),
               xml_t(b.get('text') or ''),
               ('      <pubDate>%s</pubDate>\n' % pub) if pub else '')))
    flode.sort(key=lambda t: t[0], reverse=True)
    item_rader = [xml for _, xml in flode]
    byggdatum = pub_datum(senaste[0]['laggd']) if senaste and senaste[0]['laggd'] else \
        format_datetime(datetime.now(timezone.utc))
    if g_bild_max and g_bild_max > (senaste[0]['laggd'] if senaste else ''):
        byggdatum = pub_datum(g_bild_max)   # nyaste bilden styr flödesdatumet
    rss = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<!-- PLATS: /rss.xml (AUTOGENERERAD av sjalvlakning.py steg8 - redigera inte for hand) -->\n'
           '<rss version="2.0">\n'
           '  <channel>\n'
           '    <title>Mitt Maskinkök – recept</title>\n'
           '    <link>%s</link>\n'
           '    <description>Verifierade recept för kökets maskiner – bakmaskin, airfryer, riskokare, blender med flera. De 30 senaste recepten + de 5 senaste receptbilderna.</description>\n'
           '    <language>sv</language>\n'
           '    <lastBuildDate>%s</lastBuildDate>\n'
           '%s'
           '  </channel>\n'
           '</rss>\n'
           % (bas, byggdatum, ''.join(item_rader)))
    gammal = open('rss.xml', encoding='utf-8').read() if os.path.exists('rss.xml') else ''
    if rss != gammal:
        with open('rss.xml', 'w', encoding='utf-8') as fp:
            fp.write(rss)
        rader.append('| rss.xml | 📰 RSS-flöde omgenererat (%d recept + %d galleribilder i flödet) |' % (len(senaste), len(galleri_poster)))


KAT_ORD = [
    ('kokt ris', 'tillbehor'), ('kokt potatis', 'tillbehor'), ('kokta potatis', 'tillbehor'), ('kokt pasta', 'tillbehor'), ('tillbehör', 'tillbehor'), ('tillbehor', 'tillbehor'),
    ('hund', 'husdjur'), ('husdjur', 'husdjur'),
    ('dressing', 'sas'), ('ketchup', 'sas'), ('majonnäs', 'sas'), ('aioli', 'sas'),
    ('sylt', 'sylt'), ('marmelad', 'sylt'),
    ('smulpaj', 'bakning'), ('paj', 'bakning'),
    ('glass', 'glass'), ('sorbet', 'glass'),
    ('shake', 'saft'), ('smoothie', 'saft'), ('slush', 'saft'), ('drink', 'saft'),
    ('saft', 'saft'), ('juice', 'saft'), ('dryck', 'saft'),
    ('snacks', 'snacks'), ('chips', 'snacks'), ('jerky', 'snacks'),
    ('pizzadeg', 'deg'), ('smuldeg', 'deg'),
    ('bröd', 'brod'), ('brod', 'brod'), ('limpa', 'brod'), ('pita', 'brod'), ('toast', 'brod'),
    ('deg', 'deg'),
    ('kaka', 'bakning'), ('muffin', 'bakning'), ('bulle', 'bakning'), ('bakning', 'bakning'),
    ('efterrätt', 'efterratt'), ('dessert', 'efterratt'),
    ('gryta', 'varmratt'), ('soppa', 'varmratt'), ('sås', 'varmratt'), ('sas', 'varmratt'),
    ('kyckling', 'varmratt'), ('kött', 'varmratt'), ('fisk', 'varmratt'),
    ('risotto', 'varmratt'), ('risgrynsgröt', 'varmratt'), ('ris', 'tillbehor'),
]


def steg8_mappvakt():
    """📁 MAPPVAKTEN (användarens regel: INGA lösa html-filer i recept/-
    roten): lösa recept flyttas till sin kategorimapp – kategori ur
    recept:kategori-metan, annars gissning på filnamn+titel+taggar,
    annars ovrigt/. Relativa sökvägar skrivs om (../ → ../../).
    Gamla flytt-stubbar RADERAS (användaren valde ren mapp före
    redirects). MALL-filer rörs aldrig."""
    import re as _re
    for f in sorted(glob.glob('recept/*.html')):
        namn = os.path.basename(f)
        if namn.upper().startswith('MALL') or namn.lower().startswith(('google', 'bingsiteauth', 'yandex_')):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                html = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in html[:500]:
            os.remove(f)
            rader.append('| recept/%s | 🗑️ stub raderad (ren rotmapp) |' % namn)
            continue
        m = _re.search(r'name="recept:kategori" content="([a-z]+)"', html)
        kat = m.group(1) if m else ''
        if not kat:
            m2 = _re.search(r'name="recept:(?:namn|taggar)" content="([^"]*)"', html)
            text = (namn + ' ' + (m2.group(1) if m2 else '')).lower()
            text = _re.sub(r'saftig\w*', '', text)   # "saftig" får ALDRIG trigga saft/
            orden = _re.split(r'[^a-zåäö]+', text)
            for ord_, k in KAT_ORD:
                traff = any(o == ord_ or (len(o) > len(ord_) and o.endswith(ord_))
                            for o in orden if o)
                if traff:
                    kat = k
                    break
        kat = kat or 'ovrigt'
        ny = _re.sub(r'((?:href|src|content)=["\'])\.\./', r'\1../../', html)
        ny = ny.replace("url('../", "url('../../").replace('url("../', 'url("../../')
        ny = ny.replace('PLATS: /recept/' + namn, 'PLATS: /recept/%s/%s' % (kat, namn))
        os.makedirs('recept/' + kat, exist_ok=True)
        with open('recept/%s/%s' % (kat, namn), 'w', encoding='utf-8') as fp:
            fp.write(ny)
        os.remove(f)
        rader.append('| recept/%s | 📁 flyttad till %s/ (mappvakten) |' % (namn, kat))


def steg9_receptstandard():
    """🧹 RECEPTSTANDARD-VAKTEN (användarens order: "håll alltid alla
    recept uppdaterade via robot"). Körs VARJE körning, för alltid:
    A) NÄRINGSBLOCK I INGREDIENSTABELLEN TAS BORT – SPEC-regeln är
       att sajten ALDRIG har statiska näringstabeller (live-kalkylen
       räknar mot databasen). Gamla konverterade recept har rubrikrad
       "📊 NÄRINGSVÄRDE" + kcal/Protein/Fett/Fiber-rader instoppade i
       tabellen → de förvirrar kalkylen. Tas bort med EXAKT-matchning
       på kända näringsord ("Proteinpulver (whey)" är alltid trygg).
    B) recept:kategori-METAN AUTOFYLLS ur mappnamnet när den saknas
       (självlärande: mappen är sanningen, ✏️-väljaren förvald rätt).
    FÖRBÄTTRAR ENDAST: tar aldrig bort ingredienser eller recepttext."""
    import re as _re
    NARINGSORD = {'kcal', 'energi', 'kalorier', 'protein', 'kolhydrater', 'kolhydrat',
                  'fett', 'mättat fett', 'fiber', 'socker', 'näringsvärde'}

    def rensa_tabell(m):
        inre = m.group(1)
        trs = _re.findall(r'<tr[^>]*>.*?</tr>', inre, _re.S)
        if not trs:
            return m.group(0)
        nya, i_block, bort = [], False, 0
        for tr in trs:
            tds = _re.findall(r'<td[^>]*>(.*?)</td>', tr, _re.S)
            c1 = _re.sub(r'<[^>]+>', '', tds[0]).strip() if tds else ''
            c2 = _re.sub(r'<[^>]+>', '', tds[1]).strip() if len(tds) > 1 else ''
            norm = _re.sub(r'^[^A-Za-zÅÄÖåäö0-9]+', '', c1).lower().rstrip(' :').strip()
            ar_rubrik = norm.startswith('näringsvärde')
            ar_narings = (norm in NARINGSORD
                          or bool(_re.fullmatch(r'per (skiva|portion|bit|styck|100 ?g).*', norm))
                          or bool(_re.fullmatch(r'hela (brödet|satsen|limpan|degen|grytan)', norm))
                          or bool(_re.fullmatch(r'[\d\s.,]+kcal', norm))
                          or norm.startswith('salt: ca') or norm.startswith('salthalt'))
            if ar_rubrik:
                i_block = True
                bort += 1
                continue
            if i_block and (ar_narings or not c2):
                bort += 1
                continue
            if i_block and c2 and not ar_narings:
                i_block = False          # blocket slut – riktiga rader igen
            if not i_block and ar_narings:
                bort += 1                # lös näringsrad utanför block
                continue
            nya.append(tr)
        if not bort:
            return m.group(0)
        rensa_tabell.bort += bort
        return m.group(0).replace(m.group(1), _ersatt_rader(inre, trs, nya))

    def _ersatt_rader(inre, gamla, nya):
        ut = inre
        behall = set(nya)
        for tr in gamla:
            if tr not in behall:
                ut = ut.replace(tr, '', 1)
        return ut

    for f in sorted(glob.glob('recept/*/*.html')):
        namn = os.path.basename(f)
        if namn.upper().startswith('MALL'):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                html = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in html[:500]:
            continue
        orig = html
        atg = []

        # --- A) näringsblock/näringsrader bort ur alla tabeller ---
        rensa_tabell.bort = 0
        html = _re.sub(r'<table[^>]*>(.*?)</table>', rensa_tabell, html, flags=_re.S)
        if rensa_tabell.bort:
            atg.append('%d näringsrader bort (live-kalkylen räknar)' % rensa_tabell.bort)

        # --- B) kategori-meta ur mappnamnet ---
        if 'name="recept:kategori"' not in html:
            kat = os.path.basename(os.path.dirname(f))
            ny_meta = '<meta name="recept:kategori" content="%s">\n' % kat
            ankare = _re.search(r'<meta name="recept:namn"[^>]*>\n?', html)
            if ankare:
                html = html[:ankare.end()] + ny_meta + html[ankare.end():]
            else:
                html = html.replace('</head>', ny_meta + '</head>', 1)
            atg.append('kategori-meta "%s" ifylld ur mappen' % kat)

        if html != orig:
            with open(f, 'w', encoding='utf-8') as fp:
                fp.write(html)
            rader.append('| %s | 🧹 %s (steg9 receptstandard) |' % (f, ' · '.join(atg)))


def steg10_maskinplacering():
    """📍 MASKINPLACERAREN (användarens order: "utforma alla befintliga
    och kommande recept så" = standardutformningen med maskinrutor VID
    sina steg, som nytt-recept genererar). Körs varje körning:
    Hittar KLUNGOR (≥2 ⚙️-maskinrutor direkt efter varandra följda av
    en odelad <ol>) och flyttar varje ruta till sitt steg – listan
    delas med start="N" (exakt samma mönster som nytt-recept).
    POSITION HÄRLEDS ALDRIG PÅ GISSNING – endast:
      a) ägarens egen "Steg N"-etikett i rubriken, eller
      b) rubrikens programnamn/programnummer återfinns i EXAKT ETT steg.
    Olösta rutor ligger kvar överst. Rutor utan ⚙️ (t.ex. ⭐-tips) och
    redan sektionerade recept (egna <ol> per ruta) röres aldrig.
    Idempotent: delade listor bildar inga klungor."""
    import re as _re

    def blockslut(html, start):
        i = start
        djup = 0
        while True:
            m = _re.compile(r'<div\b|</div>').search(html, i)
            if not m:
                return None
            djup += 1 if m.group(0) != '</div>' else -1
            i = m.end()
            if djup == 0:
                return i

    for f in sorted(glob.glob('recept/*/*.html')):
        namn = os.path.basename(f)
        if namn.upper().startswith('MALL'):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                html = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in html[:500]:
            continue
        if '<ol start=' in html:
            continue   # redan sektionerad/delad – standardformatet finns

        # --- hitta klungan: run av ⚙️-rutor + direkt följande <ol> ---
        pos0 = html.find('<div class="machine-step">')
        run = []
        olst = -1
        i = pos0
        while i != -1:
            slut = blockslut(html, i)
            if slut is None:
                break
            block = html[i:slut]
            if '⚙️' not in block[:250]:
                break                      # ⭐-tips m.m. – avbryt klungan
            run.append((i, slut, block))
            rest = html[slut:]
            hopp = len(rest) - len(rest.lstrip())
            nxt = slut + hopp
            if html.startswith('<div class="machine-step">', nxt):
                i = nxt
                continue
            i = -1
            olst = nxt if html.startswith('<ol>', nxt) else -1
        if len(run) < 2 or olst == -1:
            continue

        olslut = html.find('</ol>', olst)
        if olslut == -1:
            continue
        olinre = html[olst + 4:olslut]
        lis = _re.findall(r'<li\b.*?</li>', olinre, _re.S)
        if len(lis) < 2:
            continue
        litext = [_re.sub(r'<[^>]+>', ' ', x).lower() for x in lis]

        # --- härleda position per ruta (aldrig gissning) ---
        placerade, kvar = [], []
        for _, _, block in run:
            h3m = _re.search(r'<h3>(.*?)</h3>', block, _re.S)
            h3txt = _re.sub(r'<[^>]+>', '', h3m.group(1)) if h3m else ''
            sm = _re.search(r'Steg\s+(\d+)', h3txt)
            pos = None
            if sm and 1 <= int(sm.group(1)) <= len(lis):
                pos = int(sm.group(1))
            else:
                seg = h3txt.split('·', 1)[1] if '·' in h3txt else ''
                ordn = _re.findall(r'[a-zåäö]{4,}', seg.lower())
                num = _re.search(r'(\d+)\.', seg)
                traff = set()
                for idx, lt in enumerate(litext):
                    if any(w in lt for w in ordn) or (num and ('program ' + num.group(1)) in lt):
                        traff.add(idx + 1)
                if len(traff) == 1:
                    pos = traff.pop()
            (placerade if pos else kvar).append((pos, block))
        if not placerade:
            continue

        # --- bygg om: olösta rutor först, sedan interfolierad lista ---
        ny = ''.join(b + '\n\n  ' for _, b in kvar)
        oppen = False
        for k, li in enumerate(lis, 1):
            har = [b for p, b in placerade if p == k]
            if har:
                if oppen:
                    ny += '\n  </ol>\n\n  '
                    oppen = False
                ny += '\n\n  '.join(har) + '\n\n  '
            if not oppen:
                ny += '<ol' + (' start="%d"' % k if k > 1 else '') + '>\n    '
                oppen = True
            ny += li + '\n    '
        if oppen:
            ny = ny.rstrip() + '\n  </ol>'
        nyhtml = html[:run[0][0]] + ny + html[olslut + 5:]

        # --- säkerhetsnät: ingen text får försvinna/tillkomma ---
        # (anagram-jämförelse: flytten ÄNDRAR ordningen avsiktligt,
        #  men varenda tecken måste finnas kvar exakt en gång)
        def badtext(s):
            return _re.sub(r'\s+', '', _re.sub(r'<[^>]+>', '', s))
        if sorted(badtext(nyhtml)) != sorted(badtext(html)):
            rader.append('| %s | ⚠️ steg10 AVBRUTEN (textdiff – ingen ändring) |' % f)
            continue
        with open(f, 'w', encoding='utf-8') as fp:
            fp.write(nyhtml)
        rader.append('| %s | 📍 %d maskinrutor till sina steg, %d kvar överst (steg10) |'
                     % (f, len(placerade), len(kvar)))


def steg11_portioner():
    """🍽️ PORTIONSVAKTEN (användarens order: "alla befintliga och
    kommande recept redigeras enligt denna – står det st/frallor i
    receptet är portionsstorleken DEN, låst; live-kalkylen visar
    både hela satsen och per styck"). Körs varje körning:
    Saknar receptet recept:portioner-metan hämtas antalet ur
    ÄGARENS EGNA text – aldrig gissning, endast explicita mönster:
      a) total-raden ("880 g · 8 frallor à 110 g")
      b) beskrivnings-metan ("8 kompakta frallor")
      c) titeln ("4×250 g" → 4 st)
    → <meta name="recept:portioner" content="8 frallor"> skrivs in.
    Befintlig meta skrivs ALDRIG över (ägardata)."""
    import re as _re
    ORD = (r'(frallor|bullar|bollar|bitar|portioner|skivor|kakor|muffins|'
           r'pizzor|glas|burkar|klickar|v[åa]fflor|pannkakor|limpor|'
           r'hundportioner|b[äa]gare|tumblers?|st)')

    for f in sorted(glob.glob('recept/*/*.html')):
        namn = os.path.basename(f)
        if namn.upper().startswith('MALL'):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                html = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in html[:500]:
            continue
        if 'name="recept:portioner"' in html:
            continue

        fynd = None
        # a) total-raden
        tm = _re.search(r'class="total">.*?</tr>', html, _re.S)
        if tm:
            m = _re.search(r'(\d{1,2})\s*' + ORD + r'\b', _re.sub(r'<[^>]+>', ' ', tm.group(0)), _re.I)
            if m:
                fynd = (m.group(1), m.group(2))
        # b) beskrivningen
        if not fynd:
            bm = _re.search(r'name="recept:beskrivning" content="([^"]*)"', html)
            if bm:
                m = _re.search(r'(\d{1,2})\s*(?:kompakta\s+|sm[åa]\s+|stora\s+)?' + ORD + r'\b', bm.group(1), _re.I)
                if m:
                    fynd = (m.group(1), m.group(2))
        # c) titeln: "4×250 g" / "4 x 250 g" → 4 st
        if not fynd:
            tt = _re.search(r'<title>([^<]*)</title>', html)
            if tt:
                m = _re.search(r'(\d{1,2})\s*[x×]\s*\d{2,4}\s*g', tt.group(1), _re.I)
                if m:
                    fynd = (m.group(1), 'st')
        if not fynd:
            continue
        antal, ord = int(fynd[0]), fynd[1].lower()
        if antal < 2 or antal > 48:
            continue   # 1 st/orimligt → ingen portionsuppdelning

        ny_meta = '<meta name="recept:portioner" content="%d %s">\n' % (antal, ord)
        ank = _re.search(r'<meta name="recept:namn"[^>]*>\n?', html)
        if ank:
            html = html[:ank.end()] + ny_meta + html[ank.end():]
        else:
            html = html.replace('</head>', ny_meta + '</head>', 1)
        with open(f, 'w', encoding='utf-8') as fp:
            fp.write(html)
        rader.append('| %s | 🍽️ recept:portioner "%d %s" ur receptets text (steg11) |' % (f, antal, ord))


def steg12_beskrivningar():
    """📝 META-DESCRIPTION-ROBOTEN (användarens order 2026-11-01:
    "kan robot fixa?"): Google skriver egen (sämre) text när
    <meta name="description"> saknas → skriver in en STATISK
    description i varje receptfil som saknar en. Texten byggs
    ENDAST ur receptets egna metadata – aldrig påhittad:
      namn (recept:namn) + beskrivning (recept:beskrivning)
      + maskinnamnen ur recept:maskiner ("Lagas i X + Y.")
    Max ~155 tecken (Googles klippgräns). Befintlig description
    skrivs ALDRIG över (ägardata). Idempotent."""
    import re as _re
    for f in sorted(glob.glob('recept/*/*.html')):
        namn_fil = os.path.basename(f)
        if namn_fil.upper().startswith('MALL'):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                html = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in html[:500]:
            continue
        if '<meta name="description"' in html:
            continue
        nm = _re.search(r'name="recept:namn" content="([^"]*)"', html)
        if not nm or not nm.group(1).strip():
            continue   # utan namn-meta gissar vi ingenting
        namn = nm.group(1).strip()
        bm = _re.search(r'name="recept:beskrivning" content="([^"]*)"', html)
        beskr = bm.group(1).strip() if bm else ''
        # 🔧 maskinnamn ur recept:maskiner: "Etikett: Namn · program | ..."
        masknamn = []
        mm = _re.search(r'name="recept:maskiner" content="([^"]*)"', html)
        if mm:
            for seg in mm.group(1).split('|'):
                m2 = _re.search(r':\s*([^:·|]+?)\s*·', seg)
                if m2:
                    n2 = m2.group(1).strip()
                    if n2 and n2 not in masknamn:
                        masknamn.append(n2)
        delar = [namn if namn.endswith(('.', '!', '?')) else namn + '.']
        if beskr:
            delar.append(beskr if beskr.endswith(('.', '!', '?')) else beskr + '.')
        if masknamn:
            delar.append('Lagas i %s.' % ' + '.join(masknamn[:3]))
        text = ' '.join(delar)
        if len(text) > 155:
            text = text[:152]
            if ' ' in text:
                text = text[:text.rfind(' ')]   # klipp vid ordgräns
            text = text.rstrip('.,;:· ') + '…'
        text = text.replace('"', '&quot;')
        ny = '<meta name="description" content="%s">\n' % text
        ank = _re.search(r'</title>\s*\n', html)
        if ank:
            html = html[:ank.end()] + ny + html[ank.end():]
        else:
            html = html.replace('</head>', ny + '</head>', 1)
        with open(f, 'w', encoding='utf-8') as fp:
            fp.write(html)
        rader.append('| %s | 📝 meta description ur receptets egna metadata (steg12) |' % f)


def steg13_kategorivakt():
    """🗂️ KATEGORIVAKTEN (punkt 170, användarens order "placera alla
    recept i rätt kategori, robot som alltid kontrollerar"): METAN
    STYR. Ligger en fil i en annan mapp än recept:kategori-metan
    pekar på flyttas den dit (samma djup → inga sökvägsändringar,
    PLATS-raden uppdateras, gamla filen raderas – ren mapp-policyn
    från steg8). Ägaren byter kategori genom att ändra metan (eller
    ✏️-väljaren) – roboten verkställer. Ogiltig kategori ignoreras."""
    import re as _re
    GILTIGA = {'matratt', 'tillbehor', 'husdjur', 'sas', 'sylt', 'saft', 'glass', 'snacks',
               'brod', 'deg', 'bakning', 'efterratt', 'varmratt', 'ovrigt'}
    for f in sorted(glob.glob('recept/*/*.html')):
        namn = os.path.basename(f)
        if namn.upper().startswith('MALL'):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                html = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in html[:500]:
            continue
        mapp = f.split('/')[1]
        m = _re.search(r'name="recept:kategori" content="([a-z]+)"', html)
        if not m:
            continue
        kat = m.group(1)
        if kat not in GILTIGA or kat == mapp:
            continue
        ny = html.replace('PLATS: /recept/%s/' % mapp, 'PLATS: /recept/%s/' % kat)
        os.makedirs('recept/' + kat, exist_ok=True)
        with open('recept/%s/%s' % (kat, namn), 'w', encoding='utf-8') as fp:
            fp.write(ny)
        os.remove(f)
        rader.append('| recept/%s/%s | 🗂️ flyttad %s → %s (kategorimetan styr, steg13) |' % (kat, namn, mapp, kat))


def steg14_titelstandard(maskiner):
    """🏷️ TITELSTANDARDEN (punkt 170, användarens order "justera titeln
    – t.ex. Snabba frallor – Bakmaskin"): recept vars namn saknar
    maskintyp får " – Typ" tillagt – MEN ENDAST när receptets ALLA
    maskiner (recept:maskiner-metan) har SAMMA typ. Flera typer eller
    okänd maskin → hoppas över (aldrig gissning). Namnet byts i HELA
    filen (title/h1/og/schema/description) via exakt strängbyte."""
    import re as _re, html as _h
    kand = {}
    for m in maskiner.values():   # lasta_maskiner() ger {fil: data}
        typ = str(m.get('typ', '')).split('/')[0].strip()
        if not typ:
            continue
        for k in (str(m.get('varumarke', '')), str(m.get('modellnamn', '')).split(' ')[0]):
            k = k.strip().lower()
            if len(k) >= 3:
                kand.setdefault(k, set()).add(typ)
    # 🛡️ tvetydiga nycklar KASTAS ("ninja" = airfryer+glassmaskin+matberedare)
    nycklar = [(k, t.pop()) for k, t in kand.items() if len(t) == 1]
    TYPORD = _re.compile(r'bakmaskin|airfryer|air fryer|riskokare|glassmaskin|pizzaugn|'
                         r'torkautomat|slush|smörgåsgrill|tryckkokare|creami|multikokare|'
                         r'blender|skärmaskin|slowcooker', _re.I)
    for f in sorted(glob.glob('recept/*/*.html')):
        bn = os.path.basename(f)
        if bn.upper().startswith('MALL'):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                html = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in html[:500]:
            continue
        nm = _re.search(r'name="recept:namn" content="([^"]*)"', html)
        mm = _re.search(r'name="recept:maskiner" content="([^"]*)"', html)
        if not nm or not mm:
            continue
        namn = nm.group(1)
        if TYPORD.search(_h.unescape(namn)):
            continue   # typen finns redan i namnet
        if any(k in namn.lower() for k, _t in nycklar):
            continue   # modell/varumärke redan i namnet → ingen dubblering
        typer = set()
        okand = False
        for seg in mm.group(1).split('|'):
            fore = seg.split('·')[0].lower()
            traff = ''
            for k, t in nycklar:
                if k in fore:
                    traff = t
                    break
            if traff:
                typer.add(traff)
            else:
                okand = True
        if okand or len(typer) != 1:
            continue   # 🛡️ aldrig gissning
        typ = list(typer)[0]
        nytt = namn + ' – ' + typ
        with open(f, 'w', encoding='utf-8') as fp:
            fp.write(html.replace(namn, nytt))
        rader.append('| %s | 🏷️ titel → "%s" (steg14) |' % (f, _h.unescape(nytt)[:60]))


def steg14b_brodtitlar():
    """🍞 BRÖDTITELVAKTEN (SPEC-punkt 187, användarens order "skriv
    alltid limpa/fralla i titeln vid bröd"): brödrecept vars namn
    saknar ett formord (limpa/frallor/bullar/pita...) kompletteras –
    MEN ENDAST när ägarens meta (recept:portioner) entydigt anger
    formen ("1 limpa" / "8 frallor"). Roboten kan ALDRIG själv avgöra
    limpa vs frallor – utan tydlig meta loggas en varning istället
    (ägarens order styr metas, roboten verkställer)."""
    import re as _re, html as _h
    FORMORD = _re.compile(r'limp|frall|bull|boll|pita|baguett|knäck|skorp|scon|tortilla', _re.I)
    for f in sorted(glob.glob('recept/brod/*.html')):
        bn = os.path.basename(f)
        if bn.upper().startswith('MALL'):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                html = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in html[:500]:
            continue
        nm = _re.search(r'name="recept:namn" content="([^"]*)"', html)
        if not nm:
            continue
        namn = nm.group(1)
        if FORMORD.search(_h.unescape(namn)):
            continue   # formordet finns redan i namnet
        pm = _re.search(r'name="recept:portioner" content="([^"]*)"', html)
        port = (pm.group(1) if pm else '').lower()
        if 'limp' in port:
            form = ' (limpa)'
        elif 'frall' in port:
            form = ' (frallor)'
        else:
            rader.append('| %s | ⚠️ brödtitel saknar limpa/frallor och metan är otydlig – ägarorder krävs (steg14b) |' % f)
            continue
        nytt = namn + form
        with open(f, 'w', encoding='utf-8') as fp:
            fp.write(html.replace(namn, nytt))
        rader.append('| %s | 🍞 brödtitel → "%s" (steg14b) |' % (f, _h.unescape(nytt)[:60]))


def steg16_programvakten(maskiner):
    """🚫 PROGRAMVAKTEN (SPEC 225, ägarens order "bakmaskinens bake-
    program ska ej användas, endast degprogrammet"): program märkta
    anvands_ej i maskin-json får inte förekomma i receptens
    recept:maskiner-meta. ENDAST RAPPORT – roboten ändrar aldrig
    recept själv (ägarens order styr, agenten verkställer)."""
    import re as _re
    sparr = []   # (maskinnamn-nyckel, programnamn)
    for m in maskiner.values():
        namn = (str(m.get('varumarke', '')) + ' ' + str(m.get('modellnamn', ''))).strip()
        for pr in m.get('program', []):
            if pr.get('anvands_ej') and pr.get('namn'):
                sparr.append((namn.lower(), str(pr['namn'])))
    if not sparr:
        return
    for f in sorted(glob.glob('recept/*/*.html')):
        try:
            with open(f, encoding='utf-8') as fp:
                html = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in html[:500]:
            continue
        mm = _re.search(r'name="recept:maskiner" content="([^"]*)"', html)
        mm2 = _re.search(r'name="recept:maskinalt" content="([^"]*)"', html)
        if not mm and not mm2:
            continue
        meta = (mm.group(1) if mm else '') + '|' + (mm2.group(1) if mm2 else '')
        for seg in meta.split('|'):
            seg_l = seg.lower()
            for mnamn, pnamn in sparr:
                if mnamn and mnamn.split(' ')[0] in seg_l and pnamn.lower() in seg_l:
                    rader.append('| %s | 🚫 spärrat program i metan: "%s" (%s) – ägarorder krävs (steg16) |' % (f, pnamn, mnamn))


def steg17_internlankar():
    """🔗 INTERNLÄNK-ROBOTEN (SPEC 202, förslag 1006): stegtexter som
    nämner ett annat recepts EXAKTA titel (recept:namn, ≥10 tecken)
    länkas automatiskt. ENDAST exakt strängmatch i rena textnoder
    inne i <li> – aldrig fuzzy, aldrig inuti befintliga länkar
    (gissningsförbudet). Max en länk per receptpar och fil."""
    import re as _re
    from urllib.parse import quote
    titlar = []
    for f in sorted(glob.glob('recept/*/*.html')):
        if os.path.basename(f).upper().startswith('MALL'):
            continue
        try:
            with open(f, encoding='utf-8') as fp:
                h = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in h[:500]:
            continue
        nm = _re.search(r'name="recept:namn" content="([^"]{10,})"', h)
        if nm:
            titlar.append((nm.group(1), f))
    for f in sorted(glob.glob('recept/*/*.html')):
        try:
            with open(f, encoding='utf-8') as fp:
                h = fp.read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in h[:500]:
            continue
        orig = h
        for namn, mal in titlar:
            if mal == f or namn not in h:
                continue
            rel = '../' + '/'.join(quote(x) for x in mal.split('/')[1:])
            if rel in h:
                continue   # redan länkad
            lankad = [False]
            def fixa_li(m):
                if lankad[0]:
                    return m.group(0)
                block = m.group(0)
                if namn not in block or '<a' in block:
                    return block   # länkar redan i steget → rör inte
                delar = _re.split(r'(<[^>]+>)', block)
                for i, d in enumerate(delar):
                    if not d.startswith('<') and namn in d:
                        delar[i] = d.replace(namn, '<a href="' + rel + '">' + namn + '</a>', 1)
                        lankad[0] = True
                        break
                return ''.join(delar)
            h = _re.sub(r'<li[^>]*>.*?</li>', fixa_li, h, flags=_re.S)
            if lankad[0]:
                rader.append('| %s | 🔗 internlänk → %s (steg17) |' % (f, os.path.basename(mal)))
        if h != orig:
            with open(f, 'w', encoding='utf-8') as fp:
                fp.write(h)


def steg18_affiliaterot():
    """🔗 AFFILIATE-RÖTVAKTEN (SPEC 209, förslag 1023): kollar alla
    produkt-/butikslänkar (ingrediensernas lank + maskinernas lankar).
    404/410 = DÖD länk → rapportrad. Botskydd (403/405/429/503 även
    efter GET-försök) rapporteras ALDRIG (inga falsklarm). ENDAST
    RAPPORT – roboten tar aldrig bort länkar själv."""
    import json as _json
    import urllib.request
    import urllib.error
    urler = set()
    try:
        d = _json.load(open('json/ingredienser.json', encoding='utf-8'))
        for i in d.get('ingredienser', []):
            u = str(i.get('lank') or '')
            if u.startswith('http'):
                urler.add(u)
    except Exception:
        pass
    for f in sorted(glob.glob('json/maskiner/*.json')):
        try:
            m = _json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        ln = m.get('lankar') or {}
        if isinstance(ln, dict):
            for u in ln.values():
                if isinstance(u, str) and u.startswith('http'):
                    urler.add(u)
    UA = {'User-Agent': 'Mozilla/5.0 (compatible; MittMaskinkok-lankvakt)'}

    def status_for(u, metod):
        req = urllib.request.Request(u, method=metod, headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=8) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception:
            return None

    kollade = 0
    for u in sorted(urler):
        if kollade >= 80:
            break
        kollade += 1
        st = status_for(u, 'HEAD')
        if st in (403, 405, 429, 503) or st is None:
            st = status_for(u, 'GET')
        if st in (404, 410):
            rader.append('| %s | 🔗 DÖD produktlänk (HTTP %d) – byt via ✏️-dialogen (steg18) |' % (u[:90], st))
        elif st is None:
            rader.append('| %s | 🔗 gick inte att nå (nätfel/timeout) – kontrollera manuellt (steg18) |' % u[:90])


def steg19_intaktsvakt():
    """💰 INTÄKTSVAKTEN (SPEC 250 del A, ägarens order 2026-11-16
    "robot som genererar intäkt"): varje maskin i json/maskiner/
    ska ha en KÖPVÄG – giltig ASIN (10 tecken A-Z/0-9), lankar.kop
    eller en butiker-post. Saknas → rapportrad. Trasigt ASIN-format
    flaggas. ENDAST RAPPORT – roboten HITTAR ALDRIG PÅ produktlänkar
    (ägarens regel: exakta länkar klistras in via ✏️-dialogen)."""
    import json as _json
    import re as _re
    for f in sorted(glob.glob('json/maskiner/*.json')):
        try:
            m = _json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        if not isinstance(m, dict) or not m.get('id'):
            continue
        asin = str(m.get('asin') or '').strip().upper()
        ln = m.get('lankar') or {}
        bt = m.get('butiker') or {}
        asin_ok = bool(_re.fullmatch(r'[A-Z0-9]{10}', asin))
        kop_ok = isinstance(ln, dict) and str(ln.get('kop') or '').startswith('http')
        butik_ok = isinstance(bt, dict) and any(str(v).startswith('http') for v in bt.values())
        if asin and not asin_ok:
            rader.append('| %s | 💰 ASIN ser fel ut ("%s" – ska vara exakt 10 tecken A-Z/0-9) (steg19) |' % (f, asin[:20]))
        if not (asin_ok or kop_ok or butik_ok):
            rader.append('| %s | 💰 köpväg saknas (ingen asin/kop-länk/butik) – utan den kan maskinen aldrig ge intäkt; lägg in via ✏️-dialogen (steg19) |' % f)



def steg20_bildoptimering():
    """🖼️ BILDOPTIMERINGS-ROBOTEN (SPEC 51, förslag 1046): krymper
    tunga bilder i images/ automatiskt – max 1280 px bred, JPEG
    kvalitet 82. Skriver ENDAST om nya filen blir minst 10 % mindre
    (annars rörs ingenting). PNG-ikoner/logga hoppas över (genomskinlighet).
    Saknas Pillow på byggmaskinen hoppas steget över med en loggrad."""
    try:
        from PIL import Image
    except ImportError:
        print('steg20: Pillow saknas - bildsteget hoppas over (ofarligt).')
        return
    SKYDDADE = ('logo', 'icon-')
    for fil in sorted(glob.glob('images/**/*.*', recursive=True)):
        namn = os.path.basename(fil).lower()
        if not namn.endswith(('.jpg', '.jpeg', '.png')):
            continue
        if any(namn.startswith(sk) for sk in SKYDDADE):
            continue
        try:
            fore = os.path.getsize(fil)
            img = Image.open(fil)
            w, h = img.size
            if fore < 120 * 1024 and w <= 1280:
                continue
            if w > 1280:
                img = img.resize((1280, round(h * 1280 / w)), Image.LANCZOS)
            tmp = fil + '.optimerad'
            if namn.endswith('.png') and img.mode in ('RGBA', 'LA', 'P'):
                img.save(tmp, 'PNG', optimize=True)
            else:
                img.convert('RGB').save(tmp, 'JPEG', quality=82, optimize=True, progressive=True)
            efter = os.path.getsize(tmp)
            if efter < fore * 0.9:
                os.replace(tmp, fil)
                rader.append('| %s | 🖼️ bild krympt %d → %d kB |' % (os.path.basename(fil), fore // 1024, efter // 1024))
            else:
                os.remove(tmp)
        except Exception as e:
            print('steg20: hoppar %s (%s)' % (fil, e))




def steg21_maskinrecept(maskiner):
    """🔗 MASKIN→RECEPT-KARTAN (SPEC 269, ägarorder 2026-07-05 "bättre
    recept/maskinhantering"): bygger json/maskin-recept.json ur varje
    recepts recept:maskiner-meta (samma matcha_maskin som energisteget):
      · maskiner: { maskin-id: [ {fil, namn, emoji} … ] }  → maskinkorten
        i databasen listar sina recept
      · utan_maskin: [ … ]  → ägaren ser direkt vilka recept som saknar
        maskinkoppling (ofta glömd/felstavad meta)
    Skrivs ENDAST vid förändring (ingen onödig commit)."""
    ut = {'_plats': '/json/maskin-recept.json  (byggs av självläkningens steg 21 – ändra ALDRIG för hand)',
          'maskiner': {}, 'utan_maskin': []}
    for f in sorted(glob.glob('recept/*/*.html')):
        namn_fil = os.path.basename(f)
        if 'MALL' in namn_fil.upper() or re.match(r'^(google|bingsiteauth|yandex_)', namn_fil, re.I):
            continue
        try:
            html = open(f, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        def meta(n):
            m = re.search(r'name="recept:%s"\s+content="([^"]*)"' % n, html)
            return m.group(1).strip() if m else ''
        post = {'fil': f.split('recept/', 1)[1],
                'namn': meta('namn') or namn_fil.replace('.html', '').replace('-', ' '),
                'emoji': meta('emoji') or '🍽️'}
        ids = set()
        for del_ in meta('maskiner').split('|'):
            mid = matcha_maskin(del_.strip(), maskiner)
            if mid:
                ids.add(mid)
        if ids:
            for mid in sorted(ids):
                ut['maskiner'].setdefault(mid, []).append(post)
        else:
            ut['utan_maskin'].append(post)
    for lista in ut['maskiner'].values():
        lista.sort(key=lambda x: x['namn'].lower())
    ut['utan_maskin'].sort(key=lambda x: x['namn'].lower())
    FIL = 'json/maskin-recept.json'
    try:
        gammal = json.load(open(FIL, encoding='utf-8'))
    except Exception:
        gammal = None
    if gammal != ut:
        json.dump(ut, open(FIL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        rader.append('| %s | 🔗 maskin→recept-kartan omritad (%d maskiner, %d recept utan koppling) |' %
                     (FIL, len(ut['maskiner']), len(ut['utan_maskin'])))




def steg22_ingredienssynk():
    """🔄 INGREDIENS-SYNKEN (SPEC 271, ägarorder 2026-07-05 "bättre synk
    av ingredienser mot recept"): går igenom VARJE ingrediensrad i VARJE
    recept och matchar mot json/ingredienser.json med EXAKT samma
    normalisering och poängtrappa som kalkyl.js (alias=100, exakt=100,
    prefix=80, alla ord=60, 2 ord=40, enda ordet=30; under 30 = miss).
    Skriver json/ingrediens-synk.json:
      · osynkade  – rader utan träff (= pris/kcal saknas i kalkylen!)
      · tvetydiga – rader med flera lika bra kandidater (väljaren i
        kalkylen löser dem per besökare, men ett alias löser för alla)
      · oanvanda  – databasposter som inget recept använder (städinfo)
    Skrivs ENDAST vid förändring. Robotägd fil – ändras aldrig för hand."""
    try:
        db = json.load(open('json/ingredienser.json', encoding='utf-8')).get('ingredienser', [])
    except Exception:
        return
    def norm(t):
        t = str(t).lower()
        t = re.sub(r'\([^)]*\)', '', t)
        t = t.replace('å', 'a').replace('ä', 'a').replace('ö', 'o')
        return re.sub(r'[^a-z0-9%]+', ' ', t).strip()
    dbn = [(post, norm(post.get('namn', '')),
            [norm(a) for a in post.get('alias', [])]) for post in db]
    def matcha(n):
        best, lista = 0, []
        for post, d, alias in dbn:
            score = 100 if n in alias else 0
            if not score:
                if d == n:
                    score = 100
                elif n.startswith(d) or d.startswith(n):
                    score = 80
                else:
                    dw = [w for w in d.split(' ') if len(w) > 2]
                    hits = sum(1 for w in dw if ' ' + w + ' ' in ' ' + n + ' ')
                    if dw and hits == len(dw):
                        score = 60
                    elif hits >= 2:
                        score = 40
                    elif hits == 1 and len(dw) == 1:
                        score = 30
            if score > best:
                best, lista = score, [post]
            elif score == best and score >= 30:
                lista.append(post)
        return best, lista

    osynk, tvety, anvanda = {}, {}, set()
    rader_tot = 0
    for f in sorted(glob.glob('recept/*/*.html')):
        bas = os.path.basename(f)
        if 'MALL' in bas.upper() or re.match(r'^(google|bingsiteauth|yandex_)', bas, re.I):
            continue
        try:
            html = open(f, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        rel = f.split('recept/', 1)[1]
        # 🆕 moderna recept (sparade via ✏️): mk-ing2-tabell med data-attribut
        par = [(mm.group(1), mm.group(2)) for mm in
               re.finditer(r'<tr[^>]*data-namn="([^"]*)"[^>]*data-mangd="([^"]*)"', html)]
        if not par:
            m = re.search(r'Ingredienser[^<]*</h2>\s*<table[^>]*>(.*?)</table>', html, re.S)
            if not m:
                continue
            par = re.findall(r'<tr><td>(.*?)</td><td>(.*?)</td>', m.group(1))
        for td1, td2 in par:
            namn = re.sub(r'<[^>]+>', '', td1).replace('💧', '').strip()
            mangd = re.sub(r'<[^>]+>', '', td2).strip()
            # 🧹 äldre recept har ALLT i en tabell: steg/rubriker/tips har
            # TOM mängdcell – bara rader med mängd är ingredienser
            if not namn or not mangd:
                continue
            # 🧹 meningsheuristiken: stegtext som smugit sig in i gamla
            # ingredienstabeller (slutar med punkt, börjar med stegnummer,
            # eller är en hel mening) är INTE ingredienser
            kort = re.sub(r'\([^)]*\)', '', namn).strip()
            if (kort.endswith('.') or kort.endswith(':') or
                    re.match(r'^\d+\.', kort) or len(kort.split()) > 6):
                continue
            rader_tot += 1
            n = norm(namn)
            if not n:
                continue
            best, lista = matcha(n)
            if best < 30:
                post = osynk.setdefault(namn, {'namn': namn, 'antal': 0, 'recept': []})
                post['antal'] += 1
                if rel not in post['recept']:
                    post['recept'].append(rel)
            else:
                for kand in lista:
                    anvanda.add(kand.get('id') or kand.get('namn'))
                if len(lista) > 1:
                    post = tvety.setdefault(namn, {'namn': namn, 'antal': 0,
                                                   'kandidater': [k.get('namn') for k in lista]})
                    post['antal'] += 1
    oanv = sorted(p.get('namn', '') for p in db
                  if (p.get('id') or p.get('namn')) not in anvanda)
    ut = {'_plats': '/json/ingrediens-synk.json  (byggs av självläkningens steg 22 – ändra ALDRIG för hand)',
          'stat': {'rader': rader_tot, 'osynkade': len(osynk), 'tvetydiga': len(tvety), 'oanvanda': len(oanv)},
          'osynkade': sorted(osynk.values(), key=lambda x: -x['antal']),
          'tvetydiga': sorted(tvety.values(), key=lambda x: -x['antal']),
          'oanvanda': oanv}
    FIL = 'json/ingrediens-synk.json'
    try:
        gammal = json.load(open(FIL, encoding='utf-8'))
    except Exception:
        gammal = None
    if gammal != ut:
        json.dump(ut, open(FIL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        rader.append('| %s | 🔄 ingrediens-synken omritad: %d osynkade, %d tvetydiga, %d oanvända |' %
                     (FIL, len(osynk), len(tvety), len(oanv)))




def steg23_prishistorik():
    """📉 PRISHISTORIKEN (SPEC 273, förslag 1169): kokar ihop
    json/prishistorik.json ur dygnsbackuparna i backup/ingredienser/ –
    en prisserie per ingrediens (datum ur filnamnet). Efterföljande
    punkter med OFÖRÄNDRAT pris slås ihop (första+sista behålls) så
    filen förblir liten. Robotägd fil – ritas bara om vid förändring."""
    serier = {}
    for f in sorted(glob.glob('backup/ingredienser/ingredienser-????-??-??.json')):
        datum = os.path.basename(f)[13:23]
        try:
            poster = json.load(open(f, encoding='utf-8')).get('ingredienser', [])
        except Exception:
            continue
        for p_ in poster:
            namn = p_.get('namn', '')
            pris = p_.get('pris_kr_per_kg')
            if not namn or not isinstance(pris, (int, float)):
                continue
            serier.setdefault(namn, []).append([datum, round(float(pris), 2)])
    # dagens läge som sista punkt
    try:
        idag = str(date.today())
        for p_ in json.load(open('json/ingredienser.json', encoding='utf-8')).get('ingredienser', []):
            namn, pris = p_.get('namn', ''), p_.get('pris_kr_per_kg')
            if namn and isinstance(pris, (int, float)):
                sr = serier.setdefault(namn, [])
                if not sr or sr[-1][0] != idag:
                    sr.append([idag, round(float(pris), 2)])
    except Exception:
        pass
    # komprimera: mittenpunkter med samma pris som grannarna tas bort
    for namn in serier:
        sr, ut = serier[namn], []
        for i, pkt in enumerate(sr):
            if 0 < i < len(sr) - 1 and sr[i - 1][1] == pkt[1] == sr[i + 1][1]:
                continue
            ut.append(pkt)
        serier[namn] = ut
    utfil = {'_plats': '/json/prishistorik.json  (byggs av självläkningens steg 23 ur dygnsbackuparna – ändra ALDRIG för hand)',
             'serier': dict(sorted(serier.items()))}
    FIL = 'json/prishistorik.json'
    try:
        gammal = json.load(open(FIL, encoding='utf-8'))
    except Exception:
        gammal = None
    if gammal != utfil:
        json.dump(utfil, open(FIL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        rader.append('| %s | 📉 prishistoriken omkokt (%d ingredienser) |' % (FIL, len(serier)))






def steg27_systembolagspriser():
    """🔞 SPEC 317 (agarorder 2026-11-29 "aven pris fran systembolaget"):
    manadsvis prisuppdatering for ingredienser med systembolaget.se-lank.
    Hamtar priceInclVat/volume/alcoholPercentage ur produktsidans
    __NEXT_DATA__, raknar kr/kg med spritdensitet (1 - 0.0015 x alk%).
    ROR ALDRIG naringstal (konverterarregeln 275: aldrig ta bort data).
    Kors bara nar posten ar >= 30 dagar gammal - "auto-uppdateras
    manadsvis" precis som butikslankarna."""
    import urllib.request
    FIL = 'json/ingredienser.json'
    try:
        db = json.load(open(FIL, encoding='utf-8'))
    except Exception:
        return
    andrad = False
    idag = date.today()
    for p in db.get('ingredienser', []):
        u = str(p.get('lank') or '')
        if 'systembolaget.se' not in u:
            continue
        try:
            alder = (idag - date.fromisoformat(str(p.get('uppdaterad') or '2000-01-01'))).days
        except Exception:
            alder = 9999
        if alder < 30:
            continue
        m = re.search(r'-(\d+)/?$', u.split('?')[0])
        if not m:
            continue
        pnr = m.group(1)
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
            html = urllib.request.urlopen(req, timeout=25).read().decode('utf-8', 'ignore')
            nd = re.search(r'<script id="__NEXT_DATA__" type="application/json">([\s\S]*?)</script>', html)
            data = json.loads(nd.group(1))
        except Exception as e:
            rader.append('| %s | ⚠️ Systembolagspriset kunde inte hamtas (%s) – gamla priset star kvar |' % (p.get('namn', '?'), str(e)[:60]))
            continue
        traff = []
        def leta(o):
            if isinstance(o, dict):
                if str(o.get('productNumber', '')) == pnr and o.get('volume'):
                    traff.append(o)
                for v in o.values():
                    leta(v)
            elif isinstance(o, list):
                for v in o:
                    leta(v)
        leta(data)
        if not traff:
            continue
        prod = traff[0]
        pris = float(prod.get('priceInclVat') or 0)
        vol = float(prod.get('volume') or 0)
        alk = float(prod.get('alcoholPercentage') or 0)
        if not pris or not vol:
            continue
        dens = round(1.0 - alk * 0.0015, 4)
        nytt = round(pris / (vol / 1000.0 * dens), 2)
        p['uppdaterad'] = idag.isoformat()
        p['alkohol'] = True
        if abs(float(p.get('pris_kr_per_kg') or 0) - nytt) >= 0.01:
            gammalt = p.get('pris_kr_per_kg')
            p['pris_kr_per_kg'] = nytt
            p['kalla'] = 'systembolaget.se (pris auto: %.0f kr / %.0f ml, %.0f%%)' % (pris, vol, alk)
            rader.append('| %s | 🔞 Systembolagspris uppdaterat: %s → %s kr/kg |' % (p.get('namn', '?'), gammalt, nytt))
        andrad = True
    if andrad:
        json.dump(db, open(FIL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def steg24_standardkonvertering():
    """🧱 STANDARDKONVERTERAREN (SPEC 275, ägarorder 2026-07-05 "robot
    ska konvertera alla recept till samma standard"): gamla recept har
    ALLT i ingredienstabellen – rubrikrader (🥣 GÖR SÅ HÄR, 💡 TIPS,
    🔥 …) och stegtext utan mängd. Konverteringen flyttar:
      · stegrader → Gör så här-kortet (<ol>; egna rubriker blir <h3>)
      · tipsrader → 💡 Tips-kortet (<ul>)
      · ingredienstabellen behåller ENDAST rader med mängd
    Trygghet: originalet sparas FÖRST till backup/recept-standard/
    (skrivs aldrig över), mk-ing2-recept (redan standard) röres ej,
    idempotent (ren tabell → ingenting händer). JSON-LD/meta röres ej."""
    RUBRIK_RX = re.compile(r'^[^A-Za-zÅÄÖåäö0-9]*[A-ZÅÄÖ0-9][A-ZÅÄÖ0-9 &;:/–\-]{2,}$')
    for f in sorted(glob.glob('recept/*/*.html')):
        bas = os.path.basename(f)
        if 'MALL' in bas.upper() or re.match(r'^(google|bingsiteauth|yandex_)', bas, re.I):
            continue
        try:
            html = open(f, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        if 'data-namn=' in html:
            continue   # mk-ing2 = redan modern standard
        m = re.search(r'(<h2>[^<]*Ingredienser[^<]*</h2>\s*)<table>(.*?)</table>', html, re.S)
        if not m:
            continue
        trs = re.findall(r'<tr>.*?</tr>', m.group(2), re.S)
        ing_rader, sektioner, tips = [], [], []
        aktuell = None   # (titel eller None, steglista)
        lage = 'ing'
        flytt = 0
        for tr in trs:
            tds = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)
            namn = re.sub(r'<[^>]+>', '', tds[0]).strip() if tds else ''
            mangd = re.sub(r'<[^>]+>', '', tds[1]).strip() if len(tds) > 1 else ''
            if '<th' in tr or (namn.lower().startswith('ingrediens') and not mangd):
                ing_rader.append(tr)
                continue
            if mangd:
                ing_rader.append(tr)   # äkta ingrediens – oavsett läge
                continue
            if not namn:
                flytt += 1   # helt tom rad → släng
                continue
            # rad utan mängd: rubrik, steg eller tips
            kal = namn.upper()
            ar_rubrik = (RUBRIK_RX.match(namn) and len(namn.split()) <= 7
                         and not re.match(r'^\d+\.', namn))
            if ar_rubrik and ('TIPS' in kal or '💡' in namn):
                lage = 'tips'; flytt += 1
            elif ar_rubrik and ('GÖR SÅ HÄR' in kal or '🥣' in namn):
                lage = 'steg'; aktuell = (None, []); sektioner.append(aktuell); flytt += 1
            elif ar_rubrik:
                lage = 'steg'; aktuell = (namn, []); sektioner.append(aktuell); flytt += 1
            elif lage == 'steg':
                aktuell[1].append(re.sub(r'^\d+\.\s*', '', namn)); flytt += 1
            else:   # tips-läge ELLER lös anteckning i ingrediensdelen
                tips.append(namn); flytt += 1
        if not flytt:
            continue   # redan ren = standard
        # 🗄️ trygghetskopia FÖRST (skrivs aldrig över)
        os.makedirs('backup/recept-standard', exist_ok=True)
        kopia = 'backup/recept-standard/' + bas
        if not os.path.exists(kopia):
            open(kopia, 'w', encoding='utf-8').write(html)
        # 1) ren ingredienstabell
        html = html.replace(m.group(0), m.group(1) + '<table>\n    ' +
                            '\n    '.join(ing_rader) + '\n  </table>', 1)
        def esc(t):
            return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        # 2) stegen in i Gör så här-kortet
        if sektioner and any(st for _, st in sektioner):
            block = ''
            for titel, steg in sektioner:
                if not steg:
                    continue
                if titel:
                    block += '<h3 style="font-size:.95rem;margin:14px 0 6px;">' + esc(titel) + '</h3>'
                block += '<ol>' + ''.join('<li>' + esc(x) + '</li>' for x in steg) + '</ol>'
            tom_ol = re.search(r'<ol>\s*</ol>', html)
            if tom_ol:
                html = html.replace(tom_ol.group(0), block, 1)
            elif re.search(r'<h2>[^<]*Gör så här[^<]*</h2>', html):
                html = re.sub(r'(<h2>[^<]*Gör så här[^<]*</h2>)', r'\1' + block.replace('\\', '\\\\'), html, count=1)
            else:
                html = html.replace('</table>\n</div>',
                                    '</table>\n</div>\n\n<div class="card">\n  <h2>🥣 Gör så här</h2>' +
                                    block + '\n</div>', 1)
        # 3) tipsen till 💡-kortet
        if tips:
            ul = '<ul>' + ''.join('<li>' + esc(t) + '</li>' for t in tips) + '</ul>'
            mt = re.search(r'(<h2>[^<]*Tips[^<]*</h2>)', html)
            if mt:
                html = html.replace(mt.group(1), mt.group(1) + ul, 1)
            else:
                html = re.sub(r'(<footer>)', '<div class="card">\n  <h2>💡 Tips</h2>' + ul + '\n</div>\n\n\\1',
                              html, count=1).replace('\\1', '', 1) if False else html.replace(
                              '<footer>', '<div class="card">\n  <h2>💡 Tips</h2>' + ul + '\n</div>\n\n<footer>', 1)
        open(f, 'w', encoding='utf-8').write(html)
        rader.append('| %s | 🧱 standardkonverterad: %d rader flyttade ur ingredienstabellen (kopia i backup/recept-standard/) |' % (bas, flytt))




def steg25_someutkast():
    """📣 SOME-UTKASTROBOTEN (SPEC 276, ägarorder 2026-07-05): skriver
    ett färdigt inläggsutkast med passande hashtags för varje recept →
    json/some-utkast.json. Adminpanelen (admin.html) visar utkasten med
    kopiera/dela-knappar. STÅENDE REGEL: roboten PUBLICERAR ALDRIG själv
    – den bara förbereder. Ägarens handredigerade texter och
    publicerade-listan bevaras alltid (nya utkast läggs bara TILL,
    befintliga skrivs aldrig över)."""
    fil = 'json/some-utkast.json'
    bas = 'https://tokke2.github.io/recept/'
    try:
        gamla = json.load(open(fil, encoding='utf-8'))
    except Exception:
        gamla = {}
    utkast = {u.get('id'): u for u in gamla.get('utkast', []) if u.get('id')}
    KAT = {'bakning': ['#bakning', '#hembakat'], 'brod': ['#bröd', '#hembakat'],
           'deg': ['#deg', '#bakning'], 'glass': ['#glass', '#hemmagjordglass'],
           'efterratt': ['#efterrätt', '#dessert'], 'varmratt': ['#middagstips', '#vardagsmat'],
           'sas': ['#sås', '#matlagning'], 'frukost': ['#frukost'], 'dryck': ['#dryck'],
           'tillbehor': ['#tillbehör', '#matlagning']}
    MASKIN = [('riskokare', '#riskokare'), ('bakmaskin', '#bakmaskin'),
              ('airfryer', '#airfryer'), ('creami', '#ninjacreami'),
              ('glassmaskin', '#glassmaskin'), ('tryckkokare', '#tryckkokare')]
    fanns, nya = set(), 0
    for f in sorted(glob.glob('recept/*/*.html')):
        bn = os.path.basename(f)
        if bn.upper().startswith('MALL'):
            continue
        try:
            html = open(f, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        if 'STUB - receptet har flyttat' in html[:400]:
            continue
        rid = f.split('/', 1)[1]
        fanns.add(rid)
        if rid in utkast:   # ✋ aldrig skriva över (ägaren kan ha redigerat)
            continue
        mt = re.search(r'<title>(.*?)</title>', html, re.S)
        titel = re.sub(r'\s*\|\s*Mitt Maskinkök\s*$', '', mt.group(1).strip()) if mt else bn
        md = re.search(r'<meta name="description" content="([^"]*)"', html)
        besk = (md.group(1).strip() if md else '')[:220]
        lo = html.lower()
        taggar = ['#mittmaskinkok', '#recept', '#hemlagat']
        taggar += KAT.get(f.split('/')[1], ['#matlagning'])
        taggar += [t for n, t in MASKIN if n in lo]
        taggar = list(dict.fromkeys(taggar))[:8]
        from urllib.parse import quote
        url = bas + 'recept/' + '/'.join(quote(x) for x in rid.split('/'))
        utkast[rid] = {
            'id': rid, 'titel': titel,
            'text': titel + '\n\n' + (besk + '\n\n' if besk else '') + '👉 ' + url,
            'hashtags': taggar, 'url': url, 'datum': str(date.today())
        }
        nya += 1
    bort = [k for k in utkast if k not in fanns]   # 🧹 raderade recept
    for k in bort:
        del utkast[k]
    ut = {
        '_plats': '/json/some-utkast.json (AUTOGENERERAD av sjalvlakning.py steg25 – '
                  'utkast för sociala medier, visas i admin.html; roboten publicerar ALDRIG själv)',
        'utkast': sorted(utkast.values(), key=lambda u: (u.get('datum', ''), u['id']), reverse=True),
        'publicerade': gamla.get('publicerade', [])
    }
    nytt = json.dumps(ut, ensure_ascii=False, indent=1)
    try:
        gammalt = open(fil, encoding='utf-8').read()
    except Exception:
        gammalt = ''
    if nytt != gammalt:
        open(fil, 'w', encoding='utf-8').write(nytt)
        if nya or bort:
            rader.append('| json/some-utkast.json | 📣 %d nya some-utkast, %d städade (roboten publicerar aldrig själv) |' % (nya, len(bort)))




def steg26_merchlansering():
    """🛍️ LANSERINGSVÄXELN (SPEC 281, ägarorder 2026-11-28: admin
    väljer NÄR butiken lanseras + "ska ej länkas innan varor lagts
    till"): läser json/merch.json. lanserad=true OCH ≥1 aktiv vara →
    butiken länkas in (startsidans toppmeny, centralmenyn i site.js,
    noindex bort ur merch.html; sitemapen sköts av steg 6). Annars →
    allt länkas UT igen. Idempotent åt båda håll – ägaren styr med
    🚀/⏸️-knapparna i /bw-admin."""
    try:
        d = json.load(open('json/merch.json', encoding='utf-8'))
    except Exception:
        return
    ska = bool(d.get('lanserad')) and any(v.get('status') == 'aktiv' for v in d.get('varor', []))

    idx = open('index.html', encoding='utf-8').read()
    rad = '  <a class="link" href="merch.html">🛍️ <span>Butik</span></a>\n'
    ank = '  <a class="link" href="galleri.html">🖼️ <span>Galleri</span></a>\n'
    if ska and rad not in idx and ank in idx:
        open('index.html', 'w', encoding='utf-8').write(idx.replace(ank, ank + rad, 1))
        rader.append('| index.html | 🛍️ butikslänken IN i toppmenyn (butiken lanserad) |')
    elif not ska and rad in idx:
        open('index.html', 'w', encoding='utf-8').write(idx.replace(rad, ''))
        rader.append('| index.html | ⏸️ butikslänken UT ur toppmenyn |')

    sj = open('assets/site.js', encoding='utf-8').read()
    prad = "      { file: 'merch.html', ikon: '🛍️', namn: 'Butik', kort: 'Butik' },\n"
    pank = "      { file: 'galleri.html', ikon: '🖼️', namn: 'Galleri', kort: 'Bilder' },\n"
    if ska and prad not in sj and pank in sj:
        open('assets/site.js', 'w', encoding='utf-8').write(sj.replace(pank, pank + prad, 1))
        rader.append('| assets/site.js | 🛍️ Butik-fliken IN i centralmenyn |')
    elif not ska and prad in sj:
        open('assets/site.js', 'w', encoding='utf-8').write(sj.replace(prad, ''))
        rader.append('| assets/site.js | ⏸️ Butik-fliken UT ur centralmenyn |')

    mh = open('merch.html', encoding='utf-8').read()
    noidx = '<meta name="robots" content="noindex, nofollow">\n'
    vp = '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
    if ska and noidx in mh:
        open('merch.html', 'w', encoding='utf-8').write(mh.replace(noidx, ''))
        rader.append('| merch.html | 🔓 noindex borttagen (butiken får synas i sök) |')
    elif not ska and noidx not in mh and vp in mh:
        open('merch.html', 'w', encoding='utf-8').write(mh.replace(vp, vp + noidx, 1))
        rader.append('| merch.html | 🔒 noindex tillbaka (butiken olanserad) |')



def main():
    maskiner = lasta_maskiner()
    steg1_effekt(maskiner)
    steg2_energi(maskiner)
    steg3_bildvagar(maskiner)
    steg4_verifieringsfiler()
    steg5_matrattssidor()
    steg8_mappvakt()
    steg9_receptstandard()
    steg10_maskinplacering()
    steg11_portioner()
    steg13_kategorivakt()
    steg14_titelstandard(maskiner)
    steg14b_brodtitlar()
    steg16_programvakten(maskiner)
    steg17_internlankar()
    steg18_affiliaterot()
    steg19_intaktsvakt()
    steg20_bildoptimering()
    steg21_maskinrecept(maskiner)
    steg22_ingredienssynk()
    steg23_prishistorik()
    steg24_standardkonvertering()
    steg25_someutkast()
    steg26_merchlansering()
    steg27_systembolagspriser()
    steg12_beskrivningar()
    steg6_sitemap()
    steg7_receptindex()
    steg8_rss()

    os.makedirs('backup', exist_ok=True)
    if not os.path.exists(LOGG):
        with open(LOGG, 'w', encoding='utf-8') as fp:
            fp.write('<!-- PLATS: /backup/sjalvlakning-LOGG.md (skrivs av sjalvlakning.py) -->\n'
                     '# 🩹 Självläkningslogg\n\n| Fil | Åtgärd |\n|---|---|\n')
    with open(LOGG, 'a', encoding='utf-8') as fp:
        if rader:
            fp.write('\n**%s**\n\n' % date.today() + '\n'.join(rader) + '\n')
    print('Självläkning klar: %d åtgärder' % len(rader))
    for r in rader:
        print(' ', r)


if __name__ == '__main__':
    main()
