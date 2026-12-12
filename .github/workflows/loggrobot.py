#!/usr/bin/env python3
# ============================================================
# PLATS: /.github/workflows/loggrobot.py
# 📔 DEN AVANCERADE DAGLIGA LOGGROBOTEN
# ------------------------------------------------------------
# Struktur (dagens loggar LIGGA DIREKT i loggar/ – arkivet
# ligger i undermappen):
#
#   loggar/
#     dagens-logg.md       ← allmänna händelser idag     (roteras)
#     fel-logg.md          ← dagens NYA fel              (roteras)
#     robotar-logg.md      ← robotarnas arbete idag      (roteras)
#     samlad-fel-logg.md   ← ALLA EJ åtgärdade fel
#                            (persistent – arkiveras ALDRIG)
#     arkiv/<YYYY-MM-DD>/  ← gårdagens (och äldres) 3 filer,
#                            behålls 7 dagar – sen raderas
#
# Regler:
#   · Dagens logg = exakt 3 filer (+ samlad fel-logg som är
#     persistent). Roboten skapar aldrig fler filer i roten.
#   · Vid dagsbyte flyttas de 3 filerna till arkiv/<LOGGDAG>/
#     (LOGGDAG står i filens första rad). Arkivdagarna som är
#     äldre än 7 dagar raderas helt.
#   · samlad-fel-logg.md RENSAS AUTOMATISKT: en post tas bort
#     när dess Status innehåller "ÅTGÄRDAD" ELLER när postens
#     Kontroll-kommando passerar (exit 0). Varje rensning
#     noteras i dagens-logg.md (spår finns kvar i arkivet).
#   · Fel läggs in av robotar/ägaren med:
#       python .github/workflows/loggrobot.py fel "källa" "vad som är fel" ["kontroll-kommando"]
#     och markeras lösta med:
#       python .github/workflows/loggrobot.py los FEL-YYYYMMDD-NN "anteckning"
#   · Tidszon: UTC (samma som övriga robot-croner).
# ============================================================
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone

ROT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOGGAR = 'loggar'
ARKIV = 'arkiv'
BEHALL_DAGAR = 7          # arkiverade loggar lever i 7 dagar, sen raderas de
DAGENS_FILER = ['dagens-logg.md', 'fel-logg.md', 'robotar-logg.md']
SAMLAD = 'samlad-fel-logg.md'

_MALLAR = {
    'dagens-logg.md': (
        '# 📔 Dagens logg – {dag}\n\n'
        'Allmänna händelser på sajten: loggkörningar, pushes, Pages-byggen,\n'
        'underhåll. Tider i UTC. Igårdagens fil finns i arkiv/{igår}/.\n'),
    'fel-logg.md': (
        '# 🚨 Dagens nya fel – {dag}\n\n'
        'Nya fel som hittats idag. Överblick av ALLA olösta fel:\n'
        'samlad-fel-logg.md (den rensas automatiskt när fel åtgärdats).\n'),
    'robotar-logg.md': (
        '# 🤖 Robotar-logg – {dag}\n\n'
        'Vad robotarna gjorde idag (commits sen 24 h + loggrobotens steg).\n'),
}


def _idag():
    return datetime.now(timezone.utc).strftime('%Y-%m-%d')


def _idag_dt():
    return datetime.now(timezone.utc).date()


def _tid():
    return datetime.now(timezone.utc).strftime('%H:%M')


def _p(rot, *delar):
    return os.path.join(rot, LOGGAR, *delar)


