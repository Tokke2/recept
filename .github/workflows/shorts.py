# ============================================================
# PLATS: /.github/workflows/shorts.py
# 🎬 SHORTS-ROBOTEN (SPEC 309, ägarorder 2026-11-29): bygger
# korta vertikala videor (1080x1920, ~15 s, ljudlösa) av ägarens
# egna recept - 3 textkort + receptbilden, ffmpeg sätter ihop.
# · Max 2 nya per körning, hoppar recept som redan har en short.
# · Publicerar ALDRIG själv (ägarregel 260/262) - utkasten listas
#   i adminpanelens some-flik där ägaren själv skickar till
#   TikTok/YouTube Shorts/Facebook Reels via sina webhooks.
# · Endast ägarens eget innehåll (regel 256): recepttitel,
#   beskrivning och receptbilden ur repot.
# · Körs: schemalagt måndagar + på knapp i adminpanelen
#   (workflow_dispatch).
# ============================================================
import json
import os
import re
import subprocess
import sys
import textwrap
from datetime import date

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BG = (20, 24, 29)
GULD = (241, 196, 15)
LJUS = (238, 232, 220)
GRA = (169, 179, 181)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT2 = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BAS = 'https://tokke2.github.io/recept/'


def rensa(t):
    """DejaVu saknar emojis - tecken >= 0x2500 tas bort (ogbilder-läxan)."""
    return re.sub(r'[\u2500-\U0010FFFF]', '', str(t or '')).strip()


def font(st, fet=True):
    try:
        return ImageFont.truetype(FONT if fet else FONT2, st)
    except Exception:
        return ImageFont.load_default()


def textblock(dr, text, y, st, farg, fet=True, bredd=24, mitt=True):
    for rad in textwrap.wrap(rensa(text), width=bredd)[:6]:
        f = font(st, fet)
        tb = dr.textbbox((0, 0), rad, font=f)
        x = (W - (tb[2] - tb[0])) // 2 if mitt else 70
        dr.text((x, y), rad, font=f, fill=farg)
        y += int(st * 1.25)
    return y


def kort1(namn, bildvag, ut):
    im = Image.new('RGB', (W, H), BG)
    dr = ImageDraw.Draw(im)
    y = 140
    y = textblock(dr, 'MITT MASKINKOK', y, 44, GULD, bredd=30)
    y += 30
    y = textblock(dr, namn, y, 88, LJUS, bredd=18)
    if bildvag and os.path.exists(bildvag):
        try:
            b = Image.open(bildvag).convert('RGB')
            mal_b, mal_h = 960, 1000
            skala = max(mal_b / b.width, mal_h / b.height)
            b = b.resize((int(b.width * skala), int(b.height * skala)))
            b = b.crop(((b.width - mal_b) // 2, (b.height - mal_h) // 2,
                        (b.width - mal_b) // 2 + mal_b, (b.height - mal_h) // 2 + mal_h))
            im.paste(b, ((W - mal_b) // 2, max(y + 40, 560)))
        except Exception as e:
            print('  bildfel (kor vidare med textkort):', e)
    im.save(ut)


def kort2(besk, maskiner, ut):
    im = Image.new('RGB', (W, H), BG)
    dr = ImageDraw.Draw(im)
    y = 300
    y = textblock(dr, 'Maskinerna gor jobbet', y, 72, GULD, bredd=20)
    y += 60
    y = textblock(dr, besk, y, 52, LJUS, fet=False, bredd=32)
    y += 80
    for m in maskiner[:3]:
        y = textblock(dr, '- ' + m, y, 44, GRA, fet=False, bredd=36)
        y += 14
    im.save(ut)


def kort3(ut):
    im = Image.new('RGB', (W, H), BG)
    dr = ImageDraw.Draw(im)
    y = 700
    y = textblock(dr, 'Hela receptet GRATIS', y, 76, GULD, bredd=18)
    y += 60
    textblock(dr, 'tokke2.github.io/recept', y, 56, LJUS, bredd=26)
    im.save(ut)


def bygg(fil, bara_bilder=False, utmapp='/tmp/short'):
    base = fil.split('/')[-1].replace('.html', '')
    html = open('recept/' + fil, encoding='utf-8').read()
    namn = re.sub(r'<[^>]+>', '', (re.search(r'<h1>(.*?)</h1>', html, re.S) or [None, base])[1])
    besk = (re.search(r'name="recept:beskrivning" content="([^"]*)"', html) or [None, ''])[1]
    mask_raw = (re.search(r'name="recept:maskiner" content="([^"]*)"', html) or [None, ''])[1]
    maskiner, sedda = [], set()
    for del_ in mask_raw.split('|'):
        m = del_.split(':', 1)[-1].split('&#183;')[0].split('\u00b7')[0].strip()
        if m and m.lower() not in sedda:
            sedda.add(m.lower())
            maskiner.append(m)
    os.makedirs(utmapp, exist_ok=True)
    kort1(namn, 'images/recept/' + base + '.jpg', utmapp + '/f1.png')
    kort2(besk, maskiner, utmapp + '/f2.png')
    kort3(utmapp + '/f3.png')
    if bara_bilder:
        return {'namn': namn, 'frames': 3}
    konkat = utmapp + '/konkat.txt'
    with open(konkat, 'w') as f:
        f.write("file 'f1.png'\nduration 5\nfile 'f2.png'\nduration 5\nfile 'f3.png'\nduration 5\nfile 'f3.png'\n")
    mal = 'some/shorts/' + base + '.mp4'
    os.makedirs('some/shorts', exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', konkat,
                    '-vf', 'format=yuv420p', '-r', '30', '-c:v', 'libx264',
                    '-preset', 'veryfast', '-movflags', '+faststart', mal],
                   check=True, capture_output=True)
    return {'fil': mal, 'recept': fil, 'titel': rensa(namn), 'datum': str(date.today()), 'status': 'utkast'}


def main():
    idx = json.load(open('json/recept-index.json', encoding='utf-8')).get('recept', [])
    try:
        sj = json.load(open('json/shorts.json', encoding='utf-8'))
    except Exception:
        sj = {'skapade': []}
    har = {p.get('recept') for p in sj.get('skapade', [])}
    nya = 0
    for r in idx:
        if nya >= 2:
            break
        fil = r.get('fil', '')
        if not fil or fil in har or not os.path.exists('recept/' + fil):
            continue
        if os.path.exists('some/shorts/' + fil.split('/')[-1].replace('.html', '') + '.mp4'):
            continue
        try:
            post = bygg(fil)
            sj.setdefault('skapade', []).insert(0, post)
            nya += 1
            print('Short byggd:', post['fil'])
        except subprocess.CalledProcessError as e:
            print('ffmpeg-fel for %s: %s' % (fil, (e.stderr or b'')[-300:]))
        except Exception as e:
            print('Hoppar %s: %s' % (fil, e))
    if nya:
        with open('json/shorts.json', 'w', encoding='utf-8') as f:
            json.dump(sj, f, ensure_ascii=False, indent=1)
        print('%d nya shorts - shorts.json uppdaterad. Admin publicerar sjalv via panelen.' % nya)
    else:
        print('Inga nya shorts denna korning.')


if __name__ == '__main__':
    if '--bara-bilder' in sys.argv:
        idx = json.load(open('json/recept-index.json', encoding='utf-8')).get('recept', [])
        print(bygg(idx[0]['fil'], bara_bilder=True))
    else:
        main()
