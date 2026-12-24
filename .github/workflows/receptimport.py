# ============================================================
# PLATS: /.github/workflows/receptimport.py
# 🌐📷 RECEPTROBOTEN (ägarens order 2026-12-24: "Recept från länk
#    eller bilder ska konverteras till gram, och om receptet är på
#    engelska ska det konverteras till svenska"):
#    läser json/recept-import.json (jobb från adminpanelens
#    "Nytt recept → 🌐📷 Importera"):
#    · typ "lank" → hämtar receptsidan och läser JSON-LD (schema.org
#      Recipe) – fallback: synlig text
#    · typ "bild" → OCR:ar fotona i recept-inkorg/<mapp> (tesseract
#      swe+eng) och tolkar texten
#    · ALLT räknas om till GRAM: cups/oz/lb/tbsp/tsp/dl/msk → g via
#      densitetstabell, °F → °C. ENGELSKA översätts till svenska med
#      inbyggd ordlista (ingredienser + instruktionsfraser).
#    · Resultatet = UTKAST i json/recept-utkast.json i samma text-
#      format som "Nytt recept"-textfältet (rubrik + Ingredienser +
#      Gör så här) → ägaren klistrar in, analyserar och sparar.
#    Klara/fel jobb tas ur kön (fel hamnar som status "fel" i
#    utkast-listan). Max 5 jobb per körning.
# Körs av recept-import.yml (push till kön + recept-inkorg + manuellt).
# Kräver pillow (+ pytesseract & tesseract för bildjobben).
# ============================================================
import html as htmlmod
import io
import json
import os
import re
import urllib.request

from PIL import Image, ImageOps

try:
    import pytesseract
    OCR_OK = True
except ImportError:
    OCR_OK = False

IMPORT_FIL = 'json/recept-import.json'
UTKAST_FIL = 'json/recept-utkast.json'
MAX_PER_KORNING = 5
OMSLAG_BREDD = 1500          # OCR skalar upp små foton till minst denna bredd

# ---------------- enheter ----------------
BRÅK = {'½': 0.5, '¼': 0.25, '¾': 0.75, '⅓': 1 / 3, '⅔': 2 / 3,
        '⅛': 0.125, '⅜': 0.375, '⅝': 0.625, '⅞': 0.875,
        '⅕': 0.2, '⅖': 0.4, '⅗': 0.6, '⅘': 0.8, '⅙': 1 / 6, '⅚': 5 / 6}

ENHET_ML = {'cup': 240, 'cups': 240, 'kopp': 240, 'koppar': 240,
            'tbsp': 15, 'tbs': 15, 'tablespoon': 15, 'tablespoons': 15,
            'msk': 15, 'matsked': 15, 'matskedar': 15,
            'tsp': 5, 'teaspoon': 5, 'teaspoons': 5,
            'tsk': 5, 'tesked': 5, 'teskedar': 5,
            'dl': 100, 'deciliter': 100,
            'ml': 1, 'milliliter': 1, 'l': 1000, 'liter': 1000,
            'krm': 1, 'kryddmatt': 1, 'kryddmått': 1,
            'fl oz': 29.6, 'fluid ounce': 29.6, 'fluid ounces': 29.6,
            'pint': 473, 'quart': 946, 'gallon': 3785}

ENHET_G = {'g': 1, 'gram': 1, 'grams': 1, 'kg': 1000, 'kilogram': 1000,
           'mg': 0.001,
           'oz': 28.35, 'ounce': 28.35, 'ounces': 28.35, 'oz.': 28.35,
           'lb': 453.6, 'lbs': 453.6, 'pound': 453.6, 'pounds': 453.6}

