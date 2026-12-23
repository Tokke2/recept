# ============================================================
# PLATS: /.github/workflows/ogbilder.py
# 🖼️ DELNINGSBILDROBOTEN (SPEC 285, förslag 1183): bygger en
# og-bild (1200x630) per recept – emblem + titel + sajtrad – och
# skriver in og:image/twitter:image i receptets <head>. Då får
# some-utkasten (steg 25) snygga kort på Facebook/X/Pinterest.
# · 📸 FOTO-FÖRST (ägarens order 2026-12-15, förslag 13): og-kortet
#   byggs ur receptets RIKTIGA omslagsbild (images/recept/<fil>.jpg),
#   centrum-beskärd till 1200x630 + liten logga i hörnet. Saknas
#   omslagsbilden → titel-kortet som reserv (gamla beteendet).
# · Bild byggs ENDAST om den saknas (ägaren kan ersätta för hand)
# · HTML rörs ENDAST när og:image-taggen saknas ELLER pekar fel
#   (self-heal)
# Körs av og-bilder.yml (nattligt + när recept ändras). Kräver pillow.
# ============================================================
import glob, os, re
from urllib.parse import quote, unquote
from PIL import Image, ImageDraw, ImageFont, ImageOps

BAS = 'https://tokke2.github.io/recept/'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT2 = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def rensa(t):
    t = re.sub(r'\s*\|\s*Mitt Maskink.k\s*$', '', t.strip())
    t = ''.join(ch for ch in t if ord(ch) < 0x2500)   # emoji bort (fonten saknar dem)
    return re.sub(r'\s+', ' ', t).strip(' -–·')

def radbryt(d, text, font, maxb):
    ord_, rader, rad = text.split(), [], ''
    for o in ord_:
        prov = (rad + ' ' + o).strip()
        if d.textlength(prov, font=font) <= maxb:
            rad = prov
        else:
            if rad:
                rader.append(rad)
            rad = o
    if rad:
        rader.append(rad)
    return rader

def bygg(titel, ut):
    im = Image.new('RGB', (1200, 630), (246, 243, 238))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1200, 14], fill=(192, 57, 43))
    d.rectangle([0, 616, 1200, 630], fill=(192, 57, 43))
    emblem = Image.open('images/logo-emblem-512.png').convert('RGBA').resize((330, 330))
    im.paste(emblem, (62, 150), emblem)
    x, bredd = 440, 690
    for storlek in (64, 56, 48, 42):
        f = ImageFont.truetype(FONT, storlek)
        rader = radbryt(d, titel, f, bredd)
        if len(rader) <= 4:
            break
    hojd = len(rader) * int(storlek * 1.25)
    y = max(120, (630 - hojd) // 2 - 30)
    for rad in rader:
        d.text((x, y), rad, font=f, fill=(34, 49, 63))
        y += int(storlek * 1.25)
    f2 = ImageFont.truetype(FONT2, 30)
    d.text((x, y + 18), 'MITT MASKINKOK  ·  tokke2.github.io/recept', font=f2, fill=(165, 150, 126))
    os.makedirs(os.path.dirname(ut), exist_ok=True)
    im.save(ut, 'JPEG', quality=82, optimize=True)   # 🗜️ JPG – PNG var 3× tyngre

def foto_kort(foto_vag, ut):
    """📸 FOTO-KORT (förslag 13): receptets riktiga omslagsbild,
    centrum-beskärd till 1200x630 + liten logga i nederhöger hörn."""
    im = Image.open(foto_vag).convert('RGB')
    im = ImageOps.fit(im, (1200, 630), Image.LANCZOS)   # beskär mitten – inget ton
    emblem = Image.open('images/logo-emblem-512.png').convert('RGBA').resize((140, 140))
    im.paste(emblem, (1200 - 140 - 24, 630 - 140 - 24), emblem)
    os.makedirs(os.path.dirname(ut), exist_ok=True)
    im.save(ut, 'JPEG', quality=84, optimize=True)


def _lokalt(url):
    """og:image-URL → lokal filsökväg i repot (None om extern/okänd)."""
    if not url:
        return None
    h = unquote(url)
    if h.startswith(BAS):
        return h[len(BAS):]
    return None


def kor():
    byggda = helade = 0
    for f in sorted(glob.glob('recept/*/*.html')):
        bn = os.path.basename(f)
        if bn.upper().startswith('MALL'):
            continue
        html = open(f, encoding='utf-8', errors='ignore').read()
        if 'STUB - receptet har flyttat' in html[:400]:
            continue
        slug = f.split('/')[1] + '--' + bn[:-5]
        ut = 'images/og/' + slug + '.jpg'
        mt = re.search(r'<title>(.*?)</title>', html, re.S)
        titel = rensa(mt.group(1)) if mt else bn[:-5].replace('-', ' ')
        if not os.path.exists(ut):
            foto = 'images/recept/' + bn[:-5] + '.jpg'
            if os.path.exists(foto):
                foto_kort(foto, ut)          # 📸 foto-först (förslag 13)
            else:
                bygg(titel, ut)              # titel-kort som reserv
            byggda += 1
        url = BAS + 'images/og/' + quote(slug) + '.jpg'
        nu = re.search(r'property="og:image" content="([^"]+)"', html)
        if nu:
            # 🩹 SELF-HEAL (ägarens order 2026-12-15, förslag 7): en
            # og:image-pekare som inte löser sig (receptet flyttat till
            # ny kategori, bilden omdöpt) pekas om på den AKTUELLA
            # og-bilden – som genereras om den själv saknas. Tidigare
            # lämnades gamla pekare trasiga (meta rördes bara när
            # taggen saknades helt).
            lop = _lokalt(nu.group(1))
            if lop and not os.path.exists(lop):
                if not os.path.exists(ut):
                    foto = 'images/recept/' + bn[:-5] + '.jpg'
                    if os.path.exists(foto):
                        foto_kort(foto, ut)
                    else:
                        bygg(titel, ut)
                    byggda += 1
                if nu.group(1) != url:
                    html = html.replace(nu.group(1), url)
                    open(f, 'w', encoding='utf-8').write(html)
                    helade += 1
        elif '</head>' in html:
            taggar = ('<meta property="og:image" content="%s">\n'
                      '<meta property="og:image:width" content="1200">\n'
                      '<meta property="og:image:height" content="630">\n'
                      '<meta name="twitter:card" content="summary_large_image">\n'
                      '<meta name="twitter:image" content="%s">\n') % (url, url)
            open(f, 'w', encoding='utf-8').write(html.replace('</head>', taggar + '</head>', 1))
    print('og-bilder byggda: %d · självläkta pekare: %d' % (byggda, helade))

if __name__ == '__main__':
    kor()
