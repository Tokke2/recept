#!/usr/bin/env python3
# ============================================================
# PLATS: /.github/workflows/recept-inlamning.py
# 📥 RECEPT-INLÄMNINGSROBOTEN (ägarorder 2026-12-27: "Flik där
#    användare kan skicka in sina egna recept till admin panelen,
#    som ska testas innan dom publiceras")
# ------------------------------------------------------------
# Besökare skickar in recept via fliken "🍳 Skicka in recept" på
# forslag.html (web3forms-mail + GitHub-ärende). GitHub-ärendena
# (markören "### 📥 Recept-inlämning" i bodyn) parsas av denna robot
# och arkiveras i json/recept-inlamningar.json med status "ny"
# (= 🧪 Ej testad). ADMINPANELEN (⏱️ → 📥-fliken) visar testkön:
# ägaren markerar ✅ Testad när den provlagats – först DÅ kan den
# publiceras på sajten. Roboten äger ENDAST json/recept-inlamningar.json
# + stänger sina egna ärenden.
# Körs: när ett issue öppnas + manuellt (recept-inlamning.yml).
# ============================================================
import glob
import json
import os
import re
from datetime import date

FIL = 'json/recept-inlamningar.json'
MARKOR = '### 📥 Recept-inlämning'
KATEGORIER = ['bakning', 'brod', 'deg', 'efterratt', 'glass', 'husdjur',
              'ovrigt', 'saft', 'sas', 'snacks', 'sylt', 'tillbehor', 'varmratt']


def parse_body(body):
    """Parsar inlämningsmallen (samma format byggs av forslag.html +
    adminpanelens klistra-in-låda). Returnerar None om mallen saknas."""
    if MARKOR not in body:
        return None

    def rad(nyckel):
        m = re.search(r'\*\*' + re.escape(nyckel) + r':\*\*[ \t]*(.*)', body)
        return m.group(1).strip() if m else ''

    def block(nyckel):
        m = re.search(r'\*\*' + re.escape(nyckel) + r':\*\*[ \t]*\n?```[^\n]*\n(.*?)```', body, re.S)
        if not m:
            return []
        return [x.strip() for x in m.group(1).strip().splitlines() if x.strip()]

    m = re.search(r'\*\*Tips:\*\*\s*\n(.*?)(?=\n\n---|\n---|\Z)', body, re.S)
    tips = (m.group(1).strip() if m else '')
    if tips in ('(inga tips)', '(ingen beskrivning)'):
        tips = ''

    vem = rad('Inskickat av')
    if vem in ('(okänd besökare)',):
        vem = ''
    kat = rad('Kategori (önskan)').lower().strip()
    if kat not in KATEGORIER:
        kat = 'ovrigt'
    post = {
        'titel': rad('Recept').strip()[:90],
        'maskin': rad('Maskin').strip()[:140],
        'kategori': kat,
        'vem': vem[:40],
        'ingredienser': block('Ingredienser'),
        'steg': block('Så gör du'),
        'tips': tips[:600],
    }
    if not post['titel'] or len(post['steg']) < 1:
        return None
    return post


def lasa():
    if os.path.exists(FIL):
        try:
            d = json.load(open(FIL, encoding='utf-8'))
            if isinstance(d.get('inlamningar'), list):
                return d
        except Exception:
            pass
    return {'_plats': '/json/recept-inlamningar.json  (besökares recept-inlämningar – roboten arkiverar GitHub-ärenden; status "ny" = 🧪 Ej testad, publiceras ENDAST efter ✅ Testad i adminpanelen)',
            'inlamningar': []}


def process_issue(nr, titel, body, gh_api=None):
    """Arkiverar ETT ärende. gh_api(kommando-lista) = testbar API-hak
    (stäng/kommentera); i CI körs `gh` via subprocess. Returnerar
    (status_text, post-eller-None)."""
    d = lasa()
    arkiverade = {p.get('issue') for p in d['inlamningar'] if p.get('issue')}
    if nr in arkiverade:
        return 'redan arkiverad', None
    post = parse_body(body or '')
    if not post:
        return 'ingen inlämningsmall hittades', None
    post.update({
        'id': 'r%d' % nr,
        'issue': nr,
        'issuetitel': (titel or '')[:120],
        'datum': str(date.today()),
        'status': 'ny',          # 🧪 Ej testad – ägaren provlagar först
        'testad': '',
        'notering': '',
        'publicerad': '',
    })
    d['inlamningar'].append(post)
    with open(FIL, 'w', encoding='utf-8') as fp:
        json.dump(d, fp, ensure_ascii=False, indent=1)
        fp.write('\n')
    return 'arkiverad', post


def main():
    ev_path = os.environ.get('GITHUB_EVENT_PATH', '')
    if not ev_path or not os.path.exists(ev_path):
        print('📥 Ingen GitHub-event (lokalt testläge) – inget att arkivera.')
        return
    ev = json.load(open(ev_path, encoding='utf-8'))
    issue = ev.get('issue') or {}
    nr = issue.get('number')
    if not nr:
        print('📥 Ingen issue i eventet – avbryter.')
        return
    status, post = process_issue(nr, issue.get('title', ''), issue.get('body', ''))
    print('📥 Issue #%s: %s%s' % (nr, status, (' – "%s" (%d steg)' % (post['titel'], len(post['steg']))) if post else ''))
    if status == 'arkiverad':
        # märk + stäng ärendet (mjukt – roboten fäller ALDRIG workflowen)
        try:
            os.system('gh issue edit %s --add-label recept-inlamning >/dev/null 2>&1 || true' % nr)
            os.system('gh issue close %s --comment "Tack för ditt recept! 🍳 Det ligger nu i ägarens TESTKÖ (status: 🧪 Ej testad). Provlagas det och håller måttet publiceras det på sajten – du hittar det sedan i receptsamlingen." >/dev/null 2>&1 || true' % nr)
        except Exception:
            pass


if __name__ == '__main__':
    main()