# densitet g/ml (nyckelord → g/ml; EN & SV blandat)
DENSITET = [
    (('vetemjöl', 'flour', 'mjöl', 'meel'), 0.60),
    (('fullkorn', 'whole wheat', 'rye', 'råg'), 0.55),
    (('almond', 'mandelmjöl', 'mandel'), 0.50),
    (('kokosmjöl', 'coconut flour'), 0.45),
    (('sugar', 'socker', 'strösocker', 'farin'), 0.90),
    (('florsocker', 'powdered', 'confectioner', 'icing'), 0.60),
    (('smör', 'butter'), 0.95),
    (('olja', 'oil'), 0.92),
    (('mjölk', 'milk'), 1.04),
    (('vatten', 'water'), 1.00),
    (('grädde', 'cream'), 1.00),
    (('yoghurt', 'yogurt', 'yogurt'), 1.05),
    (('honung', 'honey'), 1.40),
    (('sirap', 'syrup'), 1.40),
    (('kakao', 'cocoa'), 0.60),
    (('havregryn', 'oats', 'oat'), 0.35),
    (('ris', 'rice'), 0.85),
    (('chokladbitar', 'chocolate chips', 'choc chips'), 0.70),
    (('nötter', 'nuts', 'walnut', 'valnöt', 'pecan', 'almond'), 0.50),
    (('ost', 'cheese'), 0.60),
    (('ströbröd', 'bread crumb', 'breadcrumb', 'panko'), 0.50),
    (('maizena', 'cornstarch', 'corn starch'), 0.55),
    (('bakpulver', 'baking powder'), 0.80),
    (('bikarbonat', 'baking soda', 'soda'), 0.80),
    (('salt',), 1.20),
    (('jäst', 'yeast'), 0.65),
    (('kanel', 'cinnamon'), 0.50),
    (('kardemumma', 'cardamom'), 0.50),
    (('vanilj', 'vanilla'), 0.85),
    (('jordnötssmör', 'peanut butter'), 1.05),
    (('kärnmjölk', 'buttermilk'), 1.03),
    (('buljong', 'broth', 'stock'), 1.00),
]
DENS_FALBACK = 1.00          # okänd ingrediens ~ vattendensitet

STYCK_ENHETER = {'st': 1, 'stycken': 1, 'pieces': 1, 'piece': 1,
                 'can': 1, 'cans': 1, 'burk': 1, 'burkar': 1,
                 'clove': 1, 'cloves': 1, 'klyftor': 1, 'klyfta': 1,
                 'slice': 1, 'slices': 1, 'skiva': 1, 'skivor': 1}

