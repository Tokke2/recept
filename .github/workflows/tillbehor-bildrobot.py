"""Skapa AI-bildförslag lokalt på CPU, utan att ändra ägarens tillbehör.

Körs i GitHub Actions; produktinformationen skickas inte till en bildtjänst.
Resultatet är ett förslag som ägaren aktivt måste granska och välja.
"""
import hashlib
import json
import os
import re
from pathlib import Path

PRODUKTER = Path('json/tillbehor.json')
REGISTER = Path('json/tillbehor-bilder.json')
BILDER = Path('images/tillbehor')
MODEL = 'segmind/tiny-sd'
REVISION = 'cad0bd7495fa6c4bcca01b19a723dc91627fe84f'
MAX_BILDER = 2


def snapshot(product):
    return {key: str(product.get(key) or '') for key in ('namn', 'kategori', 'beskrivning')}


def bildnyckel(product):
    payload = json.dumps({'id': product['id'], **snapshot(product)}, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


def prompt(product):
    text = re.sub(r'[^\wåäöÅÄÖ ,.-]', ' ', ' '.join(snapshot(product).values()))[:400]
    lower = text.lower()
    if re.search(r'silikonform|bakform|brödform|brodform|loaf pan|bread pan', lower):
        subject = 'a generic rectangular silicone loaf baking pan on a kitchen counter'
    elif re.search(r'pensel|brush', lower):
        subject = 'a generic kitchen pastry brush on a kitchen counter'
    elif re.search(r'spatel|skrapa|scraper', lower):
        subject = 'a generic kitchen spatula on a kitchen counter'
    elif re.search(r'muffin', lower):
        subject = 'a generic muffin baking tray on a kitchen counter'
    else:
        subject = 'a generic kitchen utensil on a kitchen counter'
    return ('A simple editorial illustration of ' + subject +
            '. Soft natural daylight, clean neutral background, no lettering, no logo, '
            'no brand name, not a depiction of an exact commercial product. '
            'Product category reference: ' + text)


def las_register():
    if not REGISTER.exists():
        return {'bilder': {}}
    with REGISTER.open(encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get('bilder'), dict):
        raise ValueError('Bildregistret har fel format – avbryter utan ändringar.')
    return data


def kandidater(products, data):
    found = []
    for p in products:
        if not isinstance(p, dict) or not isinstance(p.get('id'), str):
            continue
        if not re.fullmatch(r'[a-zA-Z0-9_-]{1,80}', p['id']):
            continue
        if not isinstance(p.get('namn'), str) or not p['namn'].strip() or p.get('bild'):
            continue
        key = bildnyckel(p)
        previous = data['bilder'].get(p['id'], {})
        if isinstance(previous, dict) and previous.get('nyckel') == key and Path(previous.get('bild', '')).is_file():
            continue
        found.append(p)
    return found


def generator():
    import torch
    from diffusers import DiffusionPipeline
    torch.set_num_threads(2)
    pipe = DiffusionPipeline.from_pretrained(MODEL, revision=REVISION, torch_dtype=torch.float32, use_safetensors=False)
    pipe.to('cpu')
    pipe.enable_attention_slicing()
    def make(product, dest):
        with torch.inference_mode():
            result = pipe(prompt(product), negative_prompt='text, letters, logo, watermark, people', width=384, height=384,
                          num_inference_steps=16, guidance_scale=7.0).images[0]
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix('.tmp')
        result.convert('RGB').save(tmp, format='JPEG', quality=85, optimize=True)
        os.replace(tmp, dest)
    return make


def main(make=None):
    with PRODUKTER.open(encoding='utf-8') as f:
        source = json.load(f)
    if not isinstance(source, dict) or not isinstance(source.get('tillbehor'), list):
        raise ValueError('Tillbehörslistan har fel format – avbryter.')
    data = las_register()
    jobs = kandidater(source['tillbehor'], data)[:MAX_BILDER]
    if not jobs:
        print('Inga nya bildförslag behövs.')
        return 0
    if make is None:
        make = generator()
    BILDER.mkdir(parents=True, exist_ok=True)
    for p in jobs:
        key = bildnyckel(p)
        dest = BILDER / ('ai-' + key + '.jpg')
        make(p, dest)
        if not dest.is_file():
            raise RuntimeError('Ingen bild skapades; inget register uppdateras.')
        data['bilder'][p['id']] = {'nyckel': key, 'bild': str(dest), **snapshot(p)}
        # Spara efter varje lyckat förslag; ett senare fel kastar inte bort resultatet.
        REGISTER.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print('Bildförslag klart:', p['id'])
    return len(jobs)


if __name__ == '__main__':
    main()
