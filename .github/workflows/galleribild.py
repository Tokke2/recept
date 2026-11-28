# ============================================================
# PLATS: /.github/workflows/galleribild.py
# 🗜️🕵️ GALLERIBILDROBOTEN (SPEC 284 + 286):
#  · EXIF-TVÄTTEN: alla jpg/png i images/galleri/ sparas om UTAN
#    metadata (GPS-position, kameramodell m.m. – integritet).
#  · MINIATYRERNA: mini/<filnamn>.webp (max 480 px, q70) för
#    snabbt galleri; galleri.html faller tillbaka till originalet
#    om miniatyren saknas. Original raderas ALDRIG.
# Körs av galleri-webp.yml (push till images/galleri/ + nattligt).
# ============================================================
import glob, os
from PIL import Image

KATALOG = 'images/galleri'
andrat = []

for f in sorted(glob.glob(KATALOG + '/*')):
    if not os.path.isfile(f) or os.path.basename(f).startswith('.'):
        continue
    ext = f.lower().rsplit('.', 1)[-1]
    if ext not in ('jpg', 'jpeg', 'png', 'webp'):
        continue
    try:
        im = Image.open(f)
        im.load()
    except Exception as e:
        print('hoppar trasig fil: %s (%s)' % (f, e))
        continue
    # --- EXIF-tvatt (jpg/webp har exif; png har textchunkar) ---
    try:
        har_exif = bool(im.getexif()) or bool(getattr(im, 'text', {}))
    except Exception:
        har_exif = False
    if har_exif:
        ren = Image.new(im.mode, im.size)
        ren.putdata(list(im.getdata()))
        if ext in ('jpg', 'jpeg'):
            ren = ren.convert('RGB')
            ren.save(f, 'JPEG', quality=92, optimize=True)
        elif ext == 'png':
            ren.save(f, 'PNG', optimize=True)
        else:
            ren.save(f, 'WEBP', quality=92)
        andrat.append('tvattad: ' + f)
        im = Image.open(f)
    # --- miniatyr ---
    os.makedirs(KATALOG + '/mini', exist_ok=True)
    mini = KATALOG + '/mini/' + os.path.basename(f) + '.webp'
    if not os.path.exists(mini):
        kopia = im.convert('RGB') if im.mode not in ('RGB', 'RGBA') else im.copy()
        kopia.thumbnail((480, 480))
        kopia.save(mini, 'WEBP', quality=70)
        andrat.append('mini: ' + mini)

for rad in andrat:
    print(rad)
print('klart: %d atgarder' % len(andrat))
