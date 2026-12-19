# ============================================================
# tests/test_backuprobot.py – 🗄️ Backuproboten (förslag 11,
# ägarens order 2026-12-15: "fyllas på, ej göra nya")
# · EN rullande mapp (backup/databas/) fylls på – inga nya
#   daterade arkiv skapas någonsin
# · MANIFEST.json med sha256 – deterministisk → commit bara vid ändring
# · speglar json/ rekursivt + raderar gamla
# Kör: python3 tests/test_backuprobot.py
# ============================================================
import glob
import hashlib
import json
import os
import py_compile
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_backuprobot.py')

robot = open('.github/workflows/backuprobot.py', encoding='utf-8').read()
yml = open('.github/workflows/backuprobot.yml', encoding='utf-8').read()

# ── roboten ──
try:
    py_compile.compile('.github/workflows/backuprobot.py', doraise=True)
    krav('backuprobot.py kompilerar', True)
except Exception as e:
    krav('backuprobot.py kompilerar', False, str(e))

krav('EN rullande mapp: backup/databas/ (fylls på, aldrig nya)',
     "MAL = 'backup/databas/'" in robot)
krav('FILLS PÅ: shutil.copyfile över skriver samma vägar',
     'shutil.copyfile' in robot and 'os.makedirs(os.path.dirname(mal_vag)' in robot)
krav('INGA nya daterade arkiv (ingen strftime/datum-mapp i roboten)',
     'strftime' not in robot and 'date.today' not in robot)
krav('speglar json/ rekursivt (även undermappar som maskiner/)',
     "glob.glob(KALLA + '*/*.json', recursive=True)" in robot)
krav('spegel-städning: backup-filer utan källa raderas (mappen växer aldrig)',
     'os.remove(vag)' in robot)
krav('MANIFEST.json är deterministisk: sha256 + byte, ALDRIG tidsstämpel',
     'sha256' in robot and "'totalt_byte'" in robot and 'timestamp' not in robot.lower()
     and 'now(' not in robot)
krav('roboten läser bara json/ – rör aldrig recept',
     'recept/' not in robot.replace("'/backup/databas/'", '') or 'recept' not in robot)
krav('roboten skriver aldrig i json/ (läser bara)',
     robot.count('json.dump') == 1)     # bara MANIFEST.json

# ── yml ──
krav('backuprobot.yml: nattlig cron + push + dispatch',
     "cron: '45 3 * * *'" in yml and 'push:' in yml and 'workflow_dispatch:' in yml)
krav('committar som "Backuproboten" (git add backup/)',
     'Backuproboten' in yml and 'git add backup/' in yml)
krav('commit bara när innehåll ändrats (git diff --cached --quiet)',
     'git diff --cached --quiet' in yml)

# ── datan (live) ──
KALLA = sorted(glob.glob('json/**/*.json', recursive=True))
MAL_FILER = sorted(glob.glob('backup/databas/**/*.json', recursive=True))
krav('backup/databas/ finns med MANIFEST.json',
     os.path.exists('backup/databas/MANIFEST.json'))
man = json.load(open('backup/databas/MANIFEST.json', encoding='utf-8'))
man_filer = sorted(f['fil'] for f in man['filer'])
kalla_rel = sorted(os.path.relpath(f, 'json/') for f in KALLA
                   if os.path.basename(f) != 'MANIFEST.json')
krav('MANIFEST täcker ALLA %d json-filer' % len(kalla_rel),
     man_filer == kalla_rel)
krav('manifests sha256 stämmer mot källorna',
     all(f['sha256'] == hashlib.sha256(open('json/' + f['fil'], 'rb').read()).hexdigest()
         for f in man['filer']))
kopian = open('backup/databas/recept-index.json', 'rb').read()
kallan = open('json/recept-index.json', 'rb').read()
krav('recept-index-backup är byte-identisk med källan',
     hashlib.sha256(kopian).hexdigest() == hashlib.sha256(kallan).hexdigest())
krav('inga daterade undermappar i backup/databas (inga nya arkiv)',
     not [d for d in glob.glob('backup/databas/*') if os.path.isdir(d)
          and len(os.path.basename(d)) == 10 and os.path.basename(d)[4] == '-'])

print()
if FEL:
    print('❌ %d fel i test_backuprobot.py' % FEL)
    sys.exit(1)
print('✅ test_backuprobot.py – rullande backup fylls på, aldrig nya arkiv')
