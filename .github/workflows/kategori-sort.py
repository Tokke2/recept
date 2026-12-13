#!/usr/bin/env python3
# ============================================================
# PLATS: /.github/workflows/kategori-sort.py
# 🧹 KATEGORIROBOTEN ("bättre robot för att sortera kategorier
# och lägga alla recept rätt") + ordningen i receptsamlingen.
# ------------------------------------------------------------
# 1) KATEGORI-KONTROLL: varje recepts meta recept:kategori ska
#    vara SAMMA som mappen den ligger i (mappen = sanningen,
#    t.ex. kokt ris i tillbehor/, baconmuffins i bakning/).
#    Fel meta rättas direkt i filen (filen flyttas aldrig –
#    adresser får inte ändras).
# 2) json/recept-index.json SKRIVS OM I RÄTT ORDNING:
#    per kategori (receptsamlingens flikordning) – och INOM
#    kategorin överst: receptet som senast verifierats eller
#    lagts till (senaste datum av verif/tillagd vinner), sedan
#    övriga nyaste först, sedan A–Ö. Varje post får även fält
#    namn, laggd (tilläggsdatum ur git), verifierad + verif_datum
#    (ur recept:verifierad-meta) – recept.html använder dem för
#    sortering och 🆕-märkning.
# Idempotent: skriver bara när något ändrats. Stubbar/MALL hoppas.
# ============================================================
import json
import os
import re
import subprocess
import sys

ROT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STUB_MÄRK = 'STUB - receptet har flyttat'
INDEX_FIL = 'json/recept-index.json'

# receptsamlingens flikordning (samma som recept.html KATEGORIER minus matratt)
KAT_ORDNING = ['tillbehor', 'husdjur', 'sas', 'sylt', 'saft', 'glass',
               'snacks', 'brod', 'deg', 'bakning', 'efterratt', 'varmratt', 'ovrigt']

# 🧪 Förbättrad nyckelordslista (utökad variant av sjalvlakningens
# KAT_ORD) – används för VARNING när mappen ser fel ut, men mappen
# är alltid sanningen (roboten flyttar aldrig filer).
NYCKEL = [
    ('kokt ris', 'tillbehor'), ('kokt potatis', 'tillbehor'), ('kokt pasta', 'tillbehor'),
    ('tillbehör', 'tillbehor'), ('dipp', 'sas'), ('dressing', 'sas'), ('ketchup', 'sas'),
    ('aioli', 'sas'), ('majonnäs', 'sas'), ('hund', 'husdjur'), ('husdjur', 'husdjur'),
    ('sylt', 'sylt'), ('marmelad', 'sylt'), ('smulpaj', 'bakning'), ('paj', 'bakning'),
    ('glass', 'glass'), ('sorbet', 'glass'), ('shake', 'saft'), ('smoothie', 'saft'),
    ('slush', 'saft'), ('juice', 'saft'), ('dryck', 'saft'), ('snacks', 'snacks'),
    ('chips', 'snacks'), ('jerky', 'snacks'), ('pizzadeg', 'deg'), ('smuldeg', 'deg'),
    ('bröd', 'brod'), ('limpa', 'brod'), ('frallor', 'brod'), ('toastbröd', 'brod'),
    ('limpa', 'brod'), ('kaka', 'bakning'), ('muffins', 'bakning'), ('muffin', 'bakning'),
    ('deg', 'deg'), ('kött', 'varmratt'), ('gryta', 'varmratt'), ('filé', 'varmratt'),
    ('kyckling', 'varmratt'), ('sås', 'sas'),
]


def _meta(s, namn):
    m = re.search(r'<meta name="recept:%s" content="([^"]*)"' % re.escape(namn), s)
    return m.group(1).strip() if m else ''


def _satt_meta(s, namn, varde):
    ny = re.sub(r'<meta name="recept:%s" content="[^"]*"' % re.escape(namn),
                '<meta name="recept:%s" content="%s"' % (namn, varde), s, count=1)
    return ny


