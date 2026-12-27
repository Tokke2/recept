#!/usr/bin/env python3
# ============================================================
# tests/test_battre_robotar_timers_2026-12-26.py
# – ÄGARENS VAL 2026-12-26: "3 timern fortfarande på om du stänger
#   appen" + "6 bättre robotar, läs hela receptet"
# 3. TIMERS ÖVERLEVER APP-STÄNGNING:
#    · absoluta sluttider (mk-timers i localStorage) – omladdning
#      räknar kvarvarande tid rätt, pipet kommer i tid
#    · lasaTimers() vid start (KLART-chip syns 15 min efteråt)
#    · flytande banner #mk-timerBan utanför kockläget (⏹️ stopp +
#      👨‍🍳 öppna + ✕ per chip), höjden anpassad till app-dockan
#    · close() dödar INTE timers (stäng kockläget ≠ stoppa tidern)
# 6. BÄTTRE KATEGORIROBOT (läser hela receptet, VIKTAT):
#    · rubrik/namn ×3, taggar/beskrivning ×2, rubriker ×1, brödtext ×0,25
#    · sammansättningsmatchning: Baconmuffins → muffins, Sockerkaka → kaka
#      (nyckelord ≥ 4 bokstäver – "ost" matchar fortfarande ej "frost")
#    · varning bara när rubriken/meta INTE stödjer mappen
#      (pulled-kycklinggrytans "servera som sås"-brus tystnad)
# Kör: python3 tests/test_battre_robotar_timers_2026-12-26.py
# ============================================================
import glob
import importlib.util
import re
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_battre_robotar_timers_2026-12-26.py')
rj = open('assets/recept.js', encoding='utf-8').read()

# ---------- 3) timers överlever app-stängning ----------
krav('absoluta sluttider: sparaTimers skriver mk-timers med end-timestamp',
     "var TIMER_LS = 'mk-timers'" in rj and 'end: Date.now() + t.left * 1000' in rj)
krav('sparaTimers anropas vid start, ✕, klart och var 10:e tick',
     'sparaTimers();\n    paintTimers();' in rj and 'klaarde || tickN % 10 === 0' in rj)
krav('lasaTimers vid start: kvarvarande tid räknas ur end-timestamp',
     'function lasaTimers' in rj and '(t.end || 0) - nu' in rj and 'lasaTimers();' in rj)
krav('KLART-chip syns 15 min efter sluttid (left > -900)', 'left > -900' in rj)
krav('tickTimers: refaktorerad intervallkropp (pip + vibration bevarad)',
     'function tickTimers' in rj and 'navigator.vibrate([400, 150, 400])' in rj)
krav('close() dödar INTE timers (stäng kockläget ≠ stoppa tiden)',
     'function close() {\n    /* ⏲️ TIMERS ÖVERLEVER STÄNGNING' in rj)
krav('flytande banner #mk-timerBan utanför kockläget (chips + ⏹️ + 👨‍🍳)',
     "getElementById('mk-timerBan')" in rj and 'id="tmStop"' in rj and 'id="tmOppna"' in rj)
krav('bannern lyfter över app-dockan (standalone → bottom 88)',
     "(app ? '88' : '14')" in rj)
krav('⏹️ stoppar alla + 👨‍🍳 öppnar kockläget',
     "ban.querySelector('#tmStop').onclick = stopAllaTimers;" in rj and
     "ban.querySelector('#tmOppna').onclick = function () { open(); };" in rj)
krav('stopAllaTimers tömmer lagringen (ingen zombie-timer vid omstart)',
     'sparaTimers();   /* lagringen töms också */' in rj)

# ---------- 6) bättre kategorirobot ----------
ks_fil = '.github/workflows/kategori-sort.py'
spec = importlib.util.spec_from_file_location('ks', ks_fil)
ks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ks)

krav('robot: _vikt_delar (rubrik ×3, taggar ×2, rubriker ×1, brödtext ×0,25)',
     callable(getattr(ks, '_vikt_delar', None)) and '0.25' in open(ks_fil, encoding='utf-8').read())
krav('robot: _identitet + _poang + _basta_kat finns',
     all(callable(getattr(ks, n, None)) for n in ('_identitet', '_poang', '_basta_kat')))
krav('robot: sammansättningsmatchning _ord_slut (≥ 4 bokstäver, inga mellanslag)',
     callable(getattr(ks, '_ord_slut', None)) and "len(ord_) < 4 or ' ' in ord_" in open(ks_fil, encoding='utf-8').read())
krav('robot: auto_flytt kräver noll-poäng i nuvarande kategori + mål ≥ 1,0',
     'poang.get(kat_mapp, 0.0) == 0 and poang[basta] >= 1.0' in open(ks_fil, encoding='utf-8').read())

# LIVE-beteende: pulled-kycklinggrytan (falsk "sås"-varning → borta)
pulled = glob.glob('recept/varmratt/pulled-kycklinggryta-rotfrukter-vita-bonor.html')[0]
sp = open(pulled, encoding='utf-8').read()
delar = ks._vikt_delar(sp)
basta, poang = ks._basta_kat(delar)
krav('pulled-kycklinggryta: rubriken stödjer varmratt (viktat ≥ 3)',
     ks._poang(ks._identitet(sp), 'varmratt') >= 3.0)
krav('pulled-kycklinggryta: robotens bästa kategori = varmratt (ej sas)',
     basta == 'varmratt', 'fick %s' % basta)
krav('pulled-kycklinggryta: ingen varning (identitetsregeln)',
     not (basta != 'varmratt' and poang.get(basta, 0) >= 1.0 and ks._poang(ks._identitet(sp), 'varmratt') == 0))

# LIVE-beteende: Baconmuffins (sammansättning) + Sockerkaka (sockerkaka ≠ saft!)
bac = open(glob.glob('recept/bakning/baconmuffins*.html')[0], encoding='utf-8').read()
krav('baconmuffins: sammansättningen stödjer bakning i rubriken (≥ 3)',
     ks._poang(ks._identitet(bac), 'bakning') >= 3.0)
krav('baconmuffins: robotens bästa kategori = bakning',
     ks._basta_kat(ks._vikt_delar(bac))[0] == 'bakning')
kak = open('recept/bakning/proteinsockerkaka.html', encoding='utf-8').read()
krav('sockerkaka: fortfarande bakning (kaka-suffix ✓, saft ✗)',
     ks._basta_kat(ks._vikt_delar(kak))[0] == 'bakning')
krav('frost-skyddet: "ost" matchar EJ inuti "frost"',
     not ks._hela_ord('frost', 'ost') and not ks._ord_slut('frost', 'ost'))
krav('sammansättning: "Baconmuffins" matchar "muffins", "Sockerkaka" matchar "kaka"',
     ks._ord_slut('baconmuffins med yoghurt', 'muffins') and ks._ord_slut('sockerkaka', 'kaka'))

# ---------- 8) sw ----------
sw = open('sw.js', encoding='utf-8').read()
krav('sw bumpad (>= v313)', bool(re.search(r'maskinkok-v(313|31[4-9]|3[2-9][0-9]|[4-9][0-9]{2})', sw)))

print()
if FEL:
    print('❌ %d fel i test_battre_robotar_timers_2026-12-26.py' % FEL)
    sys.exit(1)
print('✅ test_battre_robotar_timers_2026-12-26.py – beständiga timers + viktad robot komplett')
