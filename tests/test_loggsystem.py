#!/usr/bin/env python3
# ============================================================
# tests/test_loggsystem.py – 📔 den avancerade dagliga loggroten
# 1) struktur: exakt 3 dagens-filer + samlad fel-logg LIGGA
#    DIREKT i loggar/ – arkivet ligger i undermappen arkiv/
# 2) rotation: gårdagens filer → arkiv/<dag>/, arkivet behålls
#    7 dagar – äldre arkivdagar raderas helt
# 3) samlad fel-logg: post rensas automatiskt vid Status
#    ÅTGÄRDAD samt auto-åtgärda när Kontroll-kommandot passerar
# Kör: python3 tests/test_loggsystem.py
# ============================================================
import importlib.util
import os
import py_compile
import re
import shutil
import sys
import tempfile
from datetime import datetime, timedelta, timezone

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_loggsystem.py')

spec = importlib.util.spec_from_file_location(
    'loggrobot', '.github/workflows/loggrobot.py')
lr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lr)

DAGENS = {'dagens-logg.md', 'fel-logg.md', 'robotar-logg.md', 'samlad-fel-logg.md'}
NU = datetime.now(timezone.utc)


def ny_temp():
    return tempfile.mkdtemp(prefix='loggtest-')


# ── 1) första körningen skapar exakt rätt struktur ──────────
rot = ny_temp()
lr.kör(rot, källa='test')
filer = set(os.listdir(os.path.join(rot, 'loggar'))) - {'arkiv'}
krav('loggar/ skapas vid första körningen', os.path.isdir(os.path.join(rot, 'loggar')))
krav('roten innehåller exakt 3 dagens-filer + samlad fel-logg', filer == DAGENS,
     str(filer - DAGENS) + str(DAGENS - filer))
krav('arkiv/ ligger i undermapp', os.path.isdir(os.path.join(rot, 'loggar', 'arkiv')))
idag = NU.strftime('%Y-%m-%d')
krav('alla 3 dagens-filer har LOGGDAG = idag',
     all(lr._loggdag(rot, n) == idag for n in ('dagens-logg.md', 'fel-logg.md', 'robotar-logg.md')))

# ── 2) dagsbyte: gårdagens filer roteras till arkiv/<dag>/ ──
rot2 = ny_temp()
igår = (NU - timedelta(days=1)).strftime('%Y-%m-%d')
for n in ('dagens-logg.md', 'fel-logg.md', 'robotar-logg.md'):
    lr.skapa_dagens_fil(rot2, n, dag=igår)
with open(os.path.join(rot2, 'loggar', 'dagens-logg.md'), 'a', encoding='utf-8') as fp:
    fp.write('- 23:59 · testrad som ska följa med till arkivet\n')
lr.rotera(rot2)
arkiv_fil = os.path.join(rot2, 'loggar', 'arkiv', igår, 'dagens-logg.md')
krav('gårdagens dagens-logg ligger i arkiv/%s/' % igår, os.path.exists(arkiv_fil))
krav('innehållet bevaras i arkivkopian',
     os.path.exists(arkiv_fil) and 'testrad som ska följa med' in open(arkiv_fil, encoding='utf-8').read())
krav('dagens-filerna återskapas med ny LOGGDAG',
     all(lr._loggdag(rot2, n) == idag for n in ('dagens-logg.md', 'fel-logg.md', 'robotar-logg.md')))
krav('samlad fel-logg arkiveras ALDRIG – ligger kvar i roten',
     os.path.exists(os.path.join(rot2, 'loggar', 'samlad-fel-logg.md')))

# ── 3) arkivrensning: behåll 7 dagar, radera äldre ──────────
gamla = (NU - timedelta(days=8)).strftime('%Y-%m-%d')
gammel = (NU - timedelta(days=7)).strftime('%Y-%m-%d')
os.makedirs(os.path.join(rot2, 'loggar', 'arkiv', gamla), exist_ok=True)
open(os.path.join(rot2, 'loggar', 'arkiv', gamla, 'dagens-logg.md'), 'w').close()
os.makedirs(os.path.join(rot2, 'loggar', 'arkiv', gammel), exist_ok=True)
open(os.path.join(rot2, 'loggar', 'arkiv', gammel, 'fel-logg.md'), 'w').close()
lr.rotera(rot2)
krav('arkivdag 8 dagar gammal är raderad',
     not os.path.exists(os.path.join(rot2, 'loggar', 'arkiv', gamla)))
krav('arkivdag 7 dagar gammal finns kvar',
     os.path.exists(os.path.join(rot2, 'loggar', 'arkiv', gammel)))

