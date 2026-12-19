# ============================================================
# PLATS: /.github/workflows/backuprobot.py
# 🗄️ BACKUPROBOTEN (ägarens order 2026-12-15, förslag 11 –
# "fyllas på, ej göra nya"): nattlig robot som fyller PÅ en ENASTÅENDE
# rullande backupmapp (backup/databas/) med alla JSON-databaser.
# · FILLS PÅ = filerna skrivs över med aktuell version varje körning
#   (samma vägar alltid) – INGA nya daterade arkiv skapas, mappen
#   växer aldrig: gamla filer som försvunnit ur json/ raderas ur
#   backupen så den alltid SPEGLAR json/.
# · MANIFEST.json listar varje fil + sha256 + byte – HELT
#   deterministiskt (ingen tidsstämpel!) → backup-commiten sker
#   BARA när databasernas innehåll faktiskt ändrats.
# · Rör aldrig json/ (läser bara) och inga recept.
# Körs av backuprobot.yml (nattligt + vid push + manuellt).
# ============================================================
import glob
import hashlib
import json
import os
import shutil

MAL = 'backup/databas/'            # EN rullande mapp – fylls på, aldrig nya
KALLA = 'json/'


def _sha256(vag):
    h = hashlib.sha256()
    with open(vag, 'rb') as fp:
        for block in iter(lambda: fp.read(65536), b''):
            h.update(block)
    return h.hexdigest()


def fyll_pa():
    """Speglar json/ → backup/databas/ (fyller på befintliga vägar)."""
    os.makedirs(MAL, exist_ok=True)
    kallor = sorted(glob.glob(KALLA + '*.json', recursive=True)
                    + glob.glob(KALLA + '*/*.json', recursive=True))
    filer = []
    for kalla_vag in kallor:
        rel = os.path.relpath(kalla_vag, KALLA)          # t.ex. 'maskiner/x.json'
        mal_vag = os.path.join(MAL, rel)
        os.makedirs(os.path.dirname(mal_vag) or '.', exist_ok=True)
        shutil.copyfile(kalla_vag, mal_vag)
        filer.append({'fil': rel,
                      'sha256': _sha256(kalla_vag),
                      'byte': os.path.getsize(kalla_vag)})
    # 🧹 spegel: backup-filer som inte längre finns i json/ raderas
    borta = 0
    for rot_dir, _dirs, namn in os.walk(MAL):
        for n in namn:
            if n == 'MANIFEST.json':
                continue
            vag = os.path.join(rot_dir, n)
            rel = os.path.relpath(vag, MAL)
            if not os.path.exists(os.path.join(KALLA, rel)):
                os.remove(vag)
                borta += 1
    # MANIFEST.json – deterministisk (fil + sha256 + byte, ALDRIG tid)
    manifest = {
        '_plats': '/backup/databas/MANIFEST.json (BACKUPROBOTEN – rullande '
                  'backup av json/, fylls på: samma vägar skrivs över, '
                  'inga nya daterade arkiv)',
        'kalla': 'json/',
        'antal': len(filer),
        'totalt_byte': sum(f['byte'] for f in filer),
        'filer': filer,
    }
    with open(os.path.join(MAL, 'MANIFEST.json'), 'w', encoding='utf-8') as fp:
        json.dump(manifest, fp, ensure_ascii=False, indent=1, sort_keys=True)
    print('🗄️ Backuproboten: %d databaser fyllda på i %s · %d gamla raderade · %.1f kB'
          % (len(filer), MAL, borta, manifest['totalt_byte'] / 1024))
    return len(filer)


if __name__ == '__main__':
    fyll_pa()
