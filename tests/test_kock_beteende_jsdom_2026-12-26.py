#!/usr/bin/env python3
# ============================================================
# tests/test_kock_beteende_jsdom_2026-12-26.py
# – BETEENDETEST (v311-läran): mönstertesterna ser inte kastade
#   fel i recept.js render() – ägaren fick en TYST TOM MÖRK ruta i
#   kockläget ("Lockläte funkar inte", skärmdump IMG_1093). Detta
#   test kör riktiga recept i jsdom och kräver:
#   · recept.js laddar + ?kock=1 öppnar overlay med innehåll
#   · inget kastat fel i open()/render() (__KOCK_FEL)
#   · #cmLista med .cmKort-kort + etikett + progress
#   · timer-banner vid omstart (mk-timers → #mk-timerBan)
#   Kör: python3 tests/test_kock_beteende_jsdom_2026-12-26.py
#   (kräver node + jsdom – installeras automatiskt vid behov)
# ============================================================
import os
import subprocess
import sys

FEL = 0


def krav(namn, ok, extra=''):
    global FEL
    print(('  ✓ ' if ok else '  ✗ ') + namn + ((' – ' + extra) if extra and not ok else ''))
    if not ok:
        FEL += 1


print('test_kock_beteende_jsdom_2026-12-26.py')

# statiskt: säkerhetsnätet + härdningarna sitter i koden
rj = open('assets/recept.js', encoding='utf-8').read()
krav('kockTidForSteg vägrar undefined (v311-rotorsaken)',
     'if (!maskinStr) return 0;   /* 🐛 steg utan ⚙️-rubrik har ingen .maskin */' in rj)
krav('maskinNyckel härdad (kastar aldrig på tom/undefined)',
     "(w.slice(0, 2).join(' ') || String(namn || '')).toLowerCase()" in rj)
krav('SÄKERHETSNÄT: render()-krasch → läsbart fallback-vy, aldrig tom mörk ruta',
     "try {\n      render();\n    } catch (eR) {" in rj and '👨‍🍳 Kockläget – enklare vy' in rj)
krav('?kock=1-loggar fel i stället för att svälja dem',
     "console.warn('MK kockläge:', e1)" in rj)

# beteende: kör node-testet (installera jsdom vid behov)
krav('.jsdomtest/test_kock_beteende.js finns', os.path.exists('.jsdomtest/test_kock_beteende.js'))
if not os.path.exists('.jsdomtest/node_modules/jsdom'):
    subprocess.run(['npm', 'install', '--silent', '--no-fund', '--no-audit'],
                   cwd='.jsdomtest', check=False)
r = subprocess.run(['node', '.jsdomtest/test_kock_beteende.js'],
                   capture_output=True, text=True, timeout=120)
print(r.stdout.strip())
if r.returncode != 0:
    krav('jsdom-beteendetester (node)', False, (r.stderr or r.stdout)[-300:])
else:
    krav('jsdom-beteendetester (node): kockläget öppnar + renderar på riktiga recept', True)

print()
if FEL:
    print('❌ %d fel i test_kock_beteende_jsdom_2026-12-26.py' % FEL)
    sys.exit(1)
print('✅ kocklägets beteende verifierat i jsdom (tom-mörk-ruta-buggen död)')
