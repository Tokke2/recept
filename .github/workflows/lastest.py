# ============================================================
# PLATS: /.github/workflows/lastest.py
# 🛡️ GRINDTESTET (SPEC 307, förslag 1198, ägarorder efter
# säkerhetshålet 2026-11-29): körs av GitHub vid VARJE push som
# rör låset – faller bygget (rött kryss + mejl från GitHub) om:
#   1) las.json är trasig/misstänkt (fel hashformat, för få
#      PBKDF2-varv, tomt lås utan aktivt engångsläge, eller
#      klartextfält som 'losenord'/'pin' med värde i)
#   2) spara.js saknar den laggade grindlogiken (engångsläget
#      MÅSTE räknas som ett lås – hålet från SPEC 303)
#   3) någon spårad fil läcker en GitHub-token (ghp_/github_pat_)
# Testet läser bara – ändrar ALDRIG något.
# ============================================================
import json
import re
import subprocess
import sys

fel = []


def kolla(namn, villkor):
    print(('  OK  ' if villkor else '  FEL ') + namn)
    if not villkor:
        fel.append(namn)


def hexlangd(v, n):
    return v == '' or (len(v) == n and all(c in '0123456789abcdef' for c in v))


# ---------- 1) las.json ----------
las = json.load(open('json/las.json', encoding='utf-8'))
kolla('pin_kdf ar pbkdf2-sha256', las.get('pin_kdf') == 'pbkdf2-sha256')
kolla('pin_iter >= 310000', int(las.get('pin_iter') or 0) >= 310000)
kolla('pin_hash ar tom eller 64 hex', hexlangd(str(las.get('pin_hash', '')), 64))
kolla('pin_salt ar tom eller 32 hex', hexlangd(str(las.get('pin_salt', '')), 32))
kolla('las_redigering ar true', las.get('las_redigering') is True)
if not las.get('pin_hash'):
    kolla('tomt PIN-las KRAVER aktivt engangslage',
          las.get('pin_lage') == 'aterstalld' and hexlangd(str(las.get('engangs_hash', '')), 64)
          and bool(las.get('engangs_hash')))
for nyckel, varde in las.items():
    if nyckel.lower() in ('losenord', 'password', 'pin', 'kod', 'engangskod'):
        kolla('KLARTEXTFALT i las.json: %s maste vara tomt' % nyckel, not str(varde or ''))

# ---------- 2) spara.js: grinden ----------
sp = open('assets/spara.js', encoding='utf-8').read()
kolla('grindgenvagen kraver aven tomt engangslage (SPEC 303)',
      '!lock.engangsHash)) return true' in sp)
kolla('gamla ogardade genvagen ar BORTA',
      '!lock.hash)) return true;  // lås avstängt' not in sp)
kolla('askEngangs finns', 'function askEngangs' in sp)
kolla('egen_pin skrivs vid eget PIN-val', 'egen_pin: true' in sp)
kolla('PBKDF2 310000 varv i klienten', re.search(r'PIN_ITER\s*=\s*310000', sp) is not None)

# ---------- 3) tokenlackage i sparade filer ----------
filer = subprocess.run(['git', 'ls-files'], capture_output=True, text=True).stdout.split()
lackor = []
for f in filer:
    try:
        inneh = open(f, encoding='utf-8', errors='ignore').read()
    except Exception:
        continue
    if re.search(r'ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}', inneh):
        lackor.append(f)
kolla('ingen GitHub-token i repot', not lackor)
if lackor:
    print('  Lackande filer: ' + ', '.join(lackor))

# ---------- 4) temakontrast-vakten (SPEC 344, forslag 1228) ----------
# 339-felet far ALDRIG aterkomma: formularfalt med hardkodad vit
# inline-bakgrund blir olasliga i morkt tema. Dessutom maste
# design.css behalla sina morkt-tema-!important-regler.
vita = []
falt_pat = re.compile(
    r'<(select|input|textarea)\b[^>]*style="[^"]*background:\s*(#fff\b|#ffffff\b|white\b)', re.I)
for f in filer:
    if not f.endswith('.html'):
        continue
    try:
        inneh = open(f, encoding='utf-8', errors='ignore').read()
    except Exception:
        continue
    if falt_pat.search(inneh):
        vita.append(f)
kolla('inga formularfalt med hardkodad vit inline-bakgrund', not vita)
if vita:
    print('  Vita falt i: ' + ', '.join(vita))
dc = open('assets/design.css', encoding='utf-8').read()
kolla('design.css: morka faltregler med !important kvar (SPEC 339)',
      'background: #262e37 !important' in dc)
kolla('design.css: inline-vit-fangaren kvar (SPEC 340)',
      'html.mk-dark [style*="background:#fff"]' in dc)

if fel:
    print('\nGRINDTESTET RODT: %d fel - bygget stoppas.' % len(fel))
    sys.exit(1)
print('\nGrindtestet gront: laset ser ut som det ska.')
