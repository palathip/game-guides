"""Home catalog: card progress metadata must match each guide's data and build."""
import json, re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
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
