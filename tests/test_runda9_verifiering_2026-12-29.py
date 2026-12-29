#!/usr/bin/env python3
# ============================================================
# tests/test_runda9_verifiering_2026-12-29.py
# ÄGARENS ORDER 2026-12-29 ("1,2,3,4,5" – byggs ALLA fem):
#   1. ✅ Verifiera i Klart-flödet: efter "✅ Klart!" frågan
#      "Hur gick det?" → verifieringsdialogen (markeraTestad)
#      FÖRIFYLLD ur recept:maskiner-metan (PIN som vanligt)
#   2. ⏳-kö i adminpanelen: recept utan verifiering, äldst
#      laggd först, verifiera direkt → recept:testad-meta (S.save)
#   3. 🌍 Lagat-räknaren global: anonym Abacus-räknare som alla
#      besökare räknas i (hit ENDAST i Klart-flödet, GET ökar aldrig)
#   4. ⏰ Halvvägs-påminnelser: "rör om EN gång vid ~20 min" ger en
#      extra ⏰-timer som startar automatiskt (dedupe via label)
#   5. ⏳-filter i receptsamlingen: chip "Ej verifierade (N)",
#      äldst laggd först + 🌟-indikator för verifierade på korten
# Kör: python3 tests/test_runda9_verifiering_2026-12-29.py
# ============================================================
import json
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_runda9_verifiering_2026-12-29.py')

mm = open('assets/maskinmatch.js', encoding='utf-8').read()
rj = open('assets/recept.js', encoding='utf-8').read()
rh = open('recept.html', encoding='utf-8').read()
ad = open('bw-admin/index.html', encoding='utf-8').read()
sw = open('sw.js', encoding='utf-8').read()

# ---------- 0) service worker-version ----------
m = re.search(r"const VERSION = 'maskinkok-v(\d+)'", sw)
krav('sw.js: version bumpad (>= v320 för runda 9-cachen)', bool(m) and int(m.group(1)) >= 320,
     sw[m.start():m.end()] if m else 'hittas ej')

# ---------- 1) maskinmatch.js: publika hookar ----------
krav('1a: __MK_VERIF exponerad (Klart-flödet öppnar samma dialog som chipen)',
     'window.__MK_VERIF = markeraTestad;' in mm)
krav('1b: __MK_MASKIN_ID slår upp maskin-id ur maskindatabasen (varumärke-först)',
     'window.__MK_MASKIN_ID' in mm and 'full.indexOf(forsta) === 0' in mm)
krav('1c: PIN-låset rördes ej (markeraTestad kräver fortfarande unlock)',
     'await window.__MK_SPARA.unlock()' in mm)

# ---------- 2) recept.js: Klart-flödet ----------
krav('2a: Klart! räknar lagningen (cooked+1) FÖRE frågan',
     "saved.cooked = (saved.cooked || 0) + 1;" in rj)
krav('2b: Klart-knappen spärras efter klick (aldrig dubbel-räkning)',
     'if (klarBtn.disabled) return;' in rj and 'klarBtn.disabled = true;' in rj)
krav('2c: "Hur gick det?" öppnas bara när hookarna + maskinerna finns',
     'window.__MK_VERIF && window.__MK_MASKIN_ID && receptMaskiner().length' in rj)
krav('2d: fragaHurDetGick bygger ✅-knappar FÖRIFYLLDA ur receptets meta (forslag)',
     'function fragaHurDetGick()' in rj and 'data-forslag=' in rj and 'data-id=' in rj
     and 'meta.info' in rj)
krav('2e: valet anropar __MK_VERIF (samma markeraTestad, PIN + recept:testad-meta)',
     'window.__MK_VERIF(o)' in rj)
krav('2f: "Hur gick det?"-vyn säger att lagningen är räknad + chip-alternativet',
     'Lagningen är räknad' in rj and 'håll inne maskinchipet' in rj)

# ---------- 3) recept.js: global lagat-räknare ----------
krav('3a: HIT endast i Klart-flödet: lagatHit anropas bara vid Klart!',
     rj.count('lagatHit(') == 1 and 'window.__MK_BETYG.lagatHit &&' in rj,
     str(rj.count('lagatHit(')) + ' anrop')
krav('3b: HIT-skydd: en notering per webbläsare & dag (mk-lagat-hit i localStorage)',
     "localStorage.getItem('mk-lagat-hit:'" in rj and "localStorage.setItem('mk-lagat-hit:'" in rj)
krav('3c: provenance-raden har 🌍-span som fylls ASYNC via lagat (GET ökar aldrig)',
     'id="mk-lagat-global"' in rj and 'window.__MK_BETYG.lagat(filnamn)' in rj
     and 'Lagat ' in rj and 'i Maskinköket' in rj)
krav('3d: räknaren visas bara när n > 0 (annars tas span bort)',
     'if (sp && n > 0)' in rj)

# ---------- 4) recept.js: halvvägs-påminnelser ----------
krav('4a: påminnelsen kräver huvudtimer >= 3 min (sec >= 180)',
     'if (sec >= 180 && overlay' in rj)
krav('4b: stegtexten analyseras: rör om/vänd/skaka/blanda ner ... vid X min',
     re.search(r"\(rör om\|vänd\|skaka\|blanda ner\)\[\^\.\]\{0,60\}\?vid", rj) is not None)
krav('4c: "efter X min"-mönstret stöds också',
     re.search(r"efter\\s\*\(\?:~\|ca\\s\*\)\?\\s\*\[\^0-9\]\{0,5\}\(\\d\+\)", rj) is not None)
