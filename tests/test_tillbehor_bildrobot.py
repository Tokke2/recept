"""Bildrobotens filhantering körs med en falsk bildgenerator (ingen AI-tjänst)."""
import importlib.util, json, os, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('robot', ROOT / '.github/workflows/tillbehor-bildrobot.py')
robot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(robot)

class BildrobotTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.prev = os.getcwd(); os.chdir(self.temp.name)
        Path('json').mkdir(); self.products = [
            {'id':'one', 'namn':'Silikonform','kategori':'Bakning','beskrivning':'','bild':''},
            {'id':'two', 'namn':'Sked','bild':'https://example.org/image.jpg'},
            {'id':'three', 'namn':'Form','bild':''},
            {'id':'../../evil', 'namn':'Något','bild':''},
            {'id':'four', 'namn':'Pensel','bild':''},
        ]
        self.store()
    def tearDown(self):
        os.chdir(self.prev); self.temp.cleanup()
    def store(self):
        Path('json/tillbehor.json').write_text(json.dumps({'tillbehor':self.products}),encoding='utf-8')
    def make(self, p, dest):
        dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(b'fake-image')
    def test_idempotens_agarbild_konserveras_och_ko(self):
        original=Path('json/tillbehor.json').read_bytes()
        self.assertEqual(robot.main(self.make),2)
        self.assertEqual(Path('json/tillbehor.json').read_bytes(),original)
        d=json.loads(Path('json/tillbehor-bilder.json').read_text()); self.assertEqual(set(d['bilder']),{'one','three'})
        self.assertEqual(robot.main(self.make),1)
        self.assertEqual(robot.main(self.make),0)
        self.assertFalse(any('evil' in str(p) for p in Path('images').rglob('*')))
        self.products[0]['namn']='Annan silikonform';self.store()
        self.assertEqual(robot.main(self.make),1)
        self.assertEqual(json.loads(Path('json/tillbehor-bilder.json').read_text())['bilder']['one']['namn'],'Annan silikonform')
    def test_fel_hindrar_registrering(self):
        def broken(p,dest): raise RuntimeError('modell offline')
        with self.assertRaisesRegex(RuntimeError,'modell offline'): robot.main(broken)
        self.assertFalse(Path('json/tillbehor-bilder.json').exists())
    def test_validera_utan_att_falla_till_tom_lista(self):
        Path('json/tillbehor.json').write_text('{}')
        with self.assertRaises(ValueError): robot.main(self.make)
    def test_fast_namn_och_ingen_sida_eller_koplank_i_prompt(self):
        p={**self.products[0], 'lank':'https://example.org/secret'}
        self.assertIn('silicone loaf',robot.prompt(p))
        self.assertNotIn('example.org',robot.prompt(p))

if __name__=='__main__': unittest.main()
