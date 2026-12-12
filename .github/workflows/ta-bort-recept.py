#!/usr/bin/env python3
# ============================================================
# PLATS: /.github/workflows/ta-bort-recept.py
# 🗑️ BORTTAGNINGSROBOTEN – tar bort ett recept på ägarens order
# från adminpanelen (repository_dispatch event_type:
# ta-bort-recept, client_payload: {fil: "kategori/fil.html"}).
#
# Vad som görs per recept:
#   1) receptfilen ERSÄTTS med en liten "borttaget"-stub – samma
#      mönster som flytt-stubbarna. Stubben innehåller magic-
#      markern "STUB - receptet har flyttat" (samma som
#      sjalvlakning.py letar efter) → självläkningen håller den
#      UR recept-index och sitemap för alltid, och gamla länkar
#      (Facebook, utskrifter, "Se även") slutar inte fungera.
#   2) posten tas bort ur json/recept-index.json direkt (annars
#      syns receptet kvar till nattens självläkning).
#   3) sitemap-blocket tas bort direkt.
#   4) galleri-kopplingar till receptet rensas (json/galleri.json).
#   5) sw.js cache-version bumpas → besökarens cache rensas.
# Bilderna (images/recept/ + images/og/) lämnas – de kan vara
# delade mellan recept och ogbild-roboten städar dem.
#
# Idempotent: är filen redan en stub sker inget (exit 0).
# Testas av tests/test_ta_bort_recept.py (fungerar på valfri rot).
# ============================================================
import json
import os
import re
import sys
from urllib.parse import quote

ROT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MARKER = 'STUB - receptet har flyttat'
SAMLAD_MARK = 'BORTTAGET-STUB'

_STUB = """<!DOCTYPE html>
<!-- PLATS: /recept/{fil}  (BORTTAGET-stub, skapad av ta-bort-recept.py) -->
<!-- {mark} (borttaget av agaren) - indexeras ej, hoppar over i recept-index & sitemap -->
<html lang="sv">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>Receptet är borttaget | Mitt Maskinkök</title>
<link rel="icon" href="/recept/images/favicon-32.png">
<style>
  :root {{ --bg:#f6f3ee; --card:#fff; --accent:#c0392b; --dark:#2c3e50; --muted:#5f6e70; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ font-family:'Segoe UI',system-ui,sans-serif; background:var(--bg); color:var(--dark);
         padding:24px; max-width:560px; margin:0 auto; }}
  .ruta {{ background:var(--card); border-radius:16px; padding:30px; text-align:center;
          box-shadow:0 4px 14px rgba(0,0,0,.12); margin-top:8vh; }}
  h1 {{ font-size:1.4rem; margin:10px 0 6px; }}
  p {{ color:var(--muted); font-size:.95rem; margin:8px 0; }}
  a {{ display:inline-block; margin:14px 6px 0; padding:12px 18px; border-radius:10px;
      text-decoration:none; font-weight:700; color:#fff; background:var(--accent); }}
  a.bla {{ background:var(--dark); }}
  footer {{ text-align:center; color:var(--muted); font-size:.82rem; padding:16px 0 6px; }}
</style>
</head>
<body>
<div class="ruta">
  <div style="font-size:3rem;">🚫</div>
  <h1>Receptet är borttaget</h1>
  <p><b>{namn}</b> har tagits bort från samlingen av ägaren<br>(via adminpanelen, {dag}).</p>
  <a href="/recept/recept.html">📖 Till receptsamlingen</a>
  <a class="bla" href="/recept/">🏠 Startsida</a>
</div>
<footer>🍳 Mitt Maskinkök</footer>
</body>
</html>
"""


def validera(fil):
    """Normaliserar och kontrollerar sökvägen. Returnerar rel-sökvägen
    (t.ex. 'bakning/kanellimpa.html') eller kastar ValueError."""
    if not fil:
        raise ValueError('fil saknas')
    fil = str(fil).strip().lstrip('/')
    if '..' in fil or '\\' in fil:
        raise ValueError('otillåten sökväg: %r' % fil)
    if not fil.startswith('recept/'):
        fil = 'recept/' + fil
    if not fil.endswith('.html') or '/' not in fil[7:]:
        raise ValueError('ska vara en receptfil, t.ex. bakning/kanellimpa.html: %r' % fil)
    if not os.path.isfile(os.path.join(ROT, fil)):
        raise ValueError('filen finns inte: %s' % fil)
    return fil[len('recept/'):]


def _las(rot, rel):
    try:
        with open(os.path.join(rot, 'recept', rel), encoding='utf-8') as fp:
            return fp.read()
    except OSError:
        return ''


def _ar_stub(innehall):
    return MARKER in innehall[:400]