# ---------------- översättning EN → SV ----------------
# flerordfraser FÖRE enkelord (sorteras på längd), \b-ankrade, case bevaras
FRASER = [
    # ingrediensfraser
    ('all-purpose flour', 'vetemjöl'), ('all purpose flour', 'vetemjöl'),
    ('bread flour', 'vetemjöl'), ('plain flour', 'vetemjöl'),
    ('whole wheat flour', 'fullkornsmjöl'), ('wholemeal flour', 'fullkornsmjöl'),
    ('rye flour', 'rågmjöl'), ('almond flour', 'mandelmjöl'),
    ('coconut flour', 'kokosmjöl'), ('cornmeal', 'majsmjöl'),
    ('corn starch', 'maizena'), ('cornstarch', 'maizena'),
    ('granulated sugar', 'strösocker'), ('caster sugar', 'finströsocker'),
    ('brown sugar', 'farin'), ('powdered sugar', 'florsocker'),
    ("confectioners' sugar", 'florsocker'), ('confectioners sugar', 'florsocker'),
    ('icing sugar', 'florsocker'), ('white sugar', 'strösocker'),
    ('baking powder', 'bakpulver'), ('baking soda', 'bikarbonat'),
    ('active dry yeast', 'torrjäst'), ('instant yeast', 'snabbjäst'),
    ('dry yeast', 'torrjäst'), ('fresh yeast', 'jäst'),
    ('vanilla extract', 'vaniljextrakt'), ('vanilla sugar', 'vaniljsocker'),
    ('cocoa powder', 'kakaopulver'), ('chocolate chips', 'chokladbitar'),
    ('dark chocolate', 'mörk choklad'), ('milk chocolate', 'mjölkchoklad'),
    ('olive oil', 'olivolja'), ('vegetable oil', 'rapsolja'),
    ('canola oil', 'rapsolja'), ('coconut oil', 'kokosolja'),
    ('heavy cream', 'vispgrädde'), ('whipping cream', 'vispgrädde'),
    ('double cream', 'vispgrädde'), ('sour cream', 'gräddfil'),
    ('buttermilk', 'kärnmjölk'), ('half-and-half', 'matlagningsgrädde'),
    ('cream cheese', 'philadelphiaost'),
    ('peanut butter', 'jordnötssmör'),
    ('maple syrup', 'lönnsirap'), ('golden syrup', 'sirap'),
    ('bread crumbs', 'ströbröd'), ('breadcrumbs', 'ströbröd'),
    ('rolled oats', 'havregryn'), ('old-fashioned oats', 'havregryn'),
    ('chicken broth', 'kycklingbuljong'), ('chicken stock', 'kycklingbuljong'),
    ('beef broth', 'nötköttbuljong'), ('vegetable broth', 'grönsaksbuljong'),
    ('tomato paste', 'tomatpuré'), ('tomato sauce', 'tomatsås'),
    ('tomatoes', 'tomater'), ('yellow onion', 'gul lök'),
    ('red onion', 'röd lök'), ('onions', 'lök'),
    ('garlic cloves', 'vitlöksklyftor'), ('garlic clove', 'vitlöksklyfta'),
    ('garlic', 'vitlök'), ('egg yolks', 'äggulor'), ('egg yolk', 'äggula'),
    ('egg whites', 'äggvitor'), ('egg white', 'äggvita'),
    ('large eggs', 'stora ägg'), ('large egg', 'stort ägg'),
    ('eggs', 'ägg'), ('lemon juice', 'citronsaft'),
    ('lemon zest', 'citronskal'), ('strawberries', 'jordgubbar'),
    ('blueberries', 'blåbär'), ('raspberries', 'hallon'),
    ('bananas', 'bananer'), ('apples', 'äpplen'),
    ('black pepper', 'svartpeppar'), ('ground black pepper', 'svartpeppar'),
    ('olive', 'oliv'), ('shredded cheese', 'riven ost'),
    ('grated cheese', 'riven ost'), ('parmesan cheese', 'parmesan'),
    ('mozzarella cheese', 'mozzarella'), ('protein powder', 'proteinpulver'),
    ('whey protein', 'proteinpulver'), ('ground beef', 'nötfärs'),
    ('ground turkey', 'kalkonfärs'), ('ground pork', 'fläskfärs'),
    ('soy sauce', 'sojasås'), ('fish sauce', 'fisksås'),
    ('sesame oil', 'sesamolja'), ('sesame seeds', 'sesamfrön'),
    ('sunflower seeds', 'solrosfrön'), ('pumpkin seeds', 'pumpakärnor'),
    ('raisins', 'rusin'), ('walnuts', 'valnötter'), ('almonds', 'mandel'),
    ('hazelnuts', 'hasselnötter'), ('cashews', 'cashewnötter'),
    ('sun-dried tomatoes', 'solntorkade tomater'), ('zucchini', 'squash'),
    ('bell pepper', 'paprika'), ('green onions', 'grönlök'),
    ('scallions', 'grönlök'), ('spring onions', 'grönlök'),
    ('cottage cheese', 'keso'), ('greek yogurt', 'grekisk yoghurt'),
    ('turkish yogurt', 'turkisk yoghurt'), ('skyr', 'skyr'),
    ('sea salt', 'havssalt'), ('kosher salt', 'salt'),
    ('table salt', 'salt'), ('warm water', 'ljummet vatten'),
    ('lukewarm water', 'ljummet vatten'), ('cold water', 'kallt vatten'),
    ('boiling water', 'kokande vatten'), ('hot water', 'hett vatten'),
    ('allspice', 'kryddpeppar'), ('ground ginger', 'ingefära'),
    ('fresh ginger', 'färsk ingefära'), ('nutmeg', 'muskot'),
    ('ground cloves', 'kryddnejlika'), ('cloves garlic', 'vitlöksklyftor'),
    ('chili powder', 'chilipulver'), ('paprika powder', 'paprikapulver'),
    ('dried thyme', 'torkad timjan'), ('dried oregano', 'torkad oregano'),
    ('fresh parsley', 'färsk persilja'), ('fresh dill', 'färsk dill'),
    ('brown sugar substitute', 'farin'),
    ('semolina', 'mannagryn'), ('quark', 'kvark'),
    ('crushed tomatoes', 'krossade tomater'), ('diced tomatoes', 'tärnade tomater'),
    ('tomato puree', 'tomatpuré'), ('wheat flour', 'vetemjöl'),
    ('softened', 'rumstempererat'), ('chopped', 'hackad'),
    ('sifted', 'siktad'), ('boiling', 'kokande'),
    # instruktionsfraser
    ('preheat the oven to', 'förvärm ugnen till'), ('preheat oven to', 'förvärm ugnen till'),
    ('preheat the oven', 'förvärm ugnen'), ('preheat', 'förvärm'),
    ('let it rise', 'låt jäsa'), ('let rise', 'låt jäsa'),
    ('let it rest', 'låt vila'), ('let rest', 'låt vila'),
    ('let it cool', 'låt svalna'), ('let cool', 'låt svalna'),
    ('room temperature', 'rumstemperatur'), ('at room temp', 'i rumstemperatur'),
    ('baking sheet', 'bakplåt'), ('baking tray', 'bakplåt'),
    ('baking paper', 'bakplåtspapper'), ('parchment paper', 'bakplåtspaper'),
    ('greased', 'smord'), ('lightly greased', 'lätt smord'),
    ('grease', 'smörj'), ('line a', 'klä en'), ('lined with', 'klädd med'),
    ('knead the dough', 'knåda degen'), ('knead', 'knåda'),
    ('the dough', 'degen'), ('dough', 'deg'),
    ('stir in the', 'rör ner'), ('stir in', 'rör ner'),
    ('stir occasionally', 'rör om då och då'), ('stir', 'rör'),
    ('whisk together', 'vispa ihop'), ('whisk', 'vispa'),
    ('beat in', 'vispa ner'), ('beat', 'vispa'),
    ('fold in', 'vika ner'), ('fold', 'vika'),
    ('mix together', 'blanda ihop'), ('mix well', 'blanda väl'),
    ('mix', 'blanda'), ('combine', 'blanda ihop'),
    ('add the', 'tillsätt'), ('add', 'tillsätt'),
    ('pour into', 'häll i'), ('pour the', 'häll i'), ('pour', 'häll'),
    ('melt the', 'smält'), ('melt', 'smält'), ('melted', 'smält'),
    ('bake for', 'grädda i'), ('bake in', 'grädda i'), ('bake', 'grädda'),
    ('baked', 'gräddat'), ('roast', 'rosta'), ('toast', 'rosta'),
    ('until golden brown', 'tills gyllenbrunt'), ('until golden', 'tills gyllene'),
    ('until smooth', 'tills slätt'), ('until combined', 'tills blandat'),
    ('until', 'tills'), ('meanwhile', 'under tiden'),
    ('remove from the oven', 'ta ur ugnen'), ('remove from', 'ta ur'),
    ('remove', 'ta bort'), ('place in', 'lägg i'), ('place on', 'lägg på'),
    ('place', 'placera'), ('put in', 'lägg i'), ('put the', 'lägg'),
    ('cover with', 'täck med'), ('cover', 'täck'),
    ('plastic wrap', 'matfilm'), ('cling film', 'matfilm'),
    ('towel', 'handduk'), ('slice', 'skär'), ('chop', 'hacka'),
    ('finely chopped', 'fint hackad'), ('finely', 'fint'),
    ('diced', 'tärnad'), ('grated', 'riven'), ('shredded', 'riven'),
    ('sprinkle', 'strö över'), ('dust', 'strö'),
    ('drizzle', 'ringla över'), ('serve', 'servera'),
    ('serve immediately', 'servera direkt'), ('enjoy', 'njut'),
    ('set aside', 'ställ åt sidan'), ('aside', 'åt sidan'),
    ('chill', 'ställ kallt'), ('refrigerate', 'ställ i kylskåpet'),
    ('freezer', 'frys'), ('oven', 'ugn'), ('pan', 'panna'),
    ('saucepan', 'kastrull'), ('skillet', 'stekpanna'),
    ('bowl', 'skål'), ('large bowl', 'stor skål'),
    ('minutes', 'minuter'), ('minute', 'minut'),
    ('hours', 'timmar'), ('hour', 'timme'),
    ('overnight', 'över natten'), ('degrees', 'grader'),
    ('Fahrenheit', 'Fahrenheit'), ('pinch', 'nypa'),
    ('it', 'den'), ('and', 'och'), ('or', 'eller'), ('into', 'i'),
    ('in', 'i'), ('with', 'med'), ('over', 'över'), ('then', 'sedan'),
    ('to taste', 'efter smak'), ('taste', 'smak'),
    ('season', 'krydda'), ('warm', 'ljummen'), ('lukewarm', 'ljummet'),
    ('large', 'stor'), ('medium', 'mellanstor'), ('small', 'liten'),
    ('packet', 'påse'), ('packets', 'påsar'),
    ('the', ''), ('of', ''), ('a ', ''),
    # enskilda ingrediensord (efter alla flerordsfraser ovan)
    ('sugar', 'socker'), ('butter', 'smör'), ('flour', 'vetemjöl'),
    ('milk', 'mjölk'), ('water', 'vatten'), ('oil', 'olja'),
    ('cream', 'grädde'), ('yogurt', 'yoghurt'), ('yoghurt', 'yoghurt'),
    ('honey', 'honung'), ('syrup', 'sirap'), ('cocoa', 'kakao'),
    ('oats', 'havregryn'), ('oat', 'havre'), ('rice', 'ris'),
    ('chocolate', 'choklad'), ('cheese', 'ost'), ('honey', 'honung'),
    ('vanilla', 'vanilj'), ('salt', 'salt'), ('egg', 'ägg'),
    ('tomato', 'tomat'), ('onion', 'lök'), ('potato', 'potatis'),
    ('carrot', 'morot'), ('carrots', 'morötter'), ('apple', 'äpple'),
    ('banana', 'banan'), ('lemon', 'citron'), ('orange', 'apelsin'),
    ('cinnamon', 'kanel'), ('cardamom', 'kardemumma'),
    ('ginger', 'ingefära'), ('pepper', 'peppar'), ('spinach', 'spinat'),
    ('chicken', 'kyckling'), ('salmon', 'lax'), ('fish', 'fisk'),
    ('bacon', 'bacon'), ('sausage', 'korv'), ('yeast', 'jäst'),
    ('mushrooms', 'champinjoner'), ('mushroom', 'champinjon'),
    ('berries', 'bär'), ('juice', 'saft'), ('juice', 'saft'),
]

