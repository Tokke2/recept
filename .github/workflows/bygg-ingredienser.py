# ============================================================
# PLATS: /.github/workflows/bygg-ingredienser.py
# 🤖 INGREDIENS-INDEXET (ägarens val 2026-12-24, förslag 2
#    "Kylskåps-läget"): går igenom ALLA recept och plockar ut
#    ingrediensnamnen (data-namn ur mk-ing2-tabellen) till
#    json/recept-ingredienser.json – som kylskåps-läget på
#    recept.html matchar "vad jag har hemma" mot.
#    Idempotent: bygger alltid om hela indexet från recepten.
# Körs av ingrediens-index.yml (push till recept/** + manuellt).
# ============================================================
import glob
import json
import os
import re
import time

UT = 'json/recept-ingredienser.json'
NAMN_RE = re.compile(r'data-namn="([^"]+)"')
RATT_RE = re.compile(r'<meta\s+name="recept:namn"\s+content="([^"]*)"')
# mängd-cellen: "500 g", "6 g", "2 st", "2,5 dl", "efter smak", "1 nypa"
MANGD_RE = re.compile(r'^\s*\d+(?:[.,]\d+)?\s*(?:g|kg|ml|dl|l|tsk|msk|krm|st)\b|^\s*(efter smak|\d+\s*nypa)', re.I)


def huvud(filvag):
    """Receptnamn (meta recept:namn) – fallback: filnamnet."""
    try:
        t = open(filvag, encoding='utf-8').read(20000)
    except OSError:
        return ''
    m = RATT_RE.search(t)
    if m and m.group(1):
        return m.group(1)
    return os.path.splitext(os.path.basename(filvag))[0].replace('-', ' ')


def en_baksida(t):
    """Ta bort script/style/JSON-LD så text-celler inte drar med koddump."""
    return re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', t, flags=re.S | re.I)


def ings_ur_data_namn(t):
    ut = []
    for m in NAMN_RE.finditer(t):
        n = m.group(1).strip()
        if n and n not in ut:
            ut.append(n)
    return ut


def ings_ur_vanliga_tabeller(t):
    """Fallback: <table>-rader <td>Namn</td><td>mängd</td> där rubrikraden
    börjar med "Ingrediens" (exkluderar Tillbehör-tabeller). Mängd-cellen
    MÅSTE matcha ett måttmönster – stegraderna ("Skala löken..."/"1.") innehåller
    ett stegnummer och huggs bort."""
    ut = []
    for tab in re.finditer(r'<table[^>]*>(.*?)</table>', t, re.S | re.I):
        inre = tab.group(1)
        if not re.search(r'<th[^>]*>\s*(?:<span[^>]*>)?\s*(?:Ingrediens|Råvara|Vara)', inre, re.I):
            continue
        for rad in re.finditer(r'<tr[^>]*>(.*?)</tr>', inre, re.S | re.I):
            celler = re.findall(r'<td[^>]*>(.*?)</td>', rad.group(1), re.S | re.I)
            if len(celler) < 2:
                continue
            namn = re.sub(r'<[^>]+>', '', celler[0])
            namn = re.sub(r'\s+', ' ', namn).replace('💧', '').strip()
            mngd = re.sub(r'<[^>]+>', '', celler[1]).strip()
            if not namn or not MANGD_RE.match(mngd):
                continue
            namn = re.sub(r'\s*\([^)]*\)\s*$', '', namn).strip() or namn
            if namn and namn not in ut:
                ut.append(namn)
    return ut


def main():
    rader = []
    for f in sorted(glob.glob('recept/*/*.html')):
        try:
            t = open(f, encoding='utf-8').read()
        except OSError:
            continue
        if '<meta name="recept:namn"' not in t and 'recept:namn' not in t[:4000]:
            continue   # t.ex. "borttaget"-sidor
        ings = ings_ur_data_namn(t) or ings_ur_vanliga_tabeller(en_baksida(t))
        if not ings:
            continue
        rader.append({'fil': f.replace('\\', '/').replace('recept/', '', 1),
                      'namn': huvud(f), 'ings': ings})
    d = {'_plats': '/json/recept-ingredienser.json  (byggs av bygg-ingredienser.py – ändra ALDRIG för hand)',
         'byggd': time.strftime('%Y-%m-%d %H:%M'),
         'antal': len(rader),
         'recept': rader}
    os.makedirs(os.path.dirname(UT), exist_ok=True)
    with open(UT, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    print('🤖 Ingrediens-indexet: %d recept · %s' % (len(rader), UT))


if __name__ == '__main__':
    main()


if __name__ == '__main__':
    main()
