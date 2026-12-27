#!/usr/bin/env python3
# ============================================================
# PLATS: /.github/workflows/pris-varningar.py
# 💰 PRIS-VARNINGSROBOTEN (förslag 13, ägarens order 2026-12-27)
# ------------------------------------------------------------
# Läser json/prishistorik.json (byggd av självläkningens steg 23
# ur dygnsbackuparna – ändras ALDRIG här) + receptens ingredienstabeller
# och räknar kostnaden per portion vid de två senaste prisbytena
# per råvara. Recept vars kostnad/portion hoppat ≥10 % flaggas i
# json/prisvarningar.json (robotägd) – syns i 🩺 status.html.
# · SAMMA mängd→gram- och matchningslogik som kalkyl.js på sidan
#   (siffrorna stämmer med receptsidornas Live-kalkyl).
# · Råvaror utan två prisposter räknas oförändrade; råvaror som
#   saknar pris helt hoppas över (på BÅDA sidor = rätt kvot).
# · Idempotent: kör igen → 0 ändringar.
# Körs: på varje push + nattligt + manuellt (pris-varningar.yml).
# ============================================================
import glob
import json
from html import unescape
import os
import re
from datetime import date, timedelta

FIL = 'json/prisvarningar.json'
GRANS = 10.0   # procent – flagga recept över denna kostnadsökning
MAX_GRATOR = 10


# ---------- mängd → gram (portad från assets/kalkyl.js toGrams) ----------
UNITS = {'g': 1, 'gram': 1, 'kg': 1000, 'l': 1000, 'liter': 1000,
         'dl': 100, 'cl': 10, 'ml': 1, 'msk': 15, 'tsk': 5, 'krm': 1}


def till_gram(mangd, namn):
    s = str(mangd).lower().replace(',', '.')
    m = re.search(r'([\d.]+)\s*(kg|g|gram|dl|cl|ml|l|liter|msk|tsk|krm|st)\b', s)
    if not m:
        bar = re.match(r'^([\d.]+)\s*$', s.strip())
        if not bar:
            return None
        m = bar
    try:
        n = float(m.group(1))
    except ValueError:
        return None
    u = m.group(2)
    if u == 'st':
        nl = str(namn).lower()
        if re.search('ägg', nl):
            return n * 60            # medelägg utan skal
        if re.search('vitlök', nl):
            return n * 5
        if re.search('kanelstång|kanelstang', nl):
            return n * 3
        if re.search('lök', nl):
            return n * 100
        if re.search('äpple|banan|morot|potatis', nl):
            return n * 130
        return None                  # okänd styckvikt – gissa aldrig
    return n * UNITS[u]


def norm(s):
    return str(s).lower().replace('å', 'a').replace('ä', 'a').replace('ö', 'o')


def matcha_vara(namn, db):
    """Samma poänglogik som kalkyl.js matchAll: exakt 100, prefix 80,
    alla db-ord i receptnamnet 60."""
    n = norm(namn)
    bast, tr = 0, None
    for d_ in db:
        d = norm(d_['namn'])
        po = 0
        for a in d_.get('alias', []) or []:
            if norm(a) == n:
                po = 100
                break
        if not po:
            if d == n:
                po = 100
            elif n.startswith(d) or d.startswith(n):
                po = 80
            else:
                dw = [w for w in d.split() if len(w) > 2]
                hits = sum(1 for w in dw if (' ' + n + ' ').find(' ' + w + ' ') != -1)
                if dw and hits == len(dw):
                    po = 60
        if po > bast:
            bast, tr = po, d_
    return tr if bast >= 60 else None


# ---------- data ----------
db = json.load(open('json/ingredienser.json', encoding='utf-8')).get('ingredienser', [])
historik = json.load(open('json/prishistorik.json', encoding='utf-8')).get('serier', {})

# referensdatum = nyaste datum i serien (aldrig väggklockan)
ref_datum = max((p[0] for sr in historik.values() for p in sr), default='')
ref_d = date.fromisoformat(ref_datum) if ref_datum else date.today()

# råvarornas senaste prisbyte: namn → (datum_förr, pris_förr, datum_nu, pris_nu, procent)
byten = {}
for namn, sr in historik.items():
    if len(sr) < 2:
        continue
    (d0, p0), (d1, p1) = sr[-2], sr[-1]
    if not p0:
        continue
    try:
        if date.fromisoformat(d1) < ref_d - timedelta(days=45):
            continue   # inget färskt prisbyte – ingen "denna vecka"-varning
    except ValueError:
        continue
    byten[namn] = (d0, p0, d1, p1, (p1 - p0) / p0 * 100.0)