FRASER_RE = [re.compile(r'\b' + re.escape(en) + r'\b', re.I) for en, _ in FRASER]

SV_ORD = ('smör', 'mjölk', 'vetemjöl', 'socker', 'grädda', 'blanda', 'tillsätt',
          'jäsa', 'knåda', 'och', 'med', 'för', 'till', 'deg', 'ugn', 'ägg')

SKRÄP = re.compile(
    r'^(print|servings|yield|prep time|cook time|total time|additional time|rest time|'
    r'course|cuisine|keyword|keywords|diet|difficulty|author|calories|nutrition|'
    r'rate this|pin (this|recipe)|save recipe|jump to|advertisement|ads?|share this|'
    r'reviews?|comments?|leave a comment|subscribe|newsletter|follow|facebook|instagram|'
    r'pinterest|youtube|www\.|http|amazon|as an amazon associate|all rights reserved|'
    r'©|page \d|recipe by|source:|related|you may also like|more recipes|'
    r'\d+ (?:comments|shares|likes))\b', re.I)


def las_json(vag, reserv):
    try:
        with open(vag, encoding='utf-8') as f:
            d = json.load(f)
            if isinstance(d, dict):
                return d
    except Exception:
        pass
    return reserv


def tal(s):
    """'1 1/2', '½', '2-3', '2 to 3', '1,5' → float eller None."""
    if not s:
        return None
    s = s.strip().lower().replace(',', '.')
    for u, d in BRÅK.items():
        s = s.replace(u, ' %.4f ' % d)
    m = re.match(r'^(\d+(?:\.\d+)?)[\s\-–—]+(?:to[\s\-–—]+)?(\d+(?:\.\d+)?)$', s)
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2
    total = 0.0
    for d in s.split():
        if '/' in d:
            a, _, b = d.partition('/')
            try:
                total += float(a) / float(b or 1)
            except (ValueError, ZeroDivisionError):
                pass
        else:
            try:
                total += float(d)
            except ValueError:
                pass
    return total if total > 0 else None


