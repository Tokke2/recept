#!/usr/bin/env python3
# ============================================================
# PLATS: /.github/workflows/galleri-robot.py
# 🖼️ GALLERI-ROBOTEN (förslag 20, ägarens order 2026-12-27)
# ------------------------------------------------------------
# Nya receptbilder (images/recept/*.jpg) hamnar AUTOMATISKT i
# galleriet (json/galleri.json) – och RSS-flödet (självläknings-
# steg8 läser galleri.json och lägger "🖼️ Ny bild"-poster).
# · Roboten äger ENDAST poster med "_auto": true. Ägarens egna
#   galleribilder (upplagda via adminpanelen) RÖRS ALDRIG.
# · Matchar bildfil ↔ receptfil: exakt stam först, annars unik
#   prefixstam ("ananaskaka" → "ananaskaka-med-svartvinbarssylt").
# · text = receptets namn (meta recept:namn), recept = relativ
#   länk som galleri.html förväntar sig ("recept/<kat>/<fil>.html").
# · Idempotent: kör igen → 0 ändringar.
# Körs: på varje push + nattligt + manuellt (galleri.yml).
# ============================================================
import glob
import html
import json
import os
import re
import subprocess
from datetime import date

FIL = 'json/galleri.json'
MAX_AUTO = 60   # galleriet visar de 60 senaste receptbilderna


def norm_stam(s):
    return os.path.basename(s).rsplit('.', 1)[0].lower().replace('_', '-')


def recept_namn(s):
    m = re.search(r'<meta name="recept:namn" content="([^"]+)"', s)
    if m:
        return html.unescape(m.group(1))   # "&amp;" i källan → "&" i galleriet
    return os.path.basename(s)[:-5].replace('-', ' ').capitalize()


# ---------- recepten: stam → (rel, namn) ----------
recept = {}
for f in sorted(glob.glob('recept/*.html') + glob.glob('recept/*/*.html')):
    stam = norm_stam(f)
    if stam.upper().startswith('MALL'):
        continue
    try:
        s = open(f, encoding='utf-8').read()
    except OSError:
        continue
    if 'STUB - receptet har flyttat' in s[:400]:
        continue
    recept[stam] = (f.replace('/', os.sep), recept_namn(s))


def matcha_bild(bildstam):
    """Bild → recept. Exakt stam vinner; annars unik prefixstam."""
    exakt = recept.get(bildstam)
    if exakt:
        return exakt
    kand = [st for st in recept
            if st.startswith(bildstam + '-') or bildstam.startswith(st + '-')]
    if len(kand) == 1:
        return recept[kand[0]]
    if kand:   # flera → kortaste stamen är den mest specifika träffen
        kort = min(kand, key=len)
        if sum(1 for k in kand if len(k) == len(kort)) == 1:
            return recept[kort]
    return None


# ---------- bildens datum (git-loggen, annars filens mtime) ----------
def bild_datum(path):
    try:
        r = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path],
                           capture_output=True, text=True, timeout=30)
        d = (r.stdout or '').strip()
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', d):
            return d
    except Exception:
        pass
    try:
        return date.fromtimestamp(os.path.getmtime(path)).isoformat()
    except Exception:
        return ''


# ---------- robotens poster (regenereras varje körning) ----------
nya_auto = []
ej_matchade = []
for bild in sorted(glob.glob('images/recept/*.jpg') + glob.glob('images/recept/*.jpeg')):
    stam = norm_stam(bild)
    tr = matcha_bild(stam)
    if not tr:
        ej_matchade.append(os.path.basename(bild))
        continue
    rel, namn = tr
    nya_auto.append({
        'src': 'images/recept/' + os.path.basename(bild),
        'text': namn,
        'recept': rel.replace(os.sep, '/'),
        'datum': bild_datum(bild),
        '_auto': True,
    })
nya_auto.sort(key=lambda b: b.get('datum') or '', reverse=True)
nya_auto = nya_auto[:MAX_AUTO]

# ---------- slå ihop: ägarens poster först, robotens senast ----------
gamla = []
if os.path.exists(FIL):
    try:
        gamla = json.load(open(FIL, encoding='utf-8')).get('bilder', [])
    except Exception:
        gamla = []
agare = [b for b in gamla if not b.get('_auto')]
agare_src = {b.get('src') for b in agare}
robot_gamla = {b.get('src') for b in gamla if b.get('_auto')}
auto = [b for b in nya_auto if b['src'] not in agare_src]   # ägarens dublett vinner

nya_nycklar = {b['src'] for b in auto}
nya_nya = sorted(nya_nycklar - robot_gamla)

dok = {'_plats': '/json/galleri.json  (ägarens bilder + robotens receptbilder "_auto": true – galleri-robot.py äger ENDAST _auto-posterna)',
       'bilder': agare + auto}
ny_json = json.dumps(dok, ensure_ascii=False, indent=2) + '\n'
gammal_json = open(FIL, encoding='utf-8').read() if os.path.exists(FIL) else ''

if ny_json != gammal_json:
    with open(FIL, 'w', encoding='utf-8') as fp:
        fp.write(ny_json)

print('🖼️ Galleri-roboten: %d receptbilder granskade · %d i galleriet (ägare %d + robot %d) · %d nya sedan förra körningen' % (
    len(nya_auto) + len(ej_matchade), len(agare) + len(auto), len(agare), len(auto), len(nya_nya)))
if ej_matchade:
    print('   ⚠️ bild utan receptträff: ' + ', '.join(ej_matchade[:6]))
