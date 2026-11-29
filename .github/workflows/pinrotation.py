# ============================================================
# PLATS: /.github/workflows/pinrotation.py
# 🔐 PIN-ROTATIONSROBOTEN (SPEC 279, ägarorder 2026-11-28):
# PIN byts AUTOMATISKT var 20:e dag. Nya koden mejlas till ägaren
# (tokke2@gmail.com = adressen bakom Web3Forms-nyckeln) INNAN
# las.json skrivs – går mejlet inte iväg byts PIN INTE (annars
# vore ägaren utelåst). PIN-koden skrivs ALDRIG i loggar/filer,
# endast PBKDF2-hashen (samma format som spara.js verifierar:
# SHA-256, 310 000 varv, slumpad salt – verifierat bit för bit
# mot nuvarande las.json). Säkerhetsordning:
#   1) <20 dagar sedan pin_datum  -> gör ingenting
#   2) generera PIN (4 siffror ur 2-9 + 2 tecken ur !#%*)
#   3) mejla koden via Web3Forms  -> misslyckas? AVBRYT, inget byte
#   4) skriv las.json (hash+salt+datum) -> workflowen committar
#   5) misslyckas pushen ligger GAMLA PIN kvar och nytt försök
#      (nytt PIN, nytt mejl) görs nästa natt – aldrig utelåst.
# ============================================================
import json, hashlib, secrets, sys, os, urllib.request
from datetime import date

LAS = 'json/las.json'

def rotera(idag=None, dry=False):
    las = json.load(open(LAS, encoding='utf-8'))
    idag = idag or date.today()
    try:
        d0 = date.fromisoformat(str(las.get('pin_datum', '1970-01-01')))
    except ValueError:
        d0 = date(1970, 1, 1)
    dagar = (idag - d0).days
    if las.get('egen_pin') or las.get('pin_lage') == 'aterstalld':
        print('Egen PIN vald av agaren (Bitwarden) eller aterstallning pagaende - roboten roterar ALDRIG en egen PIN. (SPEC 301)')
        return
    if dagar < 20:
        print('PIN ar %d dagar gammal (<20) - ingen rotation idag.' % dagar)
        return None
    pin = ''.join(secrets.choice('23456789') for _ in range(4)) + \
          secrets.choice('!#%*') + secrets.choice('!#%*')
    salt = secrets.token_hex(16)
    iters = int(las.get('pin_iter') or 310000)
    hashen = hashlib.pbkdf2_hmac('sha256', pin.encode(), bytes.fromhex(salt), iters).hex()
    if not dry:
        nyckel = str(json.load(open('json/forslag.json', encoding='utf-8'))
                     .get('web3forms_nyckel', '')).strip()
        if not nyckel:
            print('Ingen Web3Forms-nyckel i json/forslag.json - AVBRYTER utan byte.')
            sys.exit(1)
        brev = json.dumps({
            'access_key': nyckel,
            'subject': 'Ny PIN till Mitt Maskinkok (' + str(idag) + ')',
            'from_name': 'PIN-roboten - Mitt Maskinkok',
            'botcheck': '',
            'message': ('Hej Tokke!\n\n20 dagar har gatt, sa PIN-roboten har bytt kod.\n\n'
                        'NY PIN: ' + pin + '\n\n'
                        'Den galler fran och med nu for: redigering (pennan), adminpanelen '
                        '(/bw-admin), nytt recept och alla andra PIN-lasta delar.\n'
                        'Nasta automatiska byte: om 20 dagar. Vill du byta sjalv innan dess '
                        'gor du det som vanligt i losenord.html.\n\n'
                        'Halsningar,\nPIN-roboten')
        }).encode()
        req = urllib.request.Request('https://api.web3forms.com/submit', data=brev,
                                     headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                svar = json.loads(r.read().decode())
        except Exception as e:
            print('Mejlfel: %s - PIN byts INTE.' % e)
            sys.exit(1)
        if not svar.get('success'):
            print('Web3Forms svarade nej - PIN byts INTE.')
            sys.exit(1)
    las['pin_salt'] = salt
    las['pin_hash'] = hashen
    las['pin_datum'] = str(idag)
    if dry:
        return {'pin': pin, 'las': las}
    with open(LAS, 'w', encoding='utf-8') as f:
        json.dump(las, f, ensure_ascii=False, indent=1)
    print('PIN roterad: ny hash skriven, koden mejlad (syns aldrig i loggen).')
    return True

if __name__ == '__main__':
    rotera()