def gramtxt(g):
    if g >= 100:
        g = round(g / 5) * 5
    elif g >= 10:
        g = round(g)
    else:
        g = round(g * 2) / 2
    if g == int(g):
        return str(int(g))
    return ('%.1f' % g).replace('.', ',')


def densitet(namn):
    low = ' ' + namn.lower() + ' '
    for nycklar, d in DENSITET:
        for k in nycklar:
            if k in low:
                return d
    return DENS_FALBACK


def ar_svenska(t):
    if re.search(r'\bingredienser\b', t, re.I):
        return True
    hits = sum(1 for w in SV_ORD if re.search(r'\b' + w + r'\b', t, re.I))
    return hits >= 2


def oversatt(text, sv=None):
    if sv is None:
        sv = ar_svenska(text)
    if not sv:
        for (en, svv), rex in zip(FRASER, FRASER_RE):
            text = rex.sub(lambda m, _s=svv: (_s[:1].upper() + _s[1:]) if m.group(0)[:1].isupper() and _s else _s, text)
        text = re.sub(r'\bthe\b\s*', '', text, flags=re.I)
        text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()


def konvertera_mangd(qty, enhet, namn):
    """antal + enhet + namn → 'X g namn' (eller None om inget att räkna om)."""
    g = None
    if enhet in ENHET_G:
        g = qty * ENHET_G[enhet]
    elif enhet in ENHET_ML:
        g = qty * ENHET_ML[enhet] * densitet(namn)
    elif enhet == 'stick' and ('butter' in namn.lower() or 'smör' in namn.lower()):
        g = qty * 113
    if g is None:
        return None
    return '%s g %s' % (gramtxt(g), namn)


def _rens_namn(n):
    n = n.strip().strip(',').strip()
    n = re.sub(r'^of\s+', '', n, flags=re.I)
    return n


