"""Home catalog: card progress metadata must match each guide's data and build."""
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
CARD = re.compile(r'<a data-slug="([^"]+)" data-key="([^"]+)" data-total="(\d+)" data-pf="([a-z ]+)"[^>]*href="([^"]+)"')


class HomeCatalogTests(unittest.TestCase):
    def test_card_key_and_total_match_guides(self):
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        cards = CARD.findall(home)
        self.assertEqual(len(cards), home.count('class="bdg"'))
        for slug, key, total, pf, href in cards:
            page = ROOT / href
            data = json.loads((page.parent / 'data.json').read_text(encoding='utf-8'))
            self.assertEqual(key, data['storage_key'], slug)
            boxes = len(re.findall(r'<input[^>]*type="checkbox"[^>]*data-k=', page.read_text(encoding='utf-8')))
            self.assertEqual(int(total), boxes, f'{slug}: update data-total in index.html')
            self.assertTrue(set(pf.split()) <= {'ns', 'ps', 'xb', 'pc', 'gba'}, slug)

    def test_catalog_pages_load_shared_script(self):
        for p, src in (('index.html', 'template/home.js'), ('controllers/index.html', '../template/home.js')):
            html = (ROOT / p).read_text(encoding='utf-8')
            self.assertIn(f'src="{src}"', html)
            for i in ('id="find"', 'id="cnt"', 'id="none"', 'id="reset"'):
                self.assertIn(i, html, p)

    def test_card_accent_matches_guide_accent(self):
        """Card --acl/--acd/--acf must be what build.py derives from the guide's data["accent"]."""
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        for tag in re.findall(r'<a data-slug="[^"]+"[^>]*>', home):
            href = re.search(r'href="([^"]+)"', tag).group(1)
            data = json.loads(((ROOT / href).parent / 'data.json').read_text(encoding='utf-8'))
            if 'accent' not in data:
                self.assertNotIn('--acl', tag, href); continue
            v = build.accent_vars(data['accent'])
            want = f'--acl:{v["light"]["blue"]};--acd:{v["dark"]["blue"]};--acf:{v["dark"]["fill"]}'
            self.assertIn(want, tag, f'{href}: re-copy accent vars into index.html')

    def test_accent_contrast(self):
        for d in sorted(ROOT.glob('guides/*/data.json')):
            seed = json.loads(d.read_text(encoding='utf-8')).get('accent')
            if not seed: continue
            v = build.accent_vars(seed)
            self.assertGreaterEqual(build._contrast(v['light']['blue'], '#ffffff'), 4.5, d)
            self.assertGreaterEqual(build._contrast(v['light']['blue'], '#f5f5f7'), 4.5, d)
            self.assertGreaterEqual(build._contrast(v['dark']['blue'], '#1c1c1e'), 7, d)
            self.assertGreaterEqual(build._contrast(v['dark']['fill'], v['dark']['on-blue']), 4.5, d)
