#!/usr/bin/env python3
# ============================================================
# tests/test_riktiga_program_2026-12-26.py
# – 🏷️ RIKTIGA NAMN PÅ PROGRAM (ägarens order 2026-12-26, skärmdump
#   från Nytt recept: kortet visade "Tefal PF240E40 · 11. Jästa degar
#   · 50 min" medan databasen har "Tefal Pain & Delices PF240E" och
#   programmets riktiga tid "11. Jästa degar · 1:09 h"):
#   1. kortnamnet = maskinens FULLA databasnamn (h.m.namn), 3 ställen
#   2. programmets riktiga standardtid vinner i kortet; recepttextens
#      tid visas som notering när den skiljer sig ("programmets tid gäller")
#   3. osäker-dropdownen + fallbacks erbjuder ENDAST användbara program
#      (spärrade anvands_ej – t.ex. Tefalens brödprogram – föreslås
#      aldrig, SPEC 225), riktiga namn + riktiga tider i alternativen
# Kör: python3 tests/test_riktiga_program_2026-12-26.py
# ============================================================
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_riktiga_program_2026-12-26.py')

a = open('bw-admin/nytt-recept.html', encoding='utf-8').read()

# ---------- 1) riktiga maskinnamn ----------
krav('kortnamn: h.m.namn (fullt databasnamn) används',
     a.count('(h.m.namn || ((h.m.varumarke || \'\') + \' \' + (h.m.modellnamn || \'\')).trim(), h.m.typ)') == 2)
krav('extra-maskinrutan: e.m.namn används', '(e.m.namn || ((e.m.varumarke' in a)
krav('gammalt kortnamn (varumarke+modellnamn utan namn-fallback) borta',
     "(((h.m.varumarke || '') + ' ' + (h.m.modellnamn || '')).trim() || h.m.namn" not in a)

# ---------- 2) riktiga programtider ----------
krav('korttid: programmets standardtid vinner (h.p.standardtid || h.tid)',
     'const tidVisad = h.p.standardtid || h.tid || \'\';' in a)
krav('notering när recepttextens tid skiljer sig ("programmets tid gäller")',
     'programmets tid gäller' in a and 'Recepttexten anger' in a)
krav('direkta-sökvägen: riktig tid vinner även där',
     "const tid = (p && p.standardtid) || stegTidUt(b.text).tid || '';" in a)
krav('noteringen renderas i kortet (tidNot + valHtml)', 'tidNot + valHtml' in a)

# ---------- 3) endast användbara program (SPEC 225) ----------
krav('kand: anvands_ej-program samlas aldrig', 'if (pr.anvands_ej) return;' in a)
krav('stegMaskiner: val + fallback ur användbara program',
     a.count('const anvandbara = (a.m.program || []).filter(pr => !pr.anvands_ej);') == 1 and
     '(anvandbara[0] || { namn: \'Manuellt läge\' })' in a)
krav('direkta: val + fallback ur användbara program',
     'const anvandbara = (m.program || []).filter(x => !x.anvands_ej);' in a and
     "p = anvandbara[0] || { namn: 'Manuellt läge' };" in a)
krav('dropdown-alternativ visar riktigt namn + riktig tid',
     "esc(v.p.namn || '') + (v.p.standardtid ? ' · ' + esc(v.p.standardtid) : '')" in a)
krav('gamla slice(0, 6)-valen borta (nu slice(0, 8) av användbara)',
     '.slice(0, 6).map(k => ({ p: k.p }))' not in a and
     "(m.program || []).slice(0, 6).map(x => ({ p: x }))" not in a and
     '.slice(0, 8).map(k => ({ p: k.p }))' in a)

# ---------- 4) JS-syntax ----------
import re as _re
krav('JS-blocken i nytt-recept.html är syntaktiskt hela (7 par)',
     len(_re.findall(r'<script>([\s\S]*?)</script>', a)) == a.count('<script>') == 7)

print()
if FEL:
    print('❌ %d fel i test_riktiga_program_2026-12-26.py' % FEL)
    sys.exit(1)
print('✅ test_riktiga_program_2026-12-26.py – riktiga namn & programtider komplett')