def tolka_ingrediens(rad, sv):
    """En ingrediensrad → konverterad/översatt sträng (eller None)."""
    rad = rad.strip().rstrip(';')
    if not rad:
        return None
    beskr = ''
    if ',' in rad:
        huvud, beskr = rad.split(',', 1)
        rad = huvud.strip()
        beskr = beskr.strip()
    m = re.match(r'^([\d½¼¾⅙⅛⅖⅗⅘⅔⅕⅚][\d.,\s/½¼¾⅙⅛⅖⅗⅘⅔⅕⅚\-–—]*(?:\s*to\s*[\d\s./]+)?)\s*([A-Za-zåäö.]+)\s+(.+)$', rad)
    if m:
        qty = tal(m.group(1))
        ordet = m.group(2).lower().rstrip('.')
        rest = _rens_namn(m.group(3))
        if qty is not None:
            enhet = ordet
            omv = konvertera_mangd(qty, enhet, rest)
            if omv:
                return oversatt(omv, sv) + (', ' + oversatt(beskr, sv) if beskr else '')
            if enhet in STYCK_ENHETER:
                return oversatt(('%d %s %s' % (round(qty), enhet, rest)), sv) + \
                       (', ' + oversatt(beskr, sv) if beskr else '')
            # okänd "enhet" (t.ex. "2 stora ägg") → antal + översatt namn
            return ('%s %s' % (gramtxt(qty) if qty != int(qty) else int(qty),
                               oversatt(ordet + ' ' + rest, sv))).strip() + \
                   (', ' + oversatt(beskr, sv) if beskr else '')
    # ingen mängd ("Salt to taste", "For the glaze:") → översätt som den är
    return oversatt(rad, sv) + (', ' + oversatt(beskr, sv) if beskr else '')


def _temp_byt(m):
    f = float(m.group(1))
    c = round((f - 32) / 1.8 / 5) * 5
    return '%d°C' % c


def konvertera_steg(steg, sv):
    """Stegråd: nummer bort, °F→°C, cups/oz i texten → gram, översätt."""
    s = re.sub(r'^\s*(?:steg\s*)?(\d+)[.:)\-–]\s*', '', steg.strip())
    s = re.sub(r'\b(\d{2,3})\s*(?:degrees\s+)?°?\s*F\b(?!\w)', _temp_byt, s, flags=re.I)
    s = re.sub(r'\b(\d{2,3})\s*degrees\s+Fahrenheit\b', _temp_byt, s, flags=re.I)

    def _vol(m):
        qty = tal(m.group(1))
        unit = m.group(2).lower()
        namn = _rens_namn(m.group(3))
        if qty is None:
            return m.group(0)
        omv = konvertera_mangd(qty, unit, namn)
        if omv:
            return oversatt(omv, sv)
        return m.group(0)

    s = re.sub(
        r'\b([\d½¼¾⅙⅛⅖⅗⅘⅔⅕⅚][\d.,\s/½¼¾⅙⅛⅖⅗⅘⅔⅕⅚\-–—]*(?:\s*to\s*[\d\s./]+)?)\s*'
        r'(cups?|tablespoons?|tbsps?|teaspoons?|tsps?|ounces?|oz|pounds?|lbs?|grams?|kilograms?|ml|liters?|dl)\b\s*'
        r'(?:of\s+)?'
        r'([a-zåäö][a-zåäö\'\-]*(?:\s+(?!with\b|and\b|until\b|in\b|into\b|to\b|then\b|for\b|on\b|over\b|before\b|after\b|until\b)'
        r'[a-zåäö][a-zåäö\'\-]*){0,3})',
        _vol, s, flags=re.I)
    return oversatt(s, sv)


ING_HDR = re.compile(r'^(ingredienser|ingredients|what you.?ll need|you.?ll need|need)$', re.I)
STEG_HDR = re.compile(r'^(gör så här|gor sa har|gör såhär|instructions?|instruction|method|directions?|steps?|tillagning|framställning|preparation|preparations?|how to make|how to bake|procedure)$', re.I)
NUM_STEG = re.compile(r'^\s*(?:steg\s*)?(\d+)[.:)\-–]')


def tolka_text(text, kalla):
    """Fri text (OCR eller HTML-fallback) → {namn, ings, steg, meta}."""
    rader = [htmlmod.unescape(r.strip()) for r in re.split(r'\r?\n', text)]
    rader = [r for r in rader if r and not SKRÄP.match(r)]
    sv = ar_svenska('\n'.join(rader[:200]))
    namn, ings, steg, meta = None, [], [], []
    sektion = 'annat'
    for r in rader:
        low = r.rstrip(':').strip().lower()
        if ING_HDR.match(low) and len(low) < 40:
            sektion = 'ing'
            continue
        if STEG_HDR.match(low) and len(low) < 40:
            sektion = 'steg'
            continue
        if sektion == 'annat':
            if namn is None and 3 < len(r) < 90 and not NUM_STEG.match(r):
                namn = r
            elif len(meta) < 6:
                meta.append(r)
        elif sektion == 'ing':
            tolk = tolka_ingrediens(r, sv)
            if tolk:
                ings.append(tolk)
        elif sektion == 'steg':
            s = konvertera_steg(r, sv)
            if s:
                steg.append(s)
    if not ings and not steg:
        # rubriker saknades (OCR) → klassificera på radform
        for r in rader:
            if NUM_STEG.match(r):
                steg.append(konvertera_steg(r, sv))
            elif re.match(r'^[\d½¼¾⅙⅛⅖⅗⅘⅔⅕⅚]\s*[\d.,\s/]*\s*[a-zåäö.]+\s', r, re.I):
                tolk = tolka_ingrediens(r, sv)
                if tolk:
                    ings.append(tolk)
    return {'namn': namn or 'Importert recept', 'ings': ings, 'steg': steg,
            'meta': meta, 'sv': sv}


