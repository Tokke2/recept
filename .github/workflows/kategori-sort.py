#!/usr/bin/env python3
# ============================================================
# PLATS: /.github/workflows/kategori-sort.py
# 🧹 KATEGORIROBOTEN ("bättre robot för att sortera kategorier
# och lägga alla recept rätt") + ordningen i receptsamlingen.
# ------------------------------------------------------------
# 1) KATEGORI-KONTROLL: varje recepts meta recept:kategori ska
#    vara SAMMA som mappen den ligger i (mappen = sanningen,
#    t.ex. kokt ris i tillbehor/, baconmuffins i bakning/).
#    Fel meta rättas direkt i filen.
# 1b) FLYTT-LÄGE (ägarens order 2026-12-15: "alla recept ska flyttas
#    rätt, skapa ny kategori om det behövs – robot ska sköta"):
#    recept som ligger i FEL mapp flyttas med git mv till rätt
#    kategori + STUB på gamla adressen (magic marker + refresh +
#    canonical) – gamla länkar lever vidare, inget raderas. Ny
#    kategori skapas automatiskt om målmappen saknas.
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
# KAT_ORD) – används för VARNING när mappen ser fel ut (roboten
# FLYTTAR nu via FLYTT_TABELL nedan, men flyttar aldrig på gissning).
# SPECIFIKT FÖRE GENERELLT (första träffen vinner): receptord
# ("toastbröd", "våfflor", "ananaskaka", "mjukglass", "hundglass")
# före kategoriorden ("sylt", "glass") som annars fångar ingredienser.
NYCKEL = [
    ('kokt ris', 'tillbehor'), ('kokt potatis', 'tillbehor'), ('kokt pasta', 'tillbehor'),
    ('hund', 'husdjur'), ('husdjur', 'husdjur'), ('katt', 'husdjur'),
    ('toastbröd', 'brod'), ('frallor', 'brod'), ('limpa', 'brod'), ('pita', 'brod'),
    ('bröd', 'brod'),
    ('proteinshake', 'saft'), ('slush', 'saft'), ('shake', 'saft'), ('smoothie', 'saft'),
    ('saft', 'saft'), ('juice', 'saft'), ('dryck', 'saft'),
    ('mjukglass', 'glass'), ('glass', 'glass'), ('sorbet', 'glass'),
    ('ananaskaka', 'efterratt'),   # 🍮 efterrätt (flytt 2026-12-22)
    ('janssons', 'varmratt'),      # 🍲 janssons = varmrätt (ägarens fråga: "bröd?")
    ('kålrotsstavar', 'snacks'),   # 🥨 kålrotsstavar = snacks (flytt 2026-12-23)
    ('efterrätt', 'efterratt'), ('dessert', 'efterratt'), ('pudding', 'efterratt'), ('mousse', 'efterratt'),
    ('våfflor', 'bakning'), ('kaka', 'bakning'),
    ('muffins', 'bakning'), ('muffin', 'bakning'), ('smulpaj', 'bakning'),
    ('pajdeg', 'deg'), ('smuldeg', 'deg'), ('pizzadeg', 'deg'),
    ('tillbehör', 'tillbehor'), ('gröt', 'tillbehor'),
    ('dipp', 'sas'), ('dressing', 'sas'), ('ketchup', 'sas'),
    ('aioli', 'sas'), ('majonnäs', 'sas'), ('sås', 'sas'),
    ('sylt', 'sylt'), ('marmelad', 'sylt'),
    ('snacks', 'snacks'), ('chips', 'snacks'), ('jerky', 'snacks'),
    ('raggmunk', 'varmratt'), ('kött', 'varmratt'), ('gryta', 'varmratt'),
    ('filé', 'varmratt'), ('kyckling', 'varmratt'),
    ('paj', 'bakning'), ('deg', 'deg'),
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
        r = subprocess.run(['git', 'log', '--follow', '--diff-filter=A', '--format=%as',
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
            # 🏷️ viktad läsning av HELA receptet: varna bara när rubriken/
            # metan INTE stödjer mappen (brödtext-brus som "servera som
            # sås" räknar ej) och ett annat kategoriord har riktiga träffar
            _delar = _vikt_delar(s)
            _basta, _bp = _basta_kat(_delar)
            gissat = (_basta if _bp.get(_basta, 0.0) >= 1.0
                      and _poang(_identitet(s), kat_mapp) == 0 else None)
            if gissat and gissat != kat_mapp:
                print('  ⚠️ mappen %s kan vara fel för "%s" (nyckelord säger %s) – flyttar EJ, flytta för hand + stub' % (kat_mapp, rel, gissat))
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


# ── FLYTT-TABELLEN (ägarens order 2026-12-15) ────────────────
# {dagens relativa väg: (rätt kategori, varför)} – roboten flyttar
# receptet med git mv, lämnar STUB på gamla adressen, rättar
# kategori-meta, flyttar og-bilden och rättar referenser i recept
# + json. Idempotent: recept som redan ligger rätt hoppas.
KAT_INFO = {
    'tillbehor': ('🥔', 'Tillbehör & bas'), 'husdjur': ('🐶', 'Husdjur'),
    'sas': ('🥣', 'Sås & dressing'), 'sylt': ('🫙', 'Sylt & marmelad'),
    'saft': ('🧃', 'Saft & dryck'), 'glass': ('🍦', 'Glass & fryst'),
    'snacks': ('🥨', 'Snacks'), 'brod': ('🍞', 'Bröd'), 'deg': ('🥖', 'Deg'),
    'bakning': ('🍰', 'Bakning & fika'), 'efterratt': ('🍮', 'Efterrätt'),
    'varmratt': ('🍲', 'Varmrätter'), 'ovrigt': ('🍴', 'Övrigt'),
}

FLYTT_TABELL = {
    'bakning/kanellimpa.html': ('brod', 'limpa = bröd'),
    'bakning/pajdeg-i-bakmaskin.html': ('deg', 'degar bor i deg/ (pizzadeg, smuldeg)'),
    'varmratt/frysbar-tomatsas-pa-egna-tomater-squash-lok-vitlok.html':
        ('sas', 'tomatsås = sås'),
    'sylt/syltfyllda-vafflor-i-airfryer.html': ('bakning', 'våfflor = bakning (sylten är fyllning)'),
    'sylt/risgrynsgrot-i-bakmaskin-allt-kokat-med.html': ('tillbehor', 'gröt = maskinkokt basvara'),
    'ovrigt/squashraggmunk-med-protein.html': ('varmratt', 'raggmunk = maträtt'),
    # 🍮 Efterrätt-kategorin (ägarens order 2026-12-22, förslag 13):
    'bakning/ananaskaka-med-svartvinbarssylt-i-riskokare.html':
        ('efterratt', 'ananaskaka = klassisk efterrätt'),
    # 🐛 felplacerat: ett BRÖD låg i saft/ (ämnesordet "saftig" vilse)
    'saft/ragbrod-med-yoghurt-protein.html': ('brod', 'rågbröd = bröd'),
    'brod/janssons-frestelse-med-bacon-palsternacka.html': ('varmratt', 'janssons frestelse = varmrätt'),
    'sas/rostade-kalrotsstavar.html': ('snacks', 'kålrotsstavar = snacks'),
    # 🍰 läst ur HELA receptet (ägarens order 2026-12-26: sockerkaka
    # är bakning – ämnesordet 'saft[ig]' i 'sockerkaka' vilsegledde)
    'saft/proteinsockerkaka.html': ('bakning', 'sockerkaka = bakning & fika'),
}

SIDA = 'https://tokke2.github.io/recept/'

# 🏷️ FULLTEXT-LÄSNINGEN (ägarens order 2026-12-26: "Kategoriroboten
# ska läsa av hela receptet och lägga recepten rätt"). Nyckelorden
# matchas som HELA ORD (\b) – tidigare delsträngsvillkor gjorde att
# "sockerkaka" innehöll "saft" och receptet landade i Saft & dryck!
def _fulltext(s):
    t = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', s, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = re.sub(r'\s+', ' ', t)
    return t.lower()


def _hela_ord(text, ord_):
    return re.search(r'\b' + re.escape(ord_) + r'\b', text) is not None


def _ord_slut(text, ord_):
    '''🧩 SAMMANSÄTTNING: "Baconmuffins" innehåller "muffins" som ord-
    slut – svensk sammansättning ska klassas som sitt huvudord. Bara
    nyckelord ≥ 4 bokstäver (annars matchar "ost" inuti "frost").'''
    if len(ord_) < 4 or ' ' in ord_:
        return False
    return re.search(r'[a-zåäö]' + re.escape(ord_) + r'\b', text) is not None


def _vikt_delar(s):
    '''🏷️ VIKTAD FULLTEXT (ägarens order 2026-12-26: "bättre robotar,
    läs hela receptet"): titel/namn väger 3, taggar/beskrivning 2,
    rubriker 1, brödtext 0,25. Rubriken talar vad rätten ÄR – bröd-
    texten bara vad den NÄMNER (serveringsförslag: "servera som sås"
    får aldrig slå "kycklinggryta" i titeln).'''
    delar = []
    t = re.search(r'<title[^>]*>([\s\S]*?)</title>', s, re.I)
    if t:
        delar.append((re.sub(r'<[^>]+>', ' ', t.group(1)), 3.0))
    for f, v in (('namn', 3.0), ('taggar', 2.0), ('beskrivning', 2.0)):
        m = _meta(s, f)
        if m:
            delar.append((m, v))
    for r in re.findall(r'<h[1-3][^>]*>([\s\S]*?)</h[1-3]>', s, re.I):
        delar.append((re.sub(r'<[^>]+>', ' ', r), 1.0))
    delar.append((_fulltext(s), 0.25))
    return delar


def _identitet(s):
    '''Rubrik + meta = vad rätten HETER (brödtexten räknas ej).'''
    delar = []
    t = re.search(r'<title[^>]*>([\s\S]*?)</title>', s, re.I)
    if t:
        delar.append((re.sub(r'<[^>]+>', ' ', t.group(1)), 3.0))
    for f in ('namn', 'taggar', 'beskrivning'):
        m = _meta(s, f)
        if m:
            delar.append((m, 2.0))
    return delar


def _poang(delar, kat):
    '''Viktad poäng för kategori `kat` – en träff per fält räcker
    (hela ord ELLER svensk sammansättning: "Baconmuffins" → muffins).'''
    poang = 0.0
    for text, vikt in delar:
        t = text.lower()
        if any(_hela_ord(t, o) or _ord_slut(t, o) for o, k in NYCKEL if k == kat):
            poang += vikt
    return poang


def _basta_kat(delar):
    '''Kategorin med högst viktad poäng (oavgjort: första i KAT_ORDNING).'''
    poang = {k: _poang(delar, k) for k in KAT_ORDNING}
    basta = KAT_ORDNING[0]
    for k in KAT_ORDNING:
        if poang[k] > poang[basta]:
            basta = k
    return basta, poang


def auto_flytt():
    '''Läser av HELA receptet (viktat: rubrik > meta > rubriker >
    brödtext) → recept som sin rubrik/meta INTE stödjer men som ett
    annat kategoriord tydligt stödjer flyttas dit (git mv + stub +
    referenser, samma maskiner som FLYTT_TABELL). Flyttar ALDRIG på
    brödtext-brus: nuvarande kategori måste ha NOLL viktad poäng och
    målet minst 1,0 (rubrik-/meta-/rubrikträff).'''
    extra = []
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
            delar = _vikt_delar(s)
            if not delar or len(delar[-1][0]) < 400:
                continue    # tunn text (t.ex. rättelsesida) – aldrig gissning
            basta, poang = _basta_kat(delar)
            kat_mapp = rel.split('/')[0] if '/' in rel else 'ovrigt'
            if (basta != kat_mapp and basta in KAT_ORDNING
                    and poang.get(kat_mapp, 0.0) == 0 and poang[basta] >= 1.0
                    and rel not in FLYTT_TABELL):
                extra.append((rel, basta))
                print('  🏷️ fulltext: %s ligger i %s men receptet säger %s (viktat %.1f) → flyttar'
                      % (rel, kat_mapp, basta, poang[basta]))
    for rel, kat in extra:
        FLYTT_TABELL[rel] = (kat, 'robotens viktade fulltext-läsning av hela receptet')


def _skriv_stub(gammal_rel, ny_rel):
    """Vidarebefordring på gamla adressen (samma mönster som tidigare flyttar)."""
    nykat, basnamn = ny_rel.split('/', 1)
    em, label = KAT_INFO.get(nykat, ('🍴', nykat))
    with open(os.path.join(ROT, 'recept', gammal_rel), 'w', encoding='utf-8') as fp:
        fp.write(
            '<!DOCTYPE html>\n'
            '<!-- PLATS: /recept/%s  (STUB - receptet har flyttat) -->\n'
            '<!-- STUB - receptet har flyttat (kategoriroboten: %s → %s) -->\n'
            '<html lang="sv">\n<head>\n<meta charset="UTF-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            '<meta name="robots" content="noindex">\n'
            '<meta http-equiv="refresh" content="0; url=../%s/%s">\n'
            '<link rel="canonical" href="%srecept/%s">\n'
            '<title>Receptet har flyttat till %s | Mitt Maskinkök</title>\n'
            '<style>body{font-family:\'Segoe UI\',system-ui,sans-serif;background:#f6f3ee;color:#2c3e50;'
            'display:flex;align-items:center;justify-content:center;min-height:60vh;padding:24px;}'
            'a{background:#c0392b;color:#fff;padding:13px 22px;border-radius:10px;'
            'text-decoration:none;font-weight:700;}</style>\n'
            '</head>\n<body><div style="text-align:center;"><div style="font-size:2.5rem;">%s</div>'
            '<p>Receptet har flyttat till kategorin <b>%s</b>.</p>'
            '<a href="../%s/%s">Till receptet →</a></div></body>\n</html>\n'
            % (gammal_rel, gammal_rel.split('/')[0], nykat,
               nykat, basnamn, SIDA, ny_rel, label, em, label, nykat, basnamn))


def flytt():
    """Flyttar recept som ligger i fel kategori (se FLYTT_TABELL).
    git mv + stub på gamla vägen + meta/og/referenser. RADERAR ALDRIG."""
    fixar = []
    for rel, (nykat, varfor) in FLYTT_TABELL.items():
        gammal_vag = os.path.join(ROT, 'recept', rel)
        if not os.path.exists(gammal_vag):
            continue                     # redan flyttad – idempotent
        try:
            with open(gammal_vag, encoding='utf-8') as fp:
                s = fp.read()
        except OSError:
            continue
        if STUB_MÄRK in s[:400]:
            continue                     # redan en stub – inget att flytta
        basnamn = os.path.basename(rel)
        ny_rel = nykat + '/' + basnamn
        if rel == ny_rel:
            continue
        if not os.path.isdir(os.path.join(ROT, 'recept', nykat)):
            os.makedirs(os.path.join(ROT, 'recept', nykat), exist_ok=True)  # 🆕 ny kategori
            if nykat not in KAT_ORDNING:
                fixar.append('🆕 NY KATEGORI "%s" skapad – lägg till i recept.html '
                             '(KATEGORIER) + KAT_ORDNING/KAT_INFO' % nykat)
        subprocess.run(['git', 'mv', 'recept/' + rel, 'recept/' + ny_rel],
                       cwd=ROT, check=True, capture_output=True)
        ny_vag = os.path.join(ROT, 'recept', ny_rel)
        s = _satt_meta(s, 'kategori', nykat)
        # og-bilden flyttas med (namnet bygger på kategorin); finns den
        # inte pekar gamla meta-rader på en bild som aldrig fanns → de
        # stryks och og-roboten genererar nya vid nästa körning
        gam_og = 'images/og/%s--%s.jpg' % (rel.split('/')[0], basnamn[:-5])
        ny_og = 'images/og/%s--%s.jpg' % (nykat, basnamn[:-5])
        if os.path.exists(os.path.join(ROT, gam_og)):
            subprocess.run(['git', 'mv', gam_og, ny_og], cwd=ROT, check=True, capture_output=True)
            s = s.replace(gam_og, ny_og)
        elif gam_og in s:
            s = '\n'.join(rad for rad in s.split('\n') if gam_og not in rad)
        with open(ny_vag, 'w', encoding='utf-8') as fp:
            fp.write(s)
        # referenser i alla recept (stubbar hoppas) + json-referenserna
        # (sitemap/recept-index regenereras av sina egna robotar)
        for rot_dir, _dirs, filer in os.walk(os.path.join(ROT, 'recept')):
            for f in filer:
                if not f.endswith('.html'):
                    continue
                p = os.path.join(rot_dir, f)
                try:
                    with open(p, encoding='utf-8') as fp:
                        inneh = fp.read()
                except OSError:
                    continue
                if STUB_MÄRK in inneh[:400] or rel not in inneh:
                    continue
                with open(p, 'w', encoding='utf-8') as fp:
                    fp.write(inneh.replace(rel, ny_rel))
        for jf in ('json/ingrediens-synk.json', 'json/maskin-recept.json',
                   'json/some-utkast.json'):
            p = os.path.join(ROT, jf)
            if not os.path.exists(p):
                continue
            try:
                with open(p, encoding='utf-8') as fp:
                    inneh = fp.read()
            except OSError:
                continue
            if rel in inneh:
                with open(p, 'w', encoding='utf-8') as fp:
                    fp.write(inneh.replace(rel, ny_rel))
        _skriv_stub(rel, ny_rel)
        fixar.append('%s → %s (%s) + stub på gamla adressen' % (rel, ny_rel, varfor))
    return fixar


def kör():
    auto_flytt()          # 🏷️ läs hela recepten först → fyll FLYTT_TABELL
    flytt_fixar = flytt()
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
          'överst) · meta-fixar: %d · flyttar: %d · index ändrat: %s'
          % (len(poster), len(meta_fixar), len(flytt_fixar), ändrad_index))
    for f in flytt_fixar:
        print('  🚚 ' + f)
    for f in meta_fixar:
        print('  🔧 ' + f)
    return ändrad_index or bool(meta_fixar) or bool(flytt_fixar)


def main(argv):
    os.chdir(ROT)
    kör()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
