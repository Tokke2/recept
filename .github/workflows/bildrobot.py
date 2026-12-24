# ============================================================
# PLATS: /.github/workflows/bildrobot.py
# 📥 BILDROBOTEN (ägarens order 2026-12-23: "ladda upp bilder som
#    tolkas och anpassas, även kunna lägga till från länkar"):
#    läser json/bild-lankar.txt (rad = <bild-url> <receptsökväg>)
#    och hämtar bilderna som webbläsaren inte fick hämta (CORS).
#    Bilderna TOLKAS och ANPASSAS: roteras rätt (EXIF), beskärs
#    till omslagsformatet 1280×698, komprimeras som JPEG q82 –
#    samma standard som receptens huvudbilder.
#    · mål recept/<kat>/<fil>.html → images/recept/<namn>.jpg (omslag)
#    Klara rader tas ur kön; misslyckade ligger kvar (provas igen).
# Körs av bild-lankar.yml (push till kön + manuellt). Kräver pillow.
# ============================================================
import io
import os
import re
import urllib.request

from PIL import Image, ImageOps

LANKFIL = 'json/bild-lankar.txt'
OMSLAG = (1280, 698)
KVALITE = 82
MAX_PER_KORNING = 10


def hamta(url):
    """Bild-URL → PIL-bild (roterad enligt EXIF) eller None."""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=30).read()
        im = Image.open(io.BytesIO(data))
        try:
            from PIL import ImageOps as _IO
            im = _IO.exif_transpose(im)
        except Exception:
            pass
        return im
    except Exception as e:
        print('  ✗ %s: %s' % (url, e))
        return None


def anpassa_omslag(im, mal):
    """Tolka & anpassa till receptets omslagsformat → sökväg."""
    bas = os.path.splitext(os.path.basename(mal))[0]
    mal_vag = 'images/recept/%s.jpg' % bas
    im = im.convert('RGB')
    ut = ImageOps.fit(im, OMSLAG, Image.LANCZOS)
    os.makedirs('images/recept', exist_ok=True)
    ut.save(mal_vag, 'JPEG', quality=KVALITE, optimize=True, progressive=True)
    return mal_vag


def main():
    if not os.path.exists(LANKFIL):
        print('Ingen köfil – inget att göra.')
        return
    rader = [r.strip() for r in open(LANKFIL, encoding='utf-8').read().splitlines()]
    uppgifter = []
    for r in rader:
        if not r or r.startswith('#'):
            continue
        delar = r.split()
        if len(delar) >= 2 and delar[0].lower().startswith('http'):
            uppgifter.append((delar[0], delar[1]))
    if not uppgifter:
        print('Kön tom.')
        return
    print('📥 Bildroboten: %d uppgift(er) i kön (max %d per körning)' % (len(uppgifter), MAX_PER_KORNING))
    kvar = []
    klara = 0
    for url, mal in uppgifter[:MAX_PER_KORNING]:
        im = hamta(url)
        if im is None:
            kvar.append(url + ' ' + mal)
            continue
        try:
            vag = anpassa_omslag(im, mal)
            kb = os.path.getsize(vag) // 1024
            print('  ✓ %s → %s (%d kB)' % (url, vag, kb))
            klara += 1
        except Exception as e:
            print('  ✗ anpassning misslyckades: %s' % e)
            kvar.append(url + ' ' + mal)
    kvar += [u + ' ' + m for u, m in uppgifter[MAX_PER_KORNING:]]
    with open(LANKFIL, 'w', encoding='utf-8') as f:
        f.write('# bild-lankar: url + receptsokvag (bildroboten hamtar & anpassar)\n')
        if kvar:
            f.write('\n'.join(kvar) + '\n')
    print('📥 Klara: %d · kvar i kön: %d' % (klara, len(kvar)))


if __name__ == '__main__':
    main()