def hamta_url(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=30).read()
        return data.decode('utf-8', 'replace')
    except Exception as e:
        print('  ✗ %s: %s' % (url, e))
        return None


def recept_ur_jsonld(html_text):
    """Plocka schema.org Recipe ur JSON-LD (även @graph / listor)."""
    recept = None
    for m in re.finditer(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
                         html_text, re.S | re.I):
        try:
            d = json.loads(m.group(1).strip())
        except Exception:
            continue
        noder = []
        if isinstance(d, list):
            noder = d
        elif isinstance(d, dict):
            noder = [d] + (d.get('@graph') or [])
        for n in noder:
            if not isinstance(n, dict):
                continue
            typ = n.get('@type', '')
            typer = typ if isinstance(typ, list) else [typ]
            if any('recipe' in str(t).lower() for t in typer):
                recept = n
                break
        if recept:
            break
    if not recept:
        return None
    namn = str(recept.get('name') or '').strip()
    ings = []
    for i in recept.get('recipeIngredient') or recept.get('ingredients') or []:
        if isinstance(i, str) and i.strip():
            ings.append(i.strip())
    steg = []

    def steg_ur(el):
        if isinstance(el, str) and el.strip():
            steg.append(el.strip())
        elif isinstance(el, dict):
            if el.get('text'):
                steg.append(str(el['text']).strip())
            elif el.get('itemListElement'):
                for x in el['itemListElement']:
                    steg_ur(x)

    for s in recept.get('recipeInstructions') or recept.get('instructions') or []:
        steg_ur(s)
    meta = []
    if recept.get('recipeYield'):
        meta.append('Portioner: %s' % str(recept['recipeYield']).strip())
    tt = str(recept.get('totalTime') or '')
    m = re.match(r'^PT(?:(\d+)H)?(?:(\d+)M)?$', tt)
    if m:
        delar = []
        if m.group(1):
            delar.append(m.group(1) + ' h')
        if m.group(2):
            delar.append(m.group(2) + ' min')
        if delar:
            meta.append('Totaltid: ' + ' '.join(delar))
    return {'namn': namn, 'ings': ings, 'steg': steg, 'meta': meta}


