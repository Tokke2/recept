#!/usr/bin/env python3
# ============================================================
# tests/test_maskinkopplaren_2026-12-27.py
# – ÄGARENS ORDER 2026-12-27: "robot som granskar alla program på
#   alla maskiner och lägger in dom på passande recept, fast man
#   ska ändå i kockläget välja vilken maskin man har"
# · maskin-kopplare.py: granskar ALLA program på ALLA maskiner
#   (json/maskiner/) mot receptens RÄTTSNAMN (titel + meta namn –
#   ALDRIG taggar/beskrivning/brödtext = ingen råvaru-brus)
# · skydden: anvands_ej (SPEC 225), rengöringsprogram, näringsord
#   (protein/kcal …), glass-/drink-maskiner bara i glass-kategorier
# · skriver recept:maskinalt (robotägd meta, regenererad varje körning,
#   idempotent) – ägarens recept:maskiner RÖRS ALDRIG
# · kockläget (recept.js): MK_META läser maskinalt som ALTERNATIV i
#   🔧 STEG 1 (jsdom: ≥ 4 .cmMsk-knappar på sockerkakan)
# · programvakten (steg16) bevakar även maskinalt-metan
# · sw → v315
# Kör: python3 tests/test_maskinkopplaren_2026-12-27.py
# ============================================================
import re
import subprocess
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_maskinkopplaren_2026-12-27.py')

# ---------- roboten ----------
mr = open('.github/workflows/maskin-kopplare.py', encoding='utf-8').read()
krav('robot: granskar alla maskiner (json/maskiner/)', 'json' in mr and "MASKINDIR" in mr and "glob" in mr)
krav('robot: matchar bara RÄTTSNAMNET (titel + meta namn – ingen taggar/beskrivning/brödtext)',
     "delar = [tit.group(1) if tit else '', _meta(s, 'namn')]" in mr)
krav('robot: anvands_ej spärrat (SPEC 225)', 'anvands_ej' in mr)
krav('robot: rengöringsprogram räknas aldrig', 'RENG_RE' in mr)
krav('robot: näringsord räknar aldrig (protein/kcal …)',
     'EJ_PROG_ORD' in mr and "'protein'" in mr)
krav('robot: glass-/drink-guard mot recept:kategori',
     'GLASS_TYPER' in mr and 'GLASS_KAT' in mr and 'kat not in GLASS_KAT' in mr)
krav('robot: HELA ORD + sammansättning (≥ 4 bokstäver, "ost" ≠ "frost")',
     'def _hela_ord' in mr and 'def _ord_slut' in mr and "len(ord_) < 4" in mr)
krav('robot: markering "(programförslag, ej provlagat)" (ärlighet)',
     'NOT_MARK' in mr and '(programförslag, ej provlagat)' in mr)
krav('robot: max 4 förslag per recept', 'MAX_ALT = 4' in mr)

# ---------- ägarens data orörd ----------
r = subprocess.run(['python3', '.github/workflows/maskin-kopplare.py'],
                   capture_output=True, text=True, timeout=120)
krav('robotkörning ok', r.returncode == 0, r.stderr[-200:])
krav('idempotent: andra körningen = 0 uppdaterade', '0 recept uppdaterade' in r.stdout,
     r.stdout.strip().splitlines()[-1] if r.stdout else '')
kak = open('recept/bakning/proteinsockerkaka.html', encoding='utf-8').read()
m_alt = re.search(r'<meta name="recept:maskinalt" content="([^"]*)"', kak)
krav('sockerkakan har maskinalt-meta med Kaka (Cake)-förslag',
     bool(m_alt) and 'Midea' in m_alt.group(1) and 'Kaka (Cake)' in m_alt.group(1))
krav('robotmeta är märkt (ej provlagat)', bool(m_alt) and '(programförslag, ej provlagat)' in m_alt.group(1))
krav('ägarens recept:maskiner oförändrad av roboten (ingen maskinalt-blandning)',
     'Alternativ:' not in (m_alt.group(1) if m_alt else ''))

# diff-kontroll: roboten skriver ALDRIG recept:maskiner-raden
diff = subprocess.run(['git', 'diff', '--unified=0', '--', 'recept/bakning/proteinsockerkaka.html'],
                      capture_output=True, text=True, timeout=60).stdout
krav('git-diff rör inte recept:maskiner-raden',
     not any(('+<' in l or '-<' in l) and 'recept:maskiner"' in l for l in diff.splitlines()),
     diff[:200])

# ---------- kockläget: förslagen i STEG 1 ----------
rj = open('assets/recept.js', encoding='utf-8').read()
krav('kockläget: MK_META läser recept:maskinalt som alternativa maskiner',
     'recept:maskinalt' in rj and 'mAlt.split(' in rj and 'alt.push({ namn: namn, info: info });' in rj)
krav('kockläget: dedupe mot prim + ägarens alt',
     'prim.some(function (p) { return p.namn === namn; }) ||' in rj)
krav('kockläget: valet görs fortfarande i kockläget (🔧 STEG 1-kommentar kvar)',
     '🔧 STEG 1:' in rj)
krav('kockläget: robotförslag kopplas manuellt och ersätter inte instruktionerna',
     'Alternativförslag har ingen säker stegkoppling och kopplas manuellt' in rj
     and 'recepttexten ändras inte automatiskt' in rj)


# ---------- programvakten bevakar maskinalt ----------
sj = open('.github/workflows/sjalvlakning.py', encoding='utf-8').read()
krav('steg16 programvakten bevakar även recept:maskinalt (SPEC 225-försvar i djupet)',
     'recept:maskinalt' in sj and 'mm2' in sj)

# ---------- yml ----------
yml = open('.github/workflows/maskin-kopplare.yml', encoding='utf-8').read()
krav('yml: körs på push + nattligt + manuellt', 'push' in yml and 'cron' in yml and 'workflow_dispatch' in yml)
krav('yml: committar bara recept/ (robotens domän)', 'git add recept/' in yml)

# ---------- jsdom-beteende (node): knappar i STEG 1 ----------
if not __import__('os').path.exists('.jsdomtest/node_modules/jsdom'):
    subprocess.run(['npm', 'install', '--silent', '--no-fund', '--no-audit'],
                   cwd='.jsdomtest', check=False)
rn = subprocess.run(['node', '.jsdomtest/test_kock_beteende.js'],
                    capture_output=True, text=True, timeout=120)
print(rn.stdout.strip())
krav('jsdom: kockläget öppnar + STEG 1 visar robotens alternativ', rn.returncode == 0,
     (rn.stderr or rn.stdout)[-300:])

# ---------- sw ----------
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v315)', bool(re.search(r'maskinkok-v(315|31[6-9]|3[2-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_maskinkopplaren_2026-12-27.py' % FEL)
    sys.exit(1)
print('✅ test_maskinkopplaren_2026-12-27.py – Maskinkopplaren komplett (robot + kockläget + vakt)')