def laggd_datum(rel):
    """Datumet receptet LADDDES TILL (första commit som skapade filen)."""
    try:
        r = subprocess.run(['git', 'log', '--diff-filter=A', '--format=%as',
                            '--', 'recept/' + rel],
                           capture_output=True, text=True, timeout=15, cwd=ROT)
        d = (r.stdout or '').strip().split('\n')[0]
        return d if re.fullmatch(r'\d{4}-\d{2}-\d{2}', d or '') else ''
    except Exception:
        return ''


def samla():
    """Alla aktiva recept → dict med fil/kategori/namn/verif/laggd + meta-fixar."""
    poster, meta_fixar = [], []
    mapp = os.path.join(ROT, 'recept')
    for rot_dir, _dirs, filer in os.walk(mapp):
        for namn in sorted(filer):
            if not namn.endswith('.html') or namn.upper().startswith('MALL'):
                continue
            full = os.path.join(rot_dir, namn)
            rel = os.path.relpath(full, mapp).replace(os.sep, '/')
            try:
                s = open(full, encoding='utf-8').read()
            except OSError:
                continue
            if STUB_MÄRK in s[:400]:
                continue
            kat_mapp = rel.split('/')[0] if '/' in rel else 'ovrigt'
            # 1) meta:kategori ska matcha mappen (mappen = sanningen)
            kat_meta = _meta(s, 'kategori')
            if kat_meta != kat_mapp and kat_mapp in KAT_ORDNING:
                s = _satt_meta(s, 'kategori', kat_mapp)
                open(full, 'w', encoding='utf-8').write(s)
                meta_fixar.append('%s: %s → %s' % (rel, kat_meta or '(saknas)', kat_mapp))
            verif = _meta(s, 'verifierad')
            if verif and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', verif):
                verif = ''
            namn = _meta(s, 'namn') or rel
            # 2) mappen ser fel ut? (varning i utdata – flyttar aldrig)
            text = (namn + ' ' + _meta(s, 'taggar')).lower()
            gissat = next((k for o, k in NYCKEL if o in text), None)
            if gissat and gissat != kat_mapp and kat_mapp == 'ovrigt':
                print('  ⚠️ mappen %s kan vara fel för "%s" (nyckelord säger %s) – flyttar EJ' % (kat_mapp, rel, gissat))
            poster.append({
                'fil': rel,
                'kategori': kat_mapp,
                'namn': namn,
                'laggd': laggd_datum(rel),
                'verifierad': bool(verif),
                'verif_datum': verif,
            })
    return poster, meta_fixar


def ordningsnyckel(p):
    """Kategorifliken ordning → senast verifierad/lagd överst → nyast → A–Ö."""
    def senast(p):
        return max(p.get('verif_datum') or '', p.get('laggd') or '')
    datum = senast(p)
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', datum or ''):
        ny, mm, dd = (int(x) for x in datum.split('-'))
        datum_key = [-ny, -mm, -dd]        # fallande: senaste datum först
    else:
        datum_key = [9999, 0, 0]           # inget datum = sist i gruppen
    return (
        KAT_ORDNING.index(p['kategori']) if p['kategori'] in KAT_ORDNING else 99,
        '' if p['verifierad'] else '1',    # verifierade först
        datum_key,
        p['namn'].lower(),
    )


def kör():
    poster, meta_fixar = samla()
    poster.sort(key=ordningsnyckel)
    ny = {'_plats': '/json/recept-index.json (KATEGORIROBOTEN kategori-sort.py – '
                    'sorterad: kategori → senast verifierad/tillagd överst → nyast → A–Ö)',
          'recept': poster}
    gammal = None
    try:
        gammal = json.load(open(os.path.join(ROT, INDEX_FIL), encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        pass
    ändrad_index = gammal != ny
    if ändrad_index:
        json.dump(ny, open(os.path.join(ROT, INDEX_FIL, ), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
    print('🧹 Kategoriroboten: %d recept sorterade (kategori → senast verif/tillagd '
          'överst) · meta-fixar: %d · index ändrat: %s'
          % (len(poster), len(meta_fixar), ändrad_index))
    for f in meta_fixar:
        print('  🔧 ' + f)
    return ändrad_index or bool(meta_fixar)


def main(argv):
    os.chdir(ROT)
    kör()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
