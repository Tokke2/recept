# ============================================================
# PLATS: /.github/workflows/pinrotation.py
# 🔐 PIN-ROTATIONSROBOTEN (SPEC 279 + 302, ägarorder 2026-11-29
# "funkar med rotation + bitwarden"):
#
# EGEN PIN (egen_pin=true, vald av ägaren, sparad i Bitwarden):
#   · 20-40 dagar: KLIENTEN sköter bytet - vid nästa upplåsning
#     tvingas ett nytt PIN-val i Bitwarden-vänligt formulär, så
#     Bitwarden uppdaterar den sparade posten SJÄLV. Roboten
#     mejlar bara en påminnelse (EN gång per PIN-period).
#   · >40 dagar utan inloggning: säkerhetsnätet - roboten roterar
#     själv och mejlar koden (då måste Bitwarden-posten
#     uppdateras för hand, det står i mejlet).
# ROBOT-PIN (egen_pin saknas/false): som förr - rotation var 20:e
#   dag, koden mejlas INNAN las.json skrivs (aldrig utelåst).
# pin_lage='aterstalld': ägaren har inte valt sin PIN än - rör inget.
#
# PIN-koden skrivs ALDRIG i loggar/filer, endast PBKDF2-hashen
# (SHA-256, 310 000 varv, slumpad salt - samma som spara.js).
# ============================================================
import json, hashlib, secrets, sys, urllib.request
from datetime import date

LAS = 'json/las.json'


def _mejla(amne, text):
    """Skickar via Web3Forms. True = framme. PIN-koder endast i text."""
    nyckel = str(json.load(open('json/forslag.json', encoding='utf-8'))
                 .get('web3forms_nyckel', '')).strip()
    if not nyckel:
        print('Ingen Web3Forms-nyckel i json/forslag.json.')
        return False
    brev = json.dumps({
        'access_key': nyckel,
        'subject': amne,
        'from_name': 'PIN-roboten - Mitt Maskinkok',
        'botcheck': '',
        'message': text,
    }).encode()
    req = urllib.request.Request('https://api.web3forms.com/submit', data=brev,
                                 headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return bool(json.loads(r.read().decode()).get('success'))
    except Exception as e:
        print('Mejlfel: %s' % e)
        return False


def rotera(idag=None, dry=False):
    las = json.load(open(LAS, encoding='utf-8'))
    idag = idag or date.today()
    try:
        d0 = date.fromisoformat(str(las.get('pin_datum', '1970-01-01')))
    except ValueError:
        d0 = date(1970, 1, 1)
    dagar = (idag - d0).days
    if las.get('pin_lage') == 'aterstalld':
        print('Aterstallning pagaende - agaren har inte valt sin PIN an. Ingen rotation.')
        return None
    if dagar < 20:
        print('PIN ar %d dagar gammal (<20) - ingen rotation idag.' % dagar)
        return None

    # --- SPEC 302: egen PIN 20-40 dagar -> paminn, klienten byter ---
    if las.get('egen_pin') and dagar <= 40:
        if las.get('rotation_pamind') == las.get('pin_datum'):
            print('Egen PIN %d dagar: paminnelse redan mejlad - klienten byter vid nasta upplasning.' % dagar)
            return None
        if dry:
            return {'paminnelse': True}
        if _mejla('Dags att byta PIN - Mitt Maskinkok (%s)' % idag,
                  'Hej Tokke!\n\nDin PIN ar %d dagar gammal. Vid NASTA upplasning ber sidan dig '
                  'valja en ny - och Bitwarden foreslar da sjalv att uppdatera den sparade '
                  'posten, sa du behover inte skriva nagot for hand.\n\n'
                  'Loggar du inte in alls tar roboten over efter 40 dagar: da byts koden '
                  'automatiskt och mejlas hit (och Bitwarden-posten far uppdateras manuellt).\n\n'
                  'Halsningar,\nPIN-roboten' % dagar):
            las['rotation_pamind'] = las.get('pin_datum')
            with open(LAS, 'w', encoding='utf-8') as f:
                json.dump(las, f, ensure_ascii=False, indent=1)
            print('Paminnelse mejlad (en gang per PIN-period) - klienten skoter bytet.')
        else:
            print('Paminnelsemejlet gick inte ivag - nytt forsok nasta natt.')
        return None

    # --- rotation (robot-PIN >=20 dagar, eller egen PIN >40 = sakerhetsnatet) ---
    var_egen = bool(las.get('egen_pin'))
    pin = ''.join(secrets.choice('23456789') for _ in range(4)) + \
          secrets.choice('!#%*') + secrets.choice('!#%*')
    salt = secrets.token_hex(16)
    iters = int(las.get('pin_iter') or 310000)
    hashen = hashlib.pbkdf2_hmac('sha256', pin.encode(), bytes.fromhex(salt), iters).hex()
    if not dry:
        extra = ('\n\nOBS: Du hade en egen PIN sparad i Bitwarden - UPPDATERA den posten '
                 'med nya koden ovan (roboten tog over for att du inte loggat in pa 40 dagar).'
                 if var_egen else '')
        ok = _mejla('Ny PIN till Mitt Maskinkok (%s)' % idag,
                    'Hej Tokke!\n\nPIN-roboten har bytt kod.\n\n'
                    'NY PIN: ' + pin + '\n\n'
                    'Den galler fran och med nu for: redigering (pennan), adminpanelen '
                    '(/bw-admin), nytt recept och alla andra PIN-lasta delar.' + extra + '\n\n'
                    'Halsningar,\nPIN-roboten')
        if not ok:
            print('Mejlet gick inte ivag - PIN byts INTE (aldrig utelast).')
            sys.exit(1)
    las['pin_salt'] = salt
    las['pin_hash'] = hashen
    las['pin_datum'] = str(idag)
    las['egen_pin'] = False          # robotvald kod tills agaren valjer egen igen
    las.pop('rotation_pamind', None)
    if dry:
        return {'pin': pin, 'las': las}
    with open(LAS, 'w', encoding='utf-8') as f:
        json.dump(las, f, ensure_ascii=False, indent=1)
    print('PIN roterad: ny hash skriven, koden mejlad (syns aldrig i loggen).')
    return True


if __name__ == '__main__':
    rotera()
