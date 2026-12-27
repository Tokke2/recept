#!/usr/bin/env python3
# ============================================================
# PLATS: /.github/workflows/maskin-kopplare.py
# ============================================================
# 🤝 MASKINKOPPLAREN – Mitt Maskinkök
# ============================================================
# ÄGARENS ORDER 2026-12-27: "robot som granskar alla program på
# alla maskiner och lägger in dom på passande recept, fast man ska
# ändå i kockläget välja vilken maskin man har".
#
# · GRANSKAR alla program på alla maskiner (json/maskiner/*.json)
#   mot VARJE recept (recept/*/*.html).
# · Matchningen speglar receptsidans live-matchning (maskinmatch.js):
#   identitet (titel + meta namn/taggar/beskrivning) + rubriker (h1,
#   h2, maskinsteg-rubriker) – ALDRIG brödtext (serveringsförslag som
#   "servera med glass" får aldrig koppla glassmaskinen) + HELA ORD
#   ELLER svensk sammansättning ("Proteinsockerkaka" → kaka, ≥ 4
#   bokstäver så "ost" aldrig matchar inuti "frost").
# · SAMMA skydd som sidan: anvands_ej-program spärras (SPEC 225),
#   rengörings-/underhållsprogram räknas aldrig, närings-/vara-ord
#   ("protein", "kcal" …) räknar aldrig som programtips,
#   glass-/drink-maskiner bara till glass/efterrätt/saft/ovrigt.
# · Skriver förslagen i EGEN meta – recept:maskinalt – robotägda och
#   regenererade varje körning. ÄGARENS recept:maskiner RÖRS ALDRIG
#   (kocklägets STEG 1 läser båda: ägarens alternativ först, sedan
#   robotens – valet av maskin görs alltid I KOCKLÄGET).
# · Inga kopplingar → metan tas bort (tyst recept, ingen tom rad).
# · Flyttas recept (kategori-sort) följer metan med filen. Raderade
#   maskiner/program försvinner ur förslagen vid nästa körning.
# ============================================================
import glob
import json
import os
import re
import sys

ROT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MASKINDIR = os.path.join(ROT, 'json', 'maskiner')

# speglar maskinmatch.js (live-matchningen på receptsidorna)
GENERIC = ['efterrätt', 'dessert', 'fika', 'fest', 'snack', 'mat']
EJ_PROG_ORD = ['protein', 'proteinpulver', 'kalorie', 'kcal', 'vitamin',
               'kolhydrat', 'fett', 'fiber', 'gluten']
GLASS_TYPER = re.compile(r'glass|slush|frozen|drink|smoothie', re.I)
GLASS_KAT = ['glass', 'efterratt', 'saft', 'ovrigt']
RENG_RE = re.compile(r'reng|clean|extrude', re.I)
NOT_MARK = '(programförslag, ej provlagat)'
MAX_ALT = 4


def _hela_ord(text, ord_):
    return re.search(r'(^|[^a-zåäö])' + re.escape(ord_) + r'($|[^a-zåäö])', text) is not None


def _ord_slut(text, ord_):
    """🧩 sammansättning: 'Proteinsockerkaka' slutar med 'kaka' – bara
    nyckelord ≥ 4 bokstäver utan mellanslag ('ost' matchar ej 'frost')."""
    if len(ord_) < 4 or ' ' in ord_:
        return False
    return re.search(r'[a-zåäö]' + re.escape(ord_) + r'\b', text) is not None


def _meta(s, namn):
    m = re.search(r'<meta name="recept:%s" content="([^"]*)"' % re.escape(namn), s)
    return m.group(1).strip() if m else ''


def _maskin_namn(mj):
    n = ((mj.get('varumarke') or '') + ' ' + (mj.get('modellnamn') or '')).strip()
    return n or mj.get('namn') or mj.get('id') or ''


def lasta_maskiner():
    ut = []
    for f in sorted(glob.glob(os.path.join(MASKINDIR, '*.json'))):
        try:
            mj = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError):
            continue
        mj['_fil'] = os.path.basename(f)
        ut.append(mj)
    return ut


def recept_text(s):
    # 🧾 receptet som programmen matchas mot: RÄTTSNAMNET (titel +
    # meta namn) - ALDRIG taggar (breda råvaruord: "ris" i taggar gav
    # "Janssons → ris-program"), ALDRIG beskrivningen (prosa: "kryddor",
    # "servera med potatis"), ALDRIG brödtext/rubriker. Ett programför-
    # slag ska svara mot vad rätten HETER, inte vad den råkar nämna.
    tit = re.search(r'<title[^>]*>([\s\S]*?)</title>', s, re.I)
    delar = [tit.group(1) if tit else '', _meta(s, 'namn')]
    return re.sub(r'\s+', ' ', ' '.join(delar)).lower()