# ── 4) fel: registrering, numrering, samlad logg ────────────
rot3 = ny_temp()
id1 = lr.nytt_fel(rot3, 'bildvakt', 'bild foo.jpg är 480 KB')
id2 = lr.nytt_fel(rot3, 'test', 'andra felet')
krav('fel-ID auto-numreras (%s → 002)' % id1, id2.endswith('-002'), id2)
samlad = open(os.path.join(rot3, 'loggar', 'samlad-fel-logg.md'), encoding='utf-8').read()
krav('nya fel landar i samlad fel-logg', id1 in samlad and id2 in samlad)
fellog = open(os.path.join(rot3, 'loggar', 'fel-logg.md'), encoding='utf-8').read()
krav('nya fel landar också i dagens fel-logg', id1 in fellog and id2 in fellog)

# ── 5) samlad fel-logg rensar automatiskt åtgärdade fel ─────
rot4 = ny_temp()
a = lr.nytt_fel(rot4, 'test', 'kontroll som passerar', 'true')
b = lr.nytt_fel(rot4, 'test', 'kontroll som failar', 'false')
c = lr.nytt_fel(rot4, 'test', 'markeras åtgärdat för hand')
krav('Kontroll-kommandon sparas i posten',
     '`true`' in open(os.path.join(rot4, 'loggar', 'samlad-fel-logg.md'), encoding='utf-8').read())
lr.markera_atgard(rot4, c, 'fixad av test')
rensade = dict(lr.synka_samlad(rot4))
krav('AUTO-åtgärd: passerande kontroll rensar posten', a in rensade)
krav('Status ÅTGÄRDAD rensar posten', c in rensade)
krav('EJ åtgärdat fel stannar kvar',
     b in open(os.path.join(rot4, 'loggar', 'samlad-fel-logg.md'), encoding='utf-8').read())
krav('failande kontroll raderar inte posten', b not in rensade)
daglog = open(os.path.join(rot4, 'loggar', 'dagens-logg.md'), encoding='utf-8').read()
krav('rensningsanteckningar hamnar i dagens-logg',
     '%s' % a in daglog and '%s' % c in daglog and 'rensad ur samlad fel-logg' in daglog)

# ── 6) roboten + workflow-filen är hela ─────────────────────
try:
    py_compile.compile('.github/workflows/loggrobot.py', doraise=True)
    yml = open('.github/workflows/loggrobot.yml', encoding='utf-8').read()
    krav('loggrobot.py kompilerar', True)
    krav('loggrobot.yml kör scriptet och committar loggar/',
         'loggrobot.py kör' in yml and 'git add loggar/' in yml)
    krav('yml har nattlig cron + push-trigger',
         "cron: '5 0 * * *'" in yml and 'push:' in yml)
except Exception as e:
    krav('loggrobot.py + loggrobot.yml hela', False, str(e))

# ── 🔗 LÄNKVAKTEN (förslag 6, 2026-12-15): nattlig döda-länkar-robot ──
print()
print('🔗 Länkvakten:')
lank = open('.github/workflows/lankvakt.py', encoding='utf-8').read()
lank_yml = open('.github/workflows/lankvakt.yml', encoding='utf-8').read()
try:
    py_compile.compile('.github/workflows/lankvakt.py', doraise=True)
    krav('lankvakt.py kompilerar', True)
except Exception as e:
    krav('lankvakt.py kompilerar', False, str(e))
krav('länkvakten registrerar fel via loggrobotens nytt_fel',
     'import loggrobot' in lank and 'loggrobot.nytt_fel' in lank)
krav('varje fel har kontroll-kommando (auto-åtgärdas när testet passerar)',
     "python3 tests/test_doda_sidor.py" in lank)
krav('dedup: samma döda länk registreras aldrig två gånger',
     'befintliga_fel' in lank)
krav('max 20 nyregistreringar per körning (flödar aldrig över)',
     'MAX_NYTT_PER_KORNING = 20' in lank)
krav('JS-mallar hoppas (utan_script – inga falska positiva)',
     'utan_script' in lank)
krav('roboten rör aldrig recept/sidor (rapporterar bara)',
     'git mv' not in lank and 'os.remove' not in lank and 'shutil.move' not in lank
     and 'write(' not in lank.split('if __name__')[0])
krav('lankvakt.yml: nattlig cron + push + dispatch',
     "cron: '25 4 * * *'" in lank_yml and 'push:' in lank_yml and 'workflow_dispatch:' in lank_yml)
krav('lankvakt.yml committar loggar som "Länkvakten"',
     'git add loggar/' in lank_yml and 'Länkvakten' in lank_yml)

for r in (rot, rot2, rot3, rot4):
    shutil.rmtree(r, ignore_errors=True)

print()
if FEL:
    print('❌ %d fel i test_loggsystem.py' % FEL)
    sys.exit(1)
print('✅ test_loggsystem.py – dagliga loggar, 7-dagars arkiv & samlad fel-logg')