def _git(rot, *args):
    """Kör git i repot; None vid fel (t.ex. temp-dir utan git i testerna)."""
    try:
        r = subprocess.run(['git', '-C', rot] + list(args), capture_output=True,
                           text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:
        return None


def _gh_pages_status():
    """Pages-byggets status via gh – None om gh/ej inloggad."""
    repo = os.environ.get('GITHUB_REPOSITORY', 'Tokke2/recept')
    try:
        r = subprocess.run(['gh', 'api', 'repos/%s/pages/builds/latest' % repo],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            import json
            d = json.loads(r.stdout)
            return '%s @ %s' % (d.get('status', '?'), (d.get('commit') or '?')[:7])
    except Exception:
        pass
    return None


# ── Skapa/rotera dagens filer ────────────────────────────────

def skapa_dagens_fil(rot, namn, dag=None):
    """Skapar dagens fil med mall – gör INGENTING om den redan finns."""
    dag = dag or _idag()
    p = _p(rot, namn)
    if os.path.exists(p):
        return False
    os.makedirs(os.path.dirname(p), exist_ok=True)
    igår = (datetime.now(timezone.utc).date() - timedelta(days=1)).isoformat()
    mall = _MALLAR.get(namn, '# {dag}\n').format(dag=dag, igår=igår)
    with open(p, 'w', encoding='utf-8') as fp:
        fp.write('<!-- LOGGDAG: %s · FIL: %s · robotägd, roteras av loggroboten -->\n'
                 % (dag, namn))
        fp.write(mall)
    return True


def _loggdag(rot, namn):
    """Läser LOGGDAG ur filens första rad – None om den saknas."""
    try:
        with open(_p(rot, namn), encoding='utf-8') as fp:
            m = re.search(r'LOGGDAG:\s*(\d{4}-\d{2}-\d{2})', fp.readline())
            return m.group(1) if m else None
    except OSError:
        return None


def rotera(rot):
    """Dagsbyte: gamla dagens-filer → arkiv/<dag>/, dagens skapas om,
    arkivdagar äldre än 7 dagar raderas. Idempotent."""
    dag = _idag()
    os.makedirs(_p(rot, ARKIV), exist_ok=True)   # arkivet finns alltid
    for namn in DAGENS_FILER:
        p = _p(rot, namn)
        gammal_dag = _loggdag(rot, namn)
        if os.path.exists(p) and gammal_dag and gammal_dag != dag:
            mål_dir = _p(rot, ARKIV, gammal_dag)
            os.makedirs(mål_dir, exist_ok=True)
            mål = os.path.join(mål_dir, namn)
            if os.path.exists(mål):          # samma dag finns redan – slå ihop
                with open(mål, 'a', encoding='utf-8') as fp:
                    fp.write('\n' + open(p, encoding='utf-8').read())
                os.remove(p)
            else:
                shutil.move(p, mål)
        skapa_dagens_fil(rot, namn, dag)     # skapas bara om den nu saknas
    _stada_arkiv(rot)
    # samlad fel-logg ska alltid finnas men arkiveras ALDRIG
    if not os.path.exists(_p(rot, SAMLAD)):
        with open(_p(rot, SAMLAD), 'w', encoding='utf-8') as fp:
            fp.write('<!-- PLATS: /loggar/samlad-fel-logg.md · SAMLAD FEL-LOGG\n'
                     '     Persistent fil – arkiveras ALDRIG. Innehåller ALLA EJ\n'
                     '     åtgärdade fel. Loggroboten raderar en post automatiskt\n'
                     '     när dess Status blir "ÅTGÄRDAD" eller när dess\n'
                     '     Kontroll-kommando passerar (exit 0). -->\n'
                     '# 🧯 Samlad fel-logg – alla ej åtgärdade fel\n\n')


def _stada_arkiv(rot):
    """Raderar arkivdagar äldre än BEHALL_DAGAR (7 dagar)."""
    arkiv = _p(rot, ARKIV)
    if not os.path.isdir(arkiv):
        return
    gräns = _idag_dt() - timedelta(days=BEHALL_DAGAR)
    for namn in os.listdir(arkiv):
        p = os.path.join(arkiv, namn)
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', namn) and os.path.isdir(p):
            try:
                d = datetime.strptime(namn, '%Y-%m-%d').date()
            except ValueError:
                continue
            if d < gräns:
                shutil.rmtree(p, ignore_errors=True)


def _logga(rot, fil, rad):
    """Lägger en tidsstämplad rad sist i en dagens-fil."""
    p = _p(rot, fil)
    if not os.path.exists(p):
        skapa_dagens_fil(rot, fil)
    with open(p, 'a', encoding='utf-8') as fp:
        fp.write('- %s · %s\n' % (_tid(), rad))


# ── Fel-hantering (samlad fel-logg) ──────────────────────────

def _läs_samlad(rot):
    p = _p(rot, SAMLAD)
    if not os.path.exists(p):
        return '', []
    rader = open(p, encoding='utf-8').read().split('\n')
    förstål = []
    block = None
    for r in rader:
        if r.startswith('### FEL-'):
            if block:
                förstål.append(block)
            block = [r]
        elif block is None:
            förstål.append(r)
        else:
            block.append(r)
    if block:
        förstål.append(block)
    return förstål


def _spara_samlad(rot, delar):
    ut = []
    for d in delar:
        ut.extend(d if isinstance(d, list) else [d])
    with open(_p(rot, SAMLAD), 'w', encoding='utf-8') as fp:
        fp.write('\n'.join(ut).rstrip('\n') + '\n')


def _block_id(block):
    m = re.match(r'### (FEL-\d{8}-\d+)', block[0])
    return m.group(1) if m else None


def nytt_fel(rot, källa, meddelande, kontroll=''):
    """Registrerar ett nytt fel i dagens fel-logg + samlad fel-logg.
    kontroll = valfritt kommando; passerar det (exit 0) auto-åtgärdas felet."""
    dag = _idag()
    ymd = dag.replace('-', '')
    # numrera: största NuNN för idag (i samlad + dagens fel-logg) + 1
    nummer = 0
    for p in (_p(rot, SAMLAD), _p(rot, 'fel-logg.md')):
        if os.path.exists(p):
            for m in re.finditer(r'FEL-%s-(\d+)' % ymd, open(p, encoding='utf-8').read()):
                nummer = max(nummer, int(m.group(1)))
    fel_id = 'FEL-%s-%03d' % (ymd, nummer + 1)
    block = ['### %s · %s %s · källa: %s' % (fel_id, dag, _tid(), källa),
             '- **Fel:** %s' % meddelande]
    if kontroll:
        block.append('- **Kontroll:** `%s`' % kontroll)
    block.append('- **Status:** EJ ÅTGÄRDAD')
    _logga(rot, 'fel-logg.md', 'nytt fel `%s` från %s – %s' % (fel_id, källa, meddelande))
    _logga(rot, 'dagens-logg.md', 'fel-loggen: `%s` registrerat (%s)' % (fel_id, källa))
    if not os.path.exists(_p(rot, SAMLAD)):
        rotera(rot)
    delar = _läs_samlad(rot)
    delar.append(block)
    delar.append('')
    _spara_samlad(rot, delar)
    return fel_id


def markera_atgard(rot, fel_id, anteckning=''):
    """Sätter Status: ÅTGÄRDAD på en post (rensa gör synka_samlad sen)."""
    delar = _läs_samlad(rot)
    träff = False
    for d in delar:
        if isinstance(d, list) and _block_id(d) == fel_id:
            träff = True
            d[:] = [('- **Status:** ÅTGÄRDAD %s – %s' % (_idag(), anteckning or 'åtgärdat'))
                    if r.startswith('- **Status:**') else r for r in d]
    if träff:
        _spara_samlad(rot, delar)
    return träff


def synka_samlad(rot):
    """Automatisk rensning av samlad fel-logg:
    · Status innehåller ÅTGÄRDAD            → posten tas bort
    · Kontroll-kommando passerar (exit 0)   → posten auto-åtgärdas + tas bort
    Rensningar noteras i dagens-logg.md."""
    if not os.path.exists(_p(rot, SAMLAD)):
        return []
    delar = _läs_samlad(rot)
    kvar, rensade = [], []
    for d in delar:
        if not isinstance(d, list):
            kvar.append(d)
            continue
        fel_id = _block_id(d)
        status = next((r for r in d if r.startswith('- **Status:**')), '')
        kontroll = next((r for r in d if r.startswith('- **Kontroll:**')), '')
        # OBS: "EJ ÅTGÄRDAD" får inte räknas som åtgärdat – kräv ÅTGÄRDAD
        # direkt efter etiketten.
        if re.match(r'-\s*\*\*Status:\*\*\s*ÅTGÄRDAD', status):
            rensade.append((fel_id, 'markerat åtgärdat'))
            continue
        m = re.match(r'- \*\*Kontroll:\*\* `(.+?)`', kontroll)
        if m:
            try:
                r = subprocess.run(m.group(1), shell=True, cwd=rot,
                                   capture_output=True, timeout=120)
                ok = (r.returncode == 0)
            except Exception:
                ok = False
            if ok:
                rensade.append((fel_id, 'AUTO-åtgärdat (kontrollen passerar)'))
                continue
        kvar.append(d)
    if rensade:
        _spara_samlad(rot, kvar)
        for fel_id, varför in rensade:
            _logga(rot, 'dagens-logg.md',
                   'fel-loggen: `%s` rensad ur samlad fel-logg – %s' % (fel_id, varför))
    return rensade


# ── Full körning ─────────────────────────────────────────────

def kör(rot=ROT, källa='okänd'):
    rotera(rot)
    senaste = _git(rot, 'log', '-1', '--format=%h %s')
    _logga(rot, 'dagens-logg.md', '%s: loggkörning · senaste commit: %s'
           % (källa, senaste or 'okänd'))
    pages = _gh_pages_status()
    if pages:
        _logga(rot, 'dagens-logg.md', 'Pages-bygget: %s' % pages)
    # robotarnas arbete sen 24 h (grupperat på meddelandeprefix)
    logg = _git(rot, 'log', '--since=24 hours ago', '--format=%s')
    if logg:
        räknare = {}
        for rad in logg.split('\n'):
            nyckel = rad.split(':')[0].split(' – ')[0].strip() or rad[:40]
            räknare[nyckel] = räknare.get(nyckel, 0) + 1
        sammanfattning = ' · '.join('%s ×%d' % (k, v)
                                    for k, v in sorted(räknare.items(),
                                                       key=lambda x: -x[1]))
        _logga(rot, 'robotar-logg.md', 'commits sen 24 h: %s' % sammanfattning)
    rensade = synka_samlad(rot)
    return rensade


def status(rot=ROT):
    dag = _idag()
    print('Loggstatus %s (UTC)' % dag)
    for namn in DAGENS_FILER:
        p = _p(rot, namn)
        print('  %s – LOGGDAG %s %s' % (namn, _loggdag(rot, namn),
                                        '✓' if os.path.exists(p) else 'SAKNAS'))
    arkiv = _p(rot, ARKIV)
    if os.path.isdir(arkiv):
        dagar = sorted(n for n in os.listdir(arkiv)
                       if re.fullmatch(r'\d{4}-\d{2}-\d{2}', n))
        print('  arkiv: %s (behålls %d dagar)' % (', '.join(dagar) or 'tomt', BEHALL_DAGAR))
    if os.path.exists(_p(rot, SAMLAD)):
        öppna = [b for b in _läs_samlad(rot) if isinstance(b, list)]
        print('  öppna fel i samlad fel-logg: %d' % len(öppna))


# ── CLI ──────────────────────────────────────────────────────

def main(argv):
    rot = ROT
    cmd = argv[0] if argv else 'kör'
    if cmd in ('kör', 'run'):
        rensade = kör(rot, källa=os.environ.get('GITHUB_EVENT_NAME', 'manuell'))
        print('Loggkörning klar. Rensade poster: %s'
              % (', '.join(i for i, _ in rensade) or 'inga'))
    elif cmd == 'fel':
        if len(argv) < 3:
            print('Använd: loggrobot.py fel "källa" "meddelande" ["kontroll-kommando"]')
            return 1
        fel_id = nytt_fel(rot, argv[1], argv[2], argv[3] if len(argv) > 3 else '')
        synka_samlad(rot)
        print('Fel registrerat: %s' % fel_id)
    elif cmd == 'los':
        if len(argv) < 3:
            print('Använd: loggrobot.py los FEL-YYYYMMDD-NN "anteckning"')
            return 1
        if not markera_atgard(rot, argv[1], argv[2]):
            print('Hittade inte %s i samlad fel-logg.' % argv[1])
            return 1
        rensade = synka_samlad(rot)
        print('%s åtgärdat%s' % (argv[1],
                                 ' och rensat' if any(i == argv[1] for i, _ in rensade) else ' (rensa sker vid nästa körning)'))
    elif cmd == 'status':
        status(rot)
    else:
        print('Okänt kommando: %s (kör | fel | los | status)' % cmd)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