krav('4d: ⏲️-emoji-tolerans (kockläget skjuter in emoji före tiden)',
     '[^0-9]{0,5}' in rj)
krav('4e: dedupe via etikett: ingen dubblett av "⏰ Rör om!"',
     re.search(r"!timers\.some\(function \(t\) \{ return t\.label === etik", rj) is not None)
krav('4f: påminnelsen är tydligt kortare än huvudtimern (psec < sec - 30) och > 15 s',
     'psec > 15 && psec < sec - 30' in rj)
krav('4g: etiketterna ⏰ Rör om! / ⏰ Vänd halvvägs! / ⏰ Skaka!',
     "'⏰ Rör om!'" in rj and "'⏰ Vänd halvvägs!'" in rj and "'⏰ Skaka!'" in rj)

# ---------- 5) recept.html: ⏳-filter ----------
krav('5a: chipet ⏳ Ej verifierade finns (fEjVerif)',
     'id="fEjVerif"' in rh and "makroToggle('ejverif')" in rh)
krav('5b: MAKRO.ejverif i tillståndet + knapp-mappning + färg',
     'ejverif: false' in rh and "ejverif: 'fEjVerif'" in rh and "ejverif: '#c0392b'" in rh)
krav('5c: 🌟 vs ⏳ är ömsesidigt uteslutande',
     "const mots = k === 'verif' ? 'ejverif' : 'verif';" in rh)
krav('5d: filtret: ej-verifierade recept syns bara när chippet är på',
     '(!MAKRO.ejverif || !r.verifierad)' in rh)
krav('5e: sortering ÄLDST tillagd först när chippet är på',
     "((a.laggd || '9999').localeCompare(b.laggd || '9999'))" in rh)
krav('5f: chippet visar antalet overifierade ("⏳ Ej verifierade (N)")',
     "'⏳ Ej verifierade (' + nEv + ')'" in rh)
krav('5g: aktiva-filterchips + rensa stödjer ejverif',
     "chip('ejverif', '⏳ Ej verifierade')" in rh and "typ === 'ejverif') makroToggle(typ)" in rh)
krav('5h: 🌟-stjärnan på korten = indikatorn för helt verifierade (rördes ej)',
     "title=\"Admin har verifierat receptet" in rh.replace('\\"', '"') or 'Admin har verifierat receptet' in rh)

# ---------- 6) adminpanelen: ⏳-kön ----------
krav('6a: fliken ⏳ Verifiera finns i flikraden',
     '<button data-flik="verif">⏳ Verifiera</button>' in ad)
krav('6b: panelen panel-verif med räknare + kölista',
     'id="panel-verif"' in ad and 'id="ver-raknare"' in ad and 'id="ver-ko"' in ad)
krav('6c: kön = recept utan verifiering ur recept-index.json, ÄLDST laggd först',
     "!r.verifierad" in ad and "(a.laggd || '9999').localeCompare(b.laggd || '9999')" in ad)
krav('6d: räknaren "N recept väntar på verifiering"',
     'recept väntar på verifiering' in ad)
krav('6e: maskiner + programförslag ur receptets meta (recept:maskiner/-maskinalt)',
     "'recept:maskiner', 'recept:maskinalt'" in ad and 'vtMetaMaskinerInfo' in ad)
krav('6f: maskin-id ur maskindatabasen (varumärke-först, ⚠️ om okänd)',
     'vtMaskinId' in ad and 'hittas ej i maskindatabasen' in ad)
krav('6g: ▶ Verifiera kräver PIN (S.unlock) + recept:testad-meta skrivs i receptfilen',
     'await S.unlock()' in ad and 'name="recept:testad"' in ad and "S.save('recept/' + fil, txt" in ad)
krav('6h: samma meta-format som markeraTestad ("id: prog (verifierad ÅÅÅÅ-MM-DD)")',
     "(verifierad ' + idag() + ')'" in ad)
krav('6i: redan testade maskiner visas som ✅ i kön (ur recept:testad-meta)',
     'recept:testad' in ad and 'vtNormalisera(del.slice(0, i).trim())' in ad)
krav('6j: ny-verifierad-markering i sessionen (vtKlara) + commit-meddelande',
     'vtKlara' in ad and "'✅ Adminpanelen: ' + fil + ' verifierad i '" in ad)

# ---------- 7) datafiler rördes ej ----------
try:
    idx = json.load(open('json/recept-index.json', encoding='utf-8'))
    re_.recept if False else None
    recept = idx.get('recept', [])
    krav('7a: recept-index.json intakt (lista med fil/verifierad/verif_datum)',
         len(recept) > 30 and all(k in recept[0] for k in ('fil', 'verifierad', 'verif_datum')),
         str(len(recept)) + ' recept')
    verif = sum(1 for r in recept if r.get('verifierad'))
    krav('7b: verifieringsstatusen i indexet rördes ej (forfarade 2 verifierade)',
         verif == 2, str(verif) + ' verifierade')
    grot = [r for r in recept if 'risgrynsgrot' in r.get('fil', '')]
    krav('7c: risgrynsgröten är fortfarande overifierad i indexet (⏳-exemplet)',
         len(grot) == 1 and not grot[0]['verifierad'])
except Exception as e:
    krav('7: recept-index.json läsbar', False, str(e))

print()
if FEL:
    print('❌ %d fel i test_runda9_verifiering_2026-12-29.py' % FEL)
    sys.exit(1)
print('✅ runda 9: verifiera-i-Klart, ⏳-kö, global räknare, halvvägs, ⏳-filter')
sys.exit(0)