def stub_html(rot, rel):
    """Bygger stub-innehållet (namn ur gamla filens meta, annars filnamnet)."""
    gamla = _las(rot, rel)
    m = re.search(r'<meta name="recept:namn" content="([^"]+)"', gamla)
    if not m:
        m = re.search(r'<title>([^<|]+?)(?:\s*\||</title>)', gamla)
    namn = (m.group(1).strip() if m
            else re.sub(r'\.html?$', '', os.path.basename(rel)).replace('-', ' '))
    from datetime import date
    return _STUB.format(fil=rel, mark=MARKER, namn=namn, dag=date.today().isoformat())


def ta_bort(fil, rot=ROT):
    """Utför borttagningen. Returnerar en sammanfattning-dict.
    Kastar ValueError vid ogiltig/okänd fil. Idempotent."""
    rel = validera(fil)
    gamla = _las(rot, rel)
    if _ar_stub(gamla):
        return {'fil': rel, 'redan_borttagen': True}

    ut = {'fil': rel, 'redan_borttagen': False}

    # 1) stubben ersätter receptfilen (magic-marker → robotar hoppar över den)
    innehall = stub_html(rot, rel)          # bygg UTANFÖR – läser originalet
    with open(os.path.join(rot, 'recept', rel), 'w', encoding='utf-8') as fp:
        fp.write(innehall)
    ut['stub'] = True

    # 2) recept-index.json: posten ut
    idx_fil = os.path.join(rot, 'json', 'recept-index.json')
    try:
        idx = json.load(open(idx_fil, encoding='utf-8'))
        forr = len(idx.get('recept', []))
        idx['recept'] = [r for r in idx.get('recept', []) if r.get('fil') != rel]
        if len(idx['recept']) != forr:
            with open(idx_fil, 'w', encoding='utf-8') as fp:
                json.dump(idx, fp, ensure_ascii=False, indent=1)
            ut['index'] = True
    except (OSError, json.JSONDecodeError):
        pass

    # 3) sitemap.xml: url-blocket ut (både kodat och rått filnamn)
    sm_fil = os.path.join(rot, 'sitemap.xml')
    try:
        rader = open(sm_fil, encoding='utf-8').read().split('\n')
        kodat = quote(rel)
        kvar = [r for r in rader
                if ('/recept/' + kodat) not in r and ('/recept/' + rel) not in r]
        if len(kvar) != len(rader):
            open(sm_fil, 'w', encoding='utf-8').write('\n'.join(kvar))
            ut['sitemap'] = len(rader) - len(kvar)
    except OSError:
        pass

    # 4) galleri.json: kopplingar till receptet rensas
    ga_fil = os.path.join(rot, 'json', 'galleri.json')
    try:
        ga = json.load(open(ga_fil, encoding='utf-8'))
        rensade = 0
        for b in ga.get('bilder', []):
            if not isinstance(b, dict):
                continue
            for k, v in list(b.items()):
                if isinstance(v, str) and (v == rel or v.endswith('/' + rel)):
                    b.pop(k)
                    rensade += 1
        if rensade:
            with open(ga_fil, 'w', encoding='utf-8') as fp:
                json.dump(ga, fp, ensure_ascii=False, indent=1)
            ut['galleri'] = rensade
    except (OSError, json.JSONDecodeError):
        pass

    # 5) sw.js: cache-version bumpas
    sw_fil = os.path.join(rot, 'sw.js')
    try:
        sw = open(sw_fil, encoding='utf-8').read()
        ny = re.sub(r"const VERSION = 'maskinkok-v(\d+)'",
                    lambda m: "const VERSION = 'maskinkok-v%d'" % (int(m.group(1)) + 1),
                    sw, count=1)
        if ny != sw:
            open(sw_fil, 'w', encoding='utf-8').write(ny)
            m = re.search(r"maskinkok-v(\d+)", ny)
            ut['sw'] = 'v' + m.group(1) if m else True
    except OSError:
        pass

    return ut


def _fil_ur_event():
    """Läser fil-argumentet ur GitHub-eventet (repository_dispatch eller
    workflow_dispatch). None om inget event/event-path finns."""
    p = os.environ.get('GITHUB_EVENT_PATH')
    if not p:
        return None
    try:
        d = json.load(open(p, encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return None
    return (d.get('client_payload') or {}).get('fil') or \
           (d.get('inputs') or {}).get('fil')


def main(argv):
    fil = argv[0] if argv else _fil_ur_event()
    if not fil:
        print('Användning: ta-bort-recept.py <kategori/fil.html>  '
              '(eller dispatch event_type=ta-bort-recept, client_payload.fil)')
        return 1
    try:
        ut = ta_bort(fil)
    except ValueError as e:
        print('❌ %s' % e)
        return 1
    if ut.get('redan_borttagen'):
        print('Receptet %s är redan borttaget (stub finns) – inget att göra.' % ut['fil'])
        return 0
    print('🗑️ Borttagen: %s (%s)' % (ut['fil'], ut.get('namn', '?')))
    for k in ('stub', 'index', 'sitemap', 'galleri', 'sw'):
        if k in ut:
            print('  · %s: %s' % (k, ut[k]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
