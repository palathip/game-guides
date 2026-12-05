"""Optional blocks: boss / branch / endings, section routes, map callouts, tick tables and chapter_mode "stage"."""
import copy, struct, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build


def guide():
    return {
        'game': 'g', 'title': 't', 'heading': 'h', 'storage_key': 'g:', 'images': 'files', 'chapter_mode': 'stage',
        'types': {'K': {'label': 'Key', 'short': 'K', 'color': '#facc15'}},
        'picker': [{'title': 'a', 'style': 'main', 'items': [{'id': 's1', 'short': '01'}, {'id': 's2', 'short': '02'}, {'id': 's3', 'short': '03'}]}],
        'sections': [
            {'id': 's1', 'kind': 'chapter', 'title': '01 – One', 'items': [{'key': 'k1', 'type': 'K', 'where': 'x'}],
             'maps': [{'file': 'img/a.png', 'caption': 'Shot', 'callouts': [{'n': 1, 'x': 10, 'y': 20.5, 'text': 'Crate'}, {'n': 2, 'x': 90, 'y': 80}]}],
             'blocks': [{'boss': {'name': 'Big Bot', 'phases': [{'label': 'Phase 1', 'moves': ['<b>Laser</b>'], 'steps': ['Jump']}], 'note': 'Tip'}}]},
            {'id': 's2', 'kind': 'chapter', 'title': '02 – Two', 'routes': ['Good'], 'items': []},
            {'id': 's3', 'kind': 'chapter', 'title': '03 – Three', 'routes': ['Bad'], 'items': []},
            {'id': 'ref', 'kind': 'page', 'title': 'Ref', 'blocks': [
                {'branch': {'choices': [{'at': 's1', 'options': [{'label': 'Spare', 'result': 'Good'}, {'label': 'Kill', 'result': 'Bad', 'locked_until': 'first clear'}]}],
                            'routes': [{'name': 'Good', 'sections': ['s1', 's2']}, {'name': 'Bad', 'sections': ['s1', 's3']}]}},
                {'endings': [{'name': 'A', 'how': 'Route <b>Good</b>', 'text': 'Secret A'}]},
                {'table': {'head': ['Name', 'How'], 'rows': [['Ach 1', 'x'], ['Ach 2', 'y']], 'keys': ['ach-1', 'ach-2']}},
            ]},
        ],
    }


def png(path, w, h):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + struct.pack('>I', 13) + b'IHDR' + struct.pack('>II', w, h) + b'\x08\x02\x00\x00\x00' + b'\x00' * 4)


class BlocksTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.base = Path(self.tmp.name)
        png(self.base / 'img/a.png', 400, 200)

    def tearDown(self): self.tmp.cleanup()

    def test_valid_and_rendered(self):
        d = guide()
        self.assertEqual(build.validate(d), [])
        page, _ = build.render(d, self.base)
        self.assertEqual(build.guard(page), [])
        for s in ('class="boss"', 'Phase 1', '<b>Laser</b>', 'class="br"', 'href="#s2"', '🔒', 'class="ends"', 'class="enc" inert',
                  'data-k="ach-1"', 'class="tck"', 'class="pins"', 'left:10%;top:20.5%', 'class="pinl"', 'class="rtf"', 'data-r="Good"',
                  'class="rts"', '.boss{', 'enb'):
            self.assertIn(s, page)
        self.assertNotIn('Verse', page.split('<main>')[1])
        self.assertIn('เลือกด่าน', page)

    def test_unused_features_add_nothing(self):
        d = guide(); d.pop('chapter_mode')
        d['sections'] = [{'id': 's1', 'kind': 'chapter', 'title': '01', 'verses': 2, 'items': []}]
        d['picker'] = [{'title': 'a', 'style': 'main', 'items': [{'id': 's1', 'short': '1'}]}]
        page, _ = build.render(d, self.base)
        for s in ('.boss{', 'rtf', 'enb', 'data-r='):
            self.assertNotIn(s, page)
        self.assertIn('2 Verse', page)

    def test_errors(self):
        cases = []
        d = guide(); d['sections'][3]['blocks'][0]['branch']['routes'][0]['sections'].append('nope'); cases.append((d, 'section nope not found'))
        d = guide(); d['sections'][0]['maps'][0]['callouts'][0]['x'] = 120; cases.append((d, 'callouts'))
        d = guide(); d['sections'][3]['blocks'][2]['table']['keys'] = ['k1', 'ach-2']; cases.append((d, 'duplicate key k1'))
        d = guide(); d['sections'][3]['blocks'][2]['table']['keys'] = ['ach-1']; cases.append((d, 'one per row'))
        d = guide(); d['sections'][3]['blocks'][1]['endings'][0]['text'] = '<script>x</script>'; cases.append((d, 'not allowed'))
        d = guide(); d['sections'][1]['routes'] = ['a|b']; cases.append((d, 'routes'))
        d = guide(); d['chapter_mode'] = 'x'; cases.append((d, 'chapter_mode'))
        d = guide(); d.pop('chapter_mode'); cases.append((d, 'verses'))
        for d, msg in cases:
            with self.subTest(msg=msg):
                self.assertTrue(any(msg in e for e in build.validate(d)), build.validate(d))


if __name__ == '__main__':
    unittest.main()