def html_till_text(html_text):
    t = re.sub(r'<(script|style|noscript)[^>]*>.*?</\1>', ' ', html_text, flags=re.S | re.I)
    t = re.sub(r'<br\s*/?>|</p>|</li>|</h[1-6]>|</div>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = htmlmod.unescape(t)
    t = re.sub(r'[ \t]{2,}', ' ', t)
    return '\n'.join(x.strip() for x in t.split('\n') if x.strip())


def bygg_utkast_text(namn, ings, steg, meta):
    rader = [namn.strip()]
    meta_rad = ' · '.join(meta)
    if meta_rad and len(meta_rad) < 160:
        rader.append(meta_rad)
    rader.append('')
    rader.append('Ingredienser')
    rader += ings
    rader.append('')
    rader.append('Gör så här')
    for i, s in enumerate(steg, 1):
        rader.append('%d. %s' % (i, s))
    return '\n'.join(rader)


def ocr_mapp(mapp):
    """OCR:ar bildfilerna i mappen → sammanhängande text."""
    if not OCR_OK:
        return None, 'tesseract/pytesseract saknas i miljön'
    if not os.path.isdir(mapp):
        return None, 'bildmappen saknas: %s' % mapp
    filer = sorted(f for f in os.listdir(mapp)
                   if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp')))
    if not filer:
        return None, 'inga bildfiler i %s' % mapp
    texter = []
    for f in filer:
        try:
            im = Image.open(os.path.join(mapp, f))
            im = ImageOps.exif_transpose(im).convert('RGB')
            if im.width < OMSLAG_BREDD:
                skala = OMSLAG_BREDD / im.width
                im = im.resize((int(im.width * skala), int(im.height * skala)), Image.LANCZOS)
            t = pytesseract.image_to_string(im, lang='swe+eng')
            if t and t.strip():
                texter.append(t.strip())
        except Exception as e:
            print('  ✗ OCR %s: %s' % (f, e))
    if not texter:
        return None, 'OCR gav ingen text'
    return '\n'.join(texter), None


def bearbeta_jobb(jobb):
    """Ett jobb → utkast-post (status klar/fel)."""
    id_ = jobb.get('id') or ('J%d' % int(os.urandom(4).hex(), 16))
    typ = jobb.get('typ')
    kalla = ''
    recept = None
    fel = None
    if typ == 'lank':
        url = str(jobb.get('url') or '')
        kalla = url
        page = hamta_url(url) if re.match(r'^https?://', url) else None
        if not page:
            fel = 'Kunde inte hämta sidan (fel url eller nätverk)'
        else:
            recept = recept_ur_jsonld(page)
            if recept and not (recept['ings'] or recept['steg']):
                recept = None
            if recept is None:
                text = html_till_text(page)
                if text:
                    recept = tolka_text(text, url)
                if recept and not (recept['ings'] or recept['steg']):
                    recept = None
            if recept is None:
                fel = 'Hittade inget recept på sidan (varken JSON-LD eller tolkbar text)'
    elif typ == 'bild':
        mapp = str(jobb.get('mapp') or '')
        kalla = 'foto: ' + mapp
        text, fel2 = ocr_mapp(mapp)
        if text is None:
            fel = fel2
        else:
            recept = tolka_text(text, kalla)
            if recept and not (recept['ings'] or recept['steg']):
                fel = 'OCR-texten innehöll inget tolkbart recept (ingredienser/steg hittades ej)'
                recept = None
    else:
        fel = 'Okänd jobtyp: %s' % typ

    if recept is None:
        return {'id': id_, 'datum': jobb.get('datum') or '', 'kalla': kalla,
                'status': 'fel', 'fel': fel or 'Okänt fel'}
    sv_arv = recept.get('sv')
    if sv_arv is None:   # JSON-LD-vägen: gissa språk på innehållet
        sv_arv = ar_svenska('\n'.join([recept['namn']] + recept['ings'] + recept['steg']))
    # ings/steg är orå – kör igenom samma omvandling
    ings = []
    osakra = 0
    for r in recept['ings']:
        tolk = tolka_ingrediens(r, sv_arv)
        if tolk:
            m_g = re.match(r'^[\d.,]+\s*g\s+(.+)$', tolk)
            if m_g and densitet(m_g.group(1)) == DENS_FALBACK:
                osakra += 1
            ings.append(tolk)
    steg = [konvertera_steg(s, sv_arv) for s in recept['steg'] if s.strip()]
    text = bygg_utkast_text(oversatt(recept['namn'], sv_arv), ings, steg, recept.get('meta') or [])
    anteck = []
    if not sv_arv:
        anteck.append('Engelskt recept – översatt automatiskt (kontrollera orden)')
    if osakra:
        anteck.append('%d ingrediens(er) räknades med vattendensitet – kontrollera grammen' % osakra)
    return {'id': id_, 'datum': jobb.get('datum') or '', 'kalla': kalla,
            'namn': oversatt(recept['namn'], sv_arv), 'status': 'klar',
            'text': text, 'anteckning': ' · '.join(anteck)}


def main():
    import_data = las_json(IMPORT_FIL, {'jobb': []})
    jobb_lista = import_data.get('jobb') or []
    if not jobb_lista:
        print('📥 Import-kön tom – inget att göra.')
        return
    print('📥 Receptroboten: %d jobb (max %d per körning)' % (len(jobb_lista), MAX_PER_KORNING))
    utkast_data = las_json(UTKAST_FIL, {'utkast': []})
    utkast = utkast_data.get('utkast') or []
    klara = 0
    for jobb in jobb_lista[:MAX_PER_KORNING]:
        try:
            post = bearbeta_jobb(jobb)
        except Exception as e:
            post = {'id': str(jobb.get('id') or ''), 'datum': jobb.get('datum') or '',
                    'kalla': str(jobb.get('url') or jobb.get('mapp') or ''),
                    'status': 'fel', 'fel': 'Robotfel: %s' % e}
        print('  · %s [%s] → %s' % (post.get('kalla', ''), post['status'],
                                    post.get('namn') or post.get('fel', '')))
        utkast.insert(0, post)
        klara += 1
    kvar = jobb_lista[MAX_PER_KORNING:]
    utkast_data['utkast'] = utkast
    import_data['jobb'] = kvar
    for vag, d in ((UTKAST_FIL, utkast_data), (IMPORT_FIL, import_data)):
        os.makedirs(os.path.dirname(vag) or '.', exist_ok=True)
        with open(vag, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    print('📥 Klara: %d · kvar i kön: %d · utkast totalt: %d' % (klara, len(kvar), len(utkast)))


if __name__ == '__main__':
    main()