def basta_program(mj, text):
    """Bästa programmet på maskinen för recepttexten: poäng = antal
    distinkta nyckelord som träffar (hela ord + sammansättning)."""
    basta, basta_poang = None, 0
    for pr in mj.get('program', []):
        if pr.get('anvands_ej'):            # 🚫 SPEC 225
            continue
        if RENG_RE.search(pr.get('namn') or ''):   # rengöring räknas aldrig
            continue
        poang = 0
        for k in (pr.get('nyckelord') or []):
            k = str(k).lower().strip()
            if len(k) < 3 or k in GENERIC or k in EJ_PROG_ORD:
                continue
            if _hela_ord(text, k) or _ord_slut(text, k):
                poang += 1
        if poang > basta_poang:
            basta_poang, basta = poang, pr
    return (basta, basta_poang) if basta_poang >= 1 else (None, 0)


def maskinalt_for_recept(s, maskiner):
    """[(maskinnamn, programnamn, standardtid, poang, id)] – bäst först,
    max MAX_ALT, maskiner som redan står i ägarens meta hoppar över."""
    text = recept_text(s)
    kat = _meta(s, 'kategori').lower()
    egna = _meta(s, 'maskiner').lower()   # ägarens maskiner/altnamn – roboten dubbelkopplar ej
    hit = []
    for mj in maskiner:
        namn = _maskin_namn(mj)
        if not namn or namn.lower() in egna:
            continue
        if GLASS_TYPER.search(str(mj.get('typ') or '')) and kat and kat not in GLASS_KAT:
            continue    # 🥤 glassmaskin på bakning/varmrätt? aldrig
        pr, poang = basta_program(mj, text)
        if not pr:
            continue
        hit.append((namn, str(pr.get('namn') or ''), str(pr.get('standardtid') or ''), poang, mj.get('id') or ''))
    hit.sort(key=lambda h: (-h[3], h[0]))
    return hit[:MAX_ALT]


def satt_meta(s, namn, varde):
    """Sätter/ersätter recept:<namn> – varde '' = tagen bort."""
    if varde:
        tag = '<meta name="recept:%s" content="%s">' % (namn, varde)
    ny = re.sub(r'[ \t]*<meta name="recept:%s" content="[^"]*">\n?' % re.escape(namn), '', s)
    if varde:
        if re.search(r'<meta name="recept:maskiner"', ny):
            ny = re.sub(r'(<meta name="recept:maskiner" content="[^"]*">)', r'\1\n    ' + tag, ny, count=1)
        else:
            ny = ny.replace('</head>', '    ' + tag + '\n</head>', 1)
    return ny


def kör():
    maskiner = lasta_maskiner()
    upd, tot, bort = 0, 0, 0
    for f in sorted(glob.glob(os.path.join(ROT, 'recept', '*', '*.html'))):
        rel = os.path.relpath(f, ROT).replace(os.sep, '/')
        try:
            s = open(f, encoding='utf-8').read()
        except OSError:
            continue
        if 'STUB - receptet har flyttat' in s[:500]:
            continue
        hit = maskinalt_for_recept(s, maskiner)
        if hit:
            innehall = ' | '.join(
                '%s · %s%s %s' % (n, p, (' ' + t) if t else '', NOT_MARK)
                for n, p, t, _poang, _mid in hit)
            ny = satt_meta(s, 'maskinalt', innehall.replace('&', '&amp;').replace('"', '&quot;'))
        else:
            ny = satt_meta(s, 'maskinalt', '')
            if re.search(r'<meta name="recept:maskinalt"', s):
                bort += 1
        if ny != s:
            open(f, 'w', encoding='utf-8').write(ny)
            upd += 1
            tot += len(hit)
            if hit:
                print('  🤝 %s: %s' % (rel, '; '.join('%s → %s' % (h[0], h[1]) for h in hit)))
            else:
                print('  🧹 %s: inga programförslag (meta borttagen)' % rel)
    print('🤝 Maskinkopplaren: %d maskiner granskade · %d recept uppdaterade · %d programförslag · %d tömda'
          % (len(maskiner), upd, tot, bort))
    return 0


def main(argv):
    os.chdir(ROT)
    return kör()


if __name__ == '__main__':
    sys.exit(main(sys.argv))
