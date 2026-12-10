# ============================================================
# PLATS: /.github/workflows/bildvakt.py
# 🗜️ BILDVAKTEN (ägarens order: "bättre på både dator, mobil och
# padda" – snabba sidor): komprimerar recept-omslag som lagts in
# för stora. Idempotent – rör bara filer där omkodning sparar
# ≥15 % och nere under taket. Tvättar EXIF samtidigt.
# · images/recept/*.jpg + images/recept-ai/*.jpg  → q78 progressiv
# Körs av bildvakt.yml (push till bildmapparna + nattligt nät).
# Kräver pillow.
# ============================================================
import glob
import os
from PIL import Image

TAK = 240 * 1024          # över såhär: kandidat för komprimering
SPAR_MIN = 0.15           # spara minst 15 % – annars sparas inte om
KVALITE = 78

def kodad_om(p):
    forn = os.path.getsize(p)
    im = Image.open(p)
    try:
        im = im.convert('RGB')
    except OSError:
        return p, forn, forn
    tmp = p + '.tmp.jpg'
    im.save(tmp, 'JPEG', quality=KVALITE, optimize=True, progressive=True)
    b = os.path.getsize(tmp)
    if forn <= TAK or b >= forn * (1 - SPAR_MIN) or b >= forn:
        os.remove(tmp)
        return p, forn, forn
    os.replace(tmp, p)
    return p, forn, b

kor = sorted(glob.glob('images/recept/*.jpg') + glob.glob('images/recept-ai/*.jpg'))
efter = 0
for p in kor:
    _, a, b = kodad_om(p)
    efter += b
    if b < a:
        print('%s: %d → %d byte (%d %% sparad)' % (p, a, b, round(100 * (a - b) / a)))
tot_a = sum(os.path.getsize(p) for p in kor)
print('bilder: %d st · %d → %d byte totalt' % (len(kor), tot_a, efter))
