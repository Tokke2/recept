# ============================================================
# PLATS: /.github/workflows/lankvakt.py
# 🔗 LÄNKVAKTEN (ägarens order 2026-12-15, förslag 6): nattlig
# robot som cyklar ALLA sajtsidor (roten, recept/**, ratter/**)
# och kontrollerar att varje intern länk/bild löser sig i repot –
# samma check som tests/test_doda_sidor.py men som robot.
# · Döda länkar registreras via loggrobotens nytt_fel() → hamnar
#   i dagens fel-logg + samlad fel-logg.md (med kontroll-kommando
#   `python3 tests/test_doda_sidor.py` så felet auto-åtgärdas när
#   länken lagats och testet passerar).
# · Samma döda länk registreras aldrig två gånger (dedup mot
#   samlad fel-logg) och max 20 nyregistreringar per körning
#   (roboten flödar aldrig över loggarna).
# · Rör ALDRIG recept/sidor – rapporterar bara.
# Körs av lankvakt.yml (nattligt + vid push + manuellt).
# ============================================================
import glob
import os
import re
import sys
from urllib.parse import unquote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loggrobot                      # noqa: E402  (nytt_fel, ROT, synka_samlad)

ROT = loggrobot.ROT
MAX_NYTT_PER_KORNING = 20

SIDOR = sorted(glob.glob(os.path.join(ROT, '*.html'))
               + glob.glob(os.path.join(ROT, 'recept', '*', '*.html'))
               + glob.glob(os.path.join(ROT, 'ratter', '*.html')))

STUB_MÄRK = 'STUB - receptet har flyttat'


def mal_finns(href, fran_fil):
    """True/False om målet går att avgöra i repot; None = extern/dynamisk."""
    h = unquote(href.split('#')[0].split('?')[0])
    if not h:
        return True                      # rent #ankare
    if h.startswith('https://tokke2.github.io/recept/'):
        h = h[len('https://tokke2.github.io/recept/'):]
        mal = os.path.join(ROT, h)
    elif h.startswith('http'):
        return None                      # extern länk – inte vår koll
    elif h.startswith('/recept/'):
        mal = os.path.join(ROT, h[len('/recept/'):])
    elif h.startswith('/'):
        mal = os.path.join(ROT, h.lstrip('/'))
    else:
        mal = os.path.normpath(os.path.join(os.path.dirname(fran_fil), h))
    if h.endswith('/'):
        mal = os.path.join(mal, 'index.html') if os.path.isdir(mal) else mal + 'index.html'
    return os.path.exists(mal)


def befintliga_fel(rot):
    """Redan registrerade döda länkar (EJ ÅTGÄRDADE) – för dedup."""
    p = os.path.join(rot, 'loggar', loggrobot.SAMLAD)
    text = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    return set(re.findall(r'död länk: `([^`]+)`', text))


def utan_script(html):
    """Tar bort <script>…</script>-regionerna – JS-mallar bygger sidor
    i runtime (' + url + ', ${i.bild}) och är aldrig statiska länkar."""
    delar = re.split(r'<script\b', html)
    ut = [delar[0]]
    for d in delar[1:]:
        m = re.search(r'</script>', d)
        ut.append(d[m.end():] if m else '')
    return ''.join(ut)


def skanna():
    """Alla döda interna länkar → [(fran_fil, href)]. Stubbar hoppas."""
    döda = []
    for fil in SIDOR:
        try:
            html = open(fil, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        if STUB_MÄRK in html[:400]:
            continue                     # stubbar redirectar – inte riktiga sidor
        rel = os.path.relpath(fil, ROT)
        for m in re.finditer(r'(?:href|src)="([^"]+)"', utan_script(html)):
            href = m.group(1)
            if '${' in href or "' +" in href or '+ ' + "'" in href:
                continue                 # JS-mall i attribut (inline) – aldrig statisk
            ok = mal_finns(href, fil)
            if ok is False:
                döda.append((rel, href))
    return döda


def kör():
    döda = skanna()
    redan = befintliga_fel(ROT)
    nya = 0
    for rel, href in döda:
        if nya >= MAX_NYTT_PER_KORNING:
            break
        nyckel = 'död länk: `%s` (från %s)' % (href, rel)
        if any(href in e for e in redan):
            continue                     # redan registrerad – ingen dublett
        loggrobot.nytt_fel(ROT, 'Länkvakten',
                           'död länk: `%s` (från %s)' % (href, rel),
                           kontroll='python3 tests/test_doda_sidor.py')
        nya += 1
    loggrobot.synka_samlad(ROT)          # auto-åtgärda fel vars kontroll nu passerar
    if döda:
        print('🔗 Länkvakten: %d döda länkar totalt, %d nyregistrerade' % (len(döda), nya))
        for rel, href in döda[:10]:
            print('  ✗ %s → %s' % (rel, href))
    else:
        print('🔗 Länkvakten: 0 döda länkar – allt löser sig ✓')
    return nya


if __name__ == '__main__':
    kör()
