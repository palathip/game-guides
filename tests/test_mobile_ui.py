"""Phone UI hooks: search toggle, back-to-top, stacked-table logic reach every built page."""
import unittest
from pathlib import Path

import build

ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted(ROOT.glob('guides/*/*_TH.html')) + sorted(ROOT.glob('controllers/*/*_TH.html'))


class MobileUiTests(unittest.TestCase):
    def test_template_has_hooks(self):
        page = (ROOT / 'template' / 'page.html').read_text(encoding='utf-8')
        app = (ROOT / 'template' / 'app.js').read_text(encoding='utf-8')
        css = (ROOT / 'template' / 'style.css').read_text(encoding='utf-8')
        self.assertIn('id="qb"', page)
        self.assertIn('aria-controls="q"', page)
        self.assertIn('id="totop"', page)
        self.assertIn('to_top', build.UI)
        self.assertIn("classList.add('tc')", app)
        self.assertIn('table.tc td::before{content:attr(data-label)', css)

    def test_built_pages_are_current(self):
        self.assertTrue(PAGES)
        for p in PAGES:
            html = p.read_text(encoding='utf-8')
            with self.subTest(page=p.name):
                self.assertIn('id="qb"', html)
                self.assertIn('id="totop"', html)
                self.assertNotIn('{{ui.', html)