# ---------- receptens tabeller ----------
def cell_text(c):
    return unescape(re.sub(r'<[^>]+>', '', c)).strip()


def tabell_rader(html):
    rader = []
    for m in re.finditer(r'<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>', html, re.S):
        n, mangd = cell_text(m.group(1)), cell_text(m.group(2))
        if not n or re.match(r'^(total|summa)', n, re.I):
            continue
        rader.append((n, mangd))
    return rader


def portioner(html):
    m = re.search(r'<meta name="recept:portioner" content="([^"]+)"', html)
    if m:
        p = re.search(r'(\d+)', m.group(1))
        if p:
            return int(p.group(1))
    m = re.search(r'<meta name="recept:beskrivning" content="([^"]+)"', html)
    if m:
        p = re.search(r'(\d+)\s*(?:kompakta\s+|små\s+|stora\s+)?(portioner|port\b|bitar|bullar|bollar|frallor|skivor|kakor|muffins|glas|burkar|bagare|b[äa]gare)', m.group(1), re.I)
        if p:
            return int(p.group(1))
    return None


varningar = []
kollade = 0
for post in json.load(open('json/recept-ingredienser.json', encoding='utf-8')).get('recept', []):
    fil = post.get('fil') or ''
    vag = os.path.join('recept', fil)
    if not os.path.exists(vag):
        continue
    html = open(vag, encoding='utf-8').read()
    port = portioner(html)
    rader = tabell_rader(html)
    if not port or not rader:
        continue
    kollade += 1
    kost_forr = kost_nu = 0.0
    driv = []
    for n, mangd in rader:
        vara = matcha_vara(n, db)
        if not vara:
            continue
        g = till_gram(mangd, n)
        if not g:
            continue
        sr = historik.get(vara['namn']) or []
        priser = [p for _, p in sr] or ([vara['pris_kr_per_kg']] if isinstance(vara.get('pris_kr_per_kg'), (int, float)) else [])
        if not priser or priser[-1] is None:
            continue
        kost_nu += g * priser[-1] / 1000.0
        kost_forr += g * (priser[-2] if len(priser) > 1 else priser[-1]) / 1000.0
        byt = byten.get(vara['namn'])
        if byt and byt[4] >= GRANS:
            driv.append({'namn': vara['namn'], 'procent': round(byt[4], 1)})
    if kost_forr <= 0:
        continue
    procent = (kost_nu - kost_forr) / kost_forr * 100.0
    if procent >= GRANS:
        varningar.append({
            'fil': fil,
            'namn': post.get('namn') or fil,
            'forr': round(kost_forr / port, 2),
            'nu': round(kost_nu / port, 2),
            'procent': round(procent, 1),
            'drive': sorted(driv, key=lambda d_: -d_['procent'])[:3],
        })

varningar.sort(key=lambda v_: -v_['procent'])
ragor = sorted(
    ({'namn': n_, 'forr': b_[1], 'nu': b_[3], 'procent': round(b_[4], 1), 'datum': b_[2]}
     for n_, b_ in byten.items() if abs(b_[4]) >= GRANS),
    key=lambda r_: -abs(r_['procent']))[:MAX_GRATOR]

dok = {
    '_plats': '/json/prisvarningar.json  (robotägd – pris-varningsrobot.py regenererar varje körning; prishistoriken ändras ALDRIG här)',
    'byggd': ref_datum,
    'jfr': 'kostnad/portion vid råvarornas två senaste prisbyten (samma gram-logik som kalkyl.js)',
    'varningar': varningar,
    'ragor': ragor,
}
ny_json = json.dumps(dok, ensure_ascii=False, indent=2) + '\n'
gammal_json = open(FIL, encoding='utf-8').read() if os.path.exists(FIL) else ''
if ny_json != gammal_json:
    with open(FIL, 'w', encoding='utf-8') as fp:
        fp.write(ny_json)

print('💰 Pris-varningsroboten: %d recept med portioner kollade · %d varningar ≥%.0f %% · %d råvaror i rörelse' % (
    kollade, len(varningar), GRANS, len(ragor)))
for v_ in varningar[:6]:
    print('   💰 %s: %.2f → %.2f kr/portion (+%.1f %%)%s' % (
        v_['namn'], v_['forr'], v_['nu'], v_['procent'],
        (' – ' + ', '.join('%s +%.1f %%' % (d_['namn'], d_['procent']) for d_ in v_['drive'])) if v_['drive'] else ''))
