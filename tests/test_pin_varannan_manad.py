"""Testar påminnelse utan nätverk eller ändring av den riktiga låsfilen."""
import importlib.util
import json
import tempfile
from datetime import date
from pathlib import Path

spec = importlib.util.spec_from_file_location('pinrotation', '.github/workflows/pinrotation.py')
pin = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pin)
assert pin.bytesdatum(date(2026, 12, 31)) == date(2027, 2, 28)
assert pin.bytesdatum(date(2028, 12, 31)) == date(2029, 2, 28)
assert pin.bytesdatum(date(2027, 12, 31)) == date(2028, 2, 29)
assert pin.bytesdatum(date(2026, 1, 31)) == date(2026, 3, 31)
with tempfile.TemporaryDirectory() as d:
    path = Path(d) / 'las.json'
    pin.LAS = str(path)
    original = {'pin_hash': 'testhash', 'pin_datum': '2026-03-31', 'egen_pin': False}
    path.write_text(json.dumps(original))
    emails = []
    pin._mejla = lambda a, t: emails.append((a, t)) or True
    assert pin.rotera(date(2026, 5, 30)) is None
    assert not emails and json.loads(path.read_text()) == original
    assert pin.rotera(date(2026, 5, 31), dry=True) == {'paminnelse': True}
    assert pin.rotera(date(2026, 5, 31)) is True
    data = json.loads(path.read_text())
    assert data == dict(original, rotation_pamind='2026-03-31')
    assert len(emails) == 1 and 'testhash' not in str(emails)
    assert pin.rotera(date(2027, 1, 1)) is None and len(emails) == 1
    path.write_text(json.dumps(original))
    pin._mejla = lambda *a: False
    assert pin.rotera(date(2026, 5, 31)) is None
    assert json.loads(path.read_text()) == original
    original['pin_lage'] = 'aterstalld'
    path.write_text(json.dumps(original))
    assert pin.rotera(date(2027, 1, 1)) is None
    assert json.loads(path.read_text()) == original
print('PASS PIN-påminnelse: kalenderdatum, uteblivet mejl, engångsläge och oförändrad PIN')
