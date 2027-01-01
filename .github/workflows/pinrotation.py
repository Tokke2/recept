# PLATS: /.github/workflows/pinrotation.py
# Påminner vid två kalendermånader. Ägaren väljer själv ny PIN vid
# nästa upplåsning; roboten byter aldrig PIN eller skickar den i mejl.
import calendar
import json
import urllib.request
from datetime import date

LAS = 'json/las.json'


def bytesdatum(d):
    """Två kalendermånader senare, avrundat till månadens sista dag."""
    month_index = d.year * 12 + d.month - 1 + 2
    year, zero_month = divmod(month_index, 12)
    month = zero_month + 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def _mejla(amne, text):
    with open('json/forslag.json', encoding='utf-8') as f:
        nyckel = str(json.load(f).get('web3forms_nyckel', '')).strip()
    if not nyckel:
        print('Ingen Web3Forms-nyckel; påminnelse skickades inte.')
        return False
    brev = json.dumps({'access_key': nyckel, 'subject': amne,
                       'from_name': 'PIN-paminnelse - Mitt Maskinkok',
                       'botcheck': '', 'message': text}).encode()
    req = urllib.request.Request('https://api.web3forms.com/submit', data=brev,
                                 headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return bool(json.loads(r.read().decode()).get('success'))
    except Exception:
        print('Kunde inte skicka påminnelsen; nytt försök nästa natt.')
        return False


def rotera(idag=None, dry=False):
    with open(LAS, encoding='utf-8') as f:
        las = json.load(f)
    if las.get('pin_lage') == 'aterstalld' or not las.get('pin_hash'):
        return None
    try:
        d0 = date.fromisoformat(las.get('pin_datum', ''))
    except (ValueError, TypeError):
        print('Ogiltigt PIN-datum; ingen påminnelse skickad.')
        return None
    idag = idag or date.today()
    if idag < bytesdatum(d0) or las.get('rotation_pamind') == str(d0):
        return None
    if dry:
        return {'paminnelse': True}
    if not _mejla('Dags att byta PIN - Mitt Maskinkok',
                  'Hej! Det har gått två kalendermånader sedan PIN-koden ändrades. '
                  'Vid nästa upplåsning ber sidan dig välja en ny kod. '
                  'Ingen kod byts automatiskt eller skickas via mejl.'):
        return None
    las['rotation_pamind'] = str(d0)
    with open(LAS, 'w', encoding='utf-8') as f:
        json.dump(las, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('Påminnelse skickad. PIN-koden är oförändrad.')
    return True


if __name__ == '__main__':
    rotera()
