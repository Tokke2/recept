# ============================================================
# PLATS: /.github/workflows/mockups.py
# 👕 MOCKUPGENERATORN (SPEC 282, förslag 1179): renderar varje
# tryckoriginal i merch/svg/ på en passande produkt (t-shirt,
# mugg eller förkläde) → merch/mockups/<stem>-mockup.png.
# Butiksbilder utan fotograf. Körs av mockups.yml när original
# ändras (och kan köras lokalt). Kräver: cairosvg + pillow.
# ============================================================
import cairosvg, glob, os, re

UT = 'merch/mockups'
# vilket original hör hemma på vilken produkt
PRODUKT = {'01': 'forklade', '02': 'tshirt', '03': 'mugg', '04': 'forklade',
           '05': 'mugg', '06': 'tshirt', '07': 'tshirt', '08': 'forklade',
           '09': 'tshirt', '10': 'mugg'}

BAK = '<rect width="1200" height="1200" fill="#ece5da"/>' \
      '<ellipse cx="600" cy="1060" rx="430" ry="46" fill="#d9d0c2"/>'

def tshirt(design):
    return BAK + '''
<g id="tshirt">
  <path d="M430 250 L540 190 Q600 240 660 190 L770 250 L920 330 L860 500 L770 460 L770 980
           Q600 1030 430 980 L430 460 L340 500 L280 330 Z" fill="#fdfcf8" stroke="#cfc4b2" stroke-width="8"/>
  <path d="M540 190 Q600 240 660 190 Q660 230 600 236 Q540 230 540 190" fill="#e8e0d2"/>
  <path d="M770 460 L860 500 M430 460 L340 500" stroke="#cfc4b2" stroke-width="7" fill="none"/>
</g>''' + design(380, 440, 440)

def mugg(design):
    return BAK + '''
<g id="mugg">
  <path d="M330 360 l480 0 0 420 q0 110 -140 110 l-200 0 q-140 0 -140 -110 z" fill="#ffffff" stroke="#cfc4b2" stroke-width="9"/>
  <path d="M810 420 q140 -12 140 120 q0 132 -148 118" fill="none" stroke="#cfc4b2" stroke-width="30"/>
  <ellipse cx="570" cy="360" rx="240" ry="42" fill="#f1ece2" stroke="#cfc4b2" stroke-width="9"/>
</g>''' + design(400, 430, 340)

def forklade(design):
    return BAK + '''
<g id="forklade">
  <path d="M480 160 q120 -40 240 0 l0 170 q90 20 150 60 l0 540 q-270 90 -540 0 l0 -540 q60 -40 150 -60 z"
        fill="#f6efe2" stroke="#cfc4b2" stroke-width="9"/>
  <path d="M490 175 q-170 70 -200 215 M710 175 q170 70 200 215" fill="none" stroke="#b7a98e" stroke-width="13"/>
  <path d="M480 330 q120 36 240 0" fill="none" stroke="#cfc4b2" stroke-width="7"/>
</g>''' + design(400, 420, 400)

def kor():
    os.makedirs(UT, exist_ok=True)
    for f in sorted(glob.glob('merch/svg/*.svg')):
        stem = os.path.basename(f)[:-4]
        nr = stem[:2]
        rtt = open(f, encoding='utf-8').read()
        inre = re.search(r'(<svg[^>]*>)(.*)</svg>', rtt, re.S)
        vb = re.search(r'viewBox="([^"]+)"', inre.group(1)).group(1)

        def design(x, y, w, _inre=inre, _vb=vb):
            h = w * float(_vb.split()[3]) / float(_vb.split()[2])
            return ('<svg x="%d" y="%d" width="%d" height="%d" viewBox="%s" '
                    'font-family="Georgia, serif">%s</svg>' % (x, y, w, h, _vb, _inre.group(2)))

        produkt = PRODUKT.get(nr, 'tshirt')
        kropp = {'tshirt': tshirt, 'mugg': mugg, 'forklade': forklade}[produkt](design)
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1200">' + kropp + '</svg>'
        ut = '%s/%s-mockup.png' % (UT, stem)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=ut, output_width=1000)
        print('mockup:', ut)

if __name__ == '__main__':
    kor()
