#!/usr/bin/env python3
"""game-guides builder (Python stdlib only).
Usage:  python3 build.py guides/<game>/data.json [-o out.html]
        python3 build.py <game>            # same as guides/<game>/data.json
Default output: guides/<game>/<data.output>  (e.g. Bayonetta3_Guide_TH.html, no version numbers)
"""
import argparse, base64, hashlib, html, json, re, sys
from html.parser import HTMLParser
from pathlib import Path
ROOT = Path(__file__).resolve().parent
TPL = ROOT / 'template'
E = lambda s: html.escape(str(s), quote=True)
LIMIT = 500 * 1024
UI = {  # default Thai UI labels; override any via data["ui"]
    'hero_over': 'Game Guide', 's_collected': 'เก็บแล้ว', 's_done': 'บทครบ', 's_state': 'สถานะ', 's_playing': 'กำลังเล่น', 's_cleared': 'เคลียร์เมื่อ',
    'ch_over': 'Chapter', 'toc': 'สารบัญ', 'pick': 'เลือกบท', 'goto': 'ไปที่บท', 'to_start': 'เริ่มต้น', 'close': 'ปิด', 'to_top': 'กลับขึ้นบนสุด',
    'search': 'ค้นหา', 'search_placeholder': 'ค้นหา…', 'empty': 'ไม่พบผลลัพธ์ ลองค้นด้วยคำอื่น',
    'collected': 'เก็บแล้ว', 'unit': 'ชิ้น', 'walkthrough': '🗺️ Walkthrough', 'checklist': 'เช็กลิสต์ของสะสม',
    'tips': 'ทิปบอส/การสู้', 'sources': 'แหล่งข้อมูล:', 'sources_n': 'แหล่งข้อมูล ({n})', 'sources_index': 'อ้างอิงรายบท', 'no_items_summary': 'ไม่มีของสะสมในแหล่งข้อมูล',
    'no_items': 'ไม่มีของสะสมในบทนี้ตามแหล่งข้อมูล', 'start': 'เริ่มบท', 'end': 'จบบท', 'verses': '{n} Verse',
    'no_verses': 'ไม่มี Verse', 'enemy_sub': 'ศัตรูที่แหล่งระบุ',
    'legend_se': 'เริ่ม/จบบท', 'legend_boss': 'ศัตรู/บอส', 'legend_back': 'ต้องย้อนกลับ',
    'scroll_hint': '← เลื่อนซ้าย-ขวาเพื่อดู Walkthrough ทั้งหมด →',
    'need': 'ต้องมีก่อนเข้า', 'need_none': 'ไม่ต้องมีอะไร', 'links': 'ทางเชื่อม', 'gated': 'กลับมาทีหลัง', 'bosses': 'บอส',
    'u_name': 'ชื่อ', 'u_get': 'ได้ที่', 'u_how': 'วิธีได้', 'u_opens': 'เปิดพื้นที่', 'u_note': 'หมายเหตุ',
    'map_hint': '← เลื่อนซ้าย-ขวาเพื่อดูแผนที่ทั้งหมด · แตะพื้นที่เพื่อไปที่บทนั้น →', 'spoiler': 'มีสปอยล์ · แตะเพื่อเปิดอ่าน',
    'boss_moves': 'ท่าโจมตี', 'boss_steps': 'วิธีรับมือ', 'routes': 'เส้นทาง', 'route_all': 'ทุกเส้นทาง',
    'route_filter': 'กรองตามเส้นทาง', 'branch_at': 'ทางเลือกที่', 'locked': 'ปลดล็อกหลัง', 'end_show': 'แสดงสปอยล์', 'end_hide': 'ซ่อนสปอยล์',
    'done': 'ทำแล้ว',
    'flow_note': 'กล่องเรียงตามลำดับที่แหล่งข้อมูลเล่าเส้นทาง · ขอบเส้นประ = ต้องย้อนกลับ/หันหลัง · ขอบชมพูหนา = ศัตรู/บอสที่แหล่งระบุชื่อ (ตำแหน่งในลำดับเป็นการวางท้ายบทโดยประมาณ ไม่ใช่ลำดับจริง)',
}
# root "chapter_mode": "stage" -> chapters are stages: no Verse wording, "verses" optional. data["ui"] still wins.
STAGE_UI = {'ch_over': 'Stage', 'pick': 'เลือกด่าน', 'goto': 'ไปที่ด่าน', 'start': 'เริ่มด่าน', 'end': 'จบด่าน', 'legend_se': 'เริ่ม/จบด่าน',
    'no_items': 'ไม่มีของสะสมในด่านนี้ตามแหล่งข้อมูล'}
C_SE, C_BOSS = '#60a5fa', '#f472b6'
ROUTE_COLORS = ('#60a5fa', '#f59e0b', '#34d399', '#f472b6', '#a78bfa', '#f87171', '#22d3ee', '#a3e635')
CLEARED_BTN = ('<button type="button" id="clr" class="clr" aria-pressed="false">'
    '<svg class="clr-i" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" hidden>'
    '<path d="M5 12.5l4.2 4.2L19 7.5"/></svg><span id="clrl">Mark as cleared</span><span class="stmp" aria-hidden="true">Clear</span></button>')
ALLOWED = {'b', 'strong', 'i', 'em', 'a', 'span', 'br', 'code'}
ALLOWED_ATTR = {'href', 'class', 'lang', 'title'}
# HTMLParser consumes an unterminated "<tag" at EOF without a handler and clears rawdata.
# A browser still closes that tag at the next ">" (the </p> or </li> we wrap it in).
_UNPARSED = re.compile(r'<[/!?]?[A-Za-z][^>]*\Z')

class Inline(HTMLParser):
    """Rebuild allowlisted inline HTML from parser events. Comments, CDATA, declarations and PIs are dropped."""
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.err, s.out = [], []
    def _attrs(s, a):
        parts, ok = [], True
        for k, v in a:
            if k not in ALLOWED_ATTR:
                s.err.append(f'attribute {k} not allowed'); ok = False; continue
            if k == 'href' and not re.match(r'^(https?://|#)', v or ''):
                s.err.append(f'bad href {v}'); ok = False; continue
            parts.append(f' {k}="{E(v or "")}"')
        return ''.join(parts) if ok else None
    def handle_starttag(s, t, a):
        attrs = s._attrs(a)
        if t not in ALLOWED: s.err.append(f'<{t}> not allowed'); return
        if attrs is not None: s.out.append(f'<{t}{attrs}>')
    def handle_endtag(s, t):
        if t not in ALLOWED: s.err.append(f'</{t}> not allowed'); return
        s.out.append(f'</{t}>')
    def handle_startendtag(s, t, a):
        attrs = s._attrs(a)
        if t not in ALLOWED: s.err.append(f'<{t}/> not allowed'); return
        if attrs is not None: s.out.append(f'<{t}{attrs}/>')
    def handle_data(s, data):
        s.out.append(html.escape(data, quote=False))
    def handle_comment(s, data): pass
    def handle_decl(s, decl): pass
    def handle_pi(s, data): pass
    def unknown_decl(s, data): pass

def sanitize_inline(v):
    """Return (safe_html, errors). safe_html is serialized from parser events, never the raw string."""
    if not isinstance(v, str): return '', ['inline HTML must be a string']
    errs = []
    if '<!' in v or '<?' in v: errs.append('declaration not allowed')
    p = Inline(); p.feed(v); p.close()
    if p.rawdata or _UNPARSED.search(v): errs.append('unparsed markup')
    return ''.join(p.out), errs + p.err

class Bad(Exception): pass
MIME = {'.webp': 'image/webp', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png'}
IMG_WARN = 300 * 1024
def img_size(b):
    """(width, height) of a webp/png from its header, or None. Stdlib only."""
    if b[:8] == b'\x89PNG\r\n\x1a\n': return int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big')
    if b[:4] != b'RIFF' or b[8:12] != b'WEBP': return None
    c = b[12:16]
    if c == b'VP8X': return 1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')
    if c == b'VP8 ': return int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff
    if c == b'VP8L': v = int.from_bytes(b[21:25], 'little'); return (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
    return None
def local_img(f, base, w):
    """Validate an image path relative to the guide folder; return (path, mime, bytes)."""
    if not isinstance(f, str) or not f: sys.exit(f'ERROR: {w}: "file" (path relative to guide folder) is required')
    if re.match(r'^[a-z][a-z0-9+.-]*:', f, re.I) or f.startswith('//'): sys.exit(f'ERROR: {w}: external/URL images not allowed: {f}')
    if not re.fullmatch(r'[A-Za-z0-9_./-]+', f) or '..' in f or f.startswith('/'): sys.exit(f'ERROR: {w}: image path must be a plain relative path: {f}')
    fp = (base / f).resolve()
    if not fp.is_relative_to(base.resolve()): sys.exit(f'ERROR: {w}: path escapes guide folder: {f}')
    mt = MIME.get(fp.suffix.lower())
    if not mt: sys.exit(f'ERROR: {w}: extension must be webp/jpg/jpeg/png: {f}')
    if not fp.is_file(): sys.exit(f'ERROR: {w}: image not found: {fp}')
    return fp, mt, fp.read_bytes()
def maps_html(s, base, link=False, skip=()):
    """Optional section field maps: [{file, caption, credit}] -> <figure>s. Default: embedded data URI.
    Root "images": "files" -> <img src="relative/path"> next to the built HTML (no external URLs either way)."""
    o = []
    for j, m in enumerate(s.get('maps', [])):
        if isinstance(m, dict) and m.get('file') in skip: continue
        w = f'section {s.get("id")}.maps[{j}]'
        f = m.get('file') if isinstance(m, dict) else None
        fp, mt, b = local_img(f, base, w)
        if len(b) > IMG_WARN: print(f'WARN  {w}: {f} is {len(b)/1024:.0f} KB (keep images under ~300 KB)', file=sys.stderr)
        cap = ' '.join(x for x in (E(m.get('caption', '')), f'<span class="cr">{E(m["credit"])}</span>' if m.get('credit') else '') if x)
        if link:
            wh = img_size(b); src = E(f) + (f'" width="{wh[0]}" height="{wh[1]}' if wh else '')
        else: src = f'data:{mt};base64,{base64.b64encode(b).decode()}'
        img = f'<img src="{src}" alt="{E(m.get("caption", ""))}" loading="lazy" decoding="async">'
        co = m.get('callouts') or []
        if co:  # x/y are % of the image, n matches the step number in the text
            img = ('<div class="pins">' + img + ''.join(f'<span class="pin" style="left:{c["x"]:g}%;top:{c["y"]:g}%" aria-hidden="true">{E(c["n"])}</span>' for c in co) + '</div>'
                   + ('<ol class="pinl">' + ''.join(f'<li><b class="pin">{E(c["n"])}</b> {E(c["text"])}</li>' for c in co if c.get('text')) + '</ol>' if any(c.get('text') for c in co) else ''))
        o.append(f'<figure class="map">{img}' + ((f'<figcaption><details class="capd"><summary>{E(m.get("caption","")[:40].rstrip())}…</summary>{cap}</details></figcaption>' if len(m.get('caption', '')) > 80 else f'<figcaption>{cap}</figcaption>') if cap else '') + '</figure>')
    return ''.join(o)
def check_inline(v, where, errs):
    _, e = sanitize_inline(v); errs += [f'{where}: {x}' for x in e]

def validate(d):
    errs = []
    req = lambda o, k, t, w: (k in o and isinstance(o[k], t)) or errs.append(f'{w}: missing/invalid "{k}" ({t.__name__ if isinstance(t,type) else t})')
    for k, t in (('game', str), ('title', str), ('heading', str), ('storage_key', str), ('types', dict), ('sections', list), ('picker', list)):
        req(d, k, t, 'root')
    if errs: return errs
    if not re.fullmatch(r'[A-Za-z0-9_-]+', d['game']): errs.append('root: "game" must be [A-Za-z0-9_-]')
    if 'output' in d and (not re.fullmatch(r'[^/\\]+\.html', d['output']) or re.search(r'[_-]v\d+', d['output'])):
        errs.append('root: "output" must be a plain *.html filename without version numbers')
    for k, t in d['types'].items():
        for f in ('label', 'short', 'color'): req(t, f, str, f'types.{k}')
        if not re.fullmatch(r'#[0-9a-fA-F]{3,8}', t.get('color', '')): errs.append(f'types.{k}: color must be #hex')
    ids, keys = set(), set()
    def items(lst, w):
        for i, it in enumerate(lst):
            ww = f'{w}[{i}]'
            req(it, 'key', str, ww); req(it, 'where', str, ww)
            if it.get('key') in keys: errs.append(f'{ww}: duplicate key {it.get("key")}')
            keys.add(it.get('key'))
            if 'type' in it:
                if it['type'] not in d['types']: errs.append(f'{ww}: unknown type {it["type"]}')
            elif 'label' not in it: errs.append(f'{ww}: needs "type" or "label"')
            for k in it:
                if k not in ('key', 'type', 'label', 'short', 'where', 'en', 'backtrack'): errs.append(f'{ww}: unknown field "{k}"')
    for i, s in enumerate(d['sections']):
        w = f'sections[{i}]'
        req(s, 'id', str, w); req(s, 'title', str, w)
        if s.get('id') in ids or s.get('id') == 'intro': errs.append(f'{w}: duplicate id {s.get("id")}')
        ids.add(s.get('id'))
        if s.get('kind') == 'chapter':
            req(s, 'items', list, w)
            if d.get('chapter_mode') != 'stage' or 'verses' in s: req(s, 'verses', int, w)
            items(s.get('items', []), w + '.items')
            for j, t in enumerate(s.get('tips', [])): check_inline(t, f'{w}.tips[{j}]', errs)
            if 'flow' in s and not isinstance(s['flow'], bool): errs.append(f'{w}: "flow" must be true/false')
            if 'blocks' in s:
                if not isinstance(s['blocks'], list): errs.append(f'{w}: "blocks" must be a list')
                else: [block_check(b, f'{w}.blocks[{j}]', errs, items, keys) for j, b in enumerate(s['blocks'])]
            if 'gallery' in s and not isinstance(s['gallery'], bool): errs.append(f'{w}: "gallery" must be true/false')
            for j, x in enumerate(s.get('sources', [])):
                if not re.match(r'^https?://', x.get('url', '')): errs.append(f'{w}.sources[{j}]: url must be http(s)')
        elif s.get('kind') == 'page':
            req(s, 'blocks', list, w)
            for j, b in enumerate(s.get('blocks', [])): block_check(b, f'{w}.blocks[{j}]', errs, items, keys)
            if 'gallery' in s and not isinstance(s['gallery'], bool): errs.append(f'{w}: "gallery" must be true/false')
        else: errs.append(f'{w}: kind must be "chapter" or "page"')
    for j, b in enumerate(d.get('intro', [])): block_check(b, f'intro[{j}]', errs, items, keys)
    errs += validate_map(d, ids)
    errs += validate_ext(d, ids)
    for g in d['picker']:
        if g.get('style') not in ('main', 'side', 'ref'): errs.append(f'picker "{g.get("title")}": style must be main|side|ref')
        for it in g.get('items', []):
            if it.get('id') not in ids: errs.append(f'picker: id {it.get("id")} not found in sections')
    return errs

def _rel_html(v):
    """Relative .html path. Rejects schemes, protocol-relative URLs and '..' segments that escape."""
    if not isinstance(v, str) or '//' in v or ':' in v or '\\' in v: return False
    return re.fullmatch(r'(?:(?:\./|\.\./)|[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.html', v) is not None
def _site_root(v):
    if not isinstance(v, str) or '//' in v or ':' in v or '\\' in v: return False
    return re.fullmatch(r'(?:\./|\.\./)*', v) is not None

# --- Per-game accent -------------------------------------------------------
# data["accent"] is one seed colour taken from the game's key art. Only its hue
# and chroma are kept; lightness is solved per theme so text and fills keep
# WCAG contrast (>= 4.6 on light surfaces, >= 7 for dark-theme link text).
def _lin(c):
    c /= 255
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def _gam(c): return 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055
def _oklch(h):
    import math
    r, g, b = (_lin(int(h[i:i + 2], 16)) for i in (1, 3, 5))
    l = (.4122214708*r + .5363325363*g + .0514459929*b) ** (1/3)
    m = (.2119034982*r + .6806995451*g + .1073969566*b) ** (1/3)
    s = (.0883024619*r + .2817188376*g + .6299787005*b) ** (1/3)
    A = 1.9779984951*l - 2.4285922050*m + .4505937099*s
    B = .0259040371*l + .7827717662*m - .8086757660*s
    return .2104542553*l + .7936177850*m - .0040720468*s, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360
def _hex(L, C, H):
    import math
    while True:  # reduce chroma until the colour is inside sRGB
        a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
        l, m, s = ((L + x*a + y*b) ** 3 for x, y in ((.3963377774, .2158037573), (-.1055613458, -.0638541728), (-.0894841775, -1.2914855480)))
        rgb = (4.0767416621*l - 3.3077115913*m + .2309699292*s, -1.2684380046*l + 2.6097574011*m - .3413193965*s, -.0041960863*l - .7034186147*m + 1.7076147010*s)
        if all(-1e-4 <= v <= 1 + 1e-4 for v in rgb) or C < .002:
            return '#' + ''.join('%02x' % round(_gam(min(1, max(0, v))) * 255) for v in rgb)
        C -= .002
def _contrast(a, b):
    y = lambda h: sum(w * _lin(int(h[i:i + 2], 16)) for w, i in ((.2126, 1), (.7152, 3), (.0722, 5)))
    x, z = sorted((y(a), y(b)), reverse=True)
    return (x + .05) / (z + .05)
def accent_vars(seed):
    """Seed hex -> {'light': {...}, 'dark': {...}} CSS custom properties."""
    _, C0, H = _oklch(seed)
    C = min(max(C0 * 1.3, .07), .19)
    L = .62
    while _contrast(_hex(L, C, H), '#f5f5f7') < 4.6: L -= .01
    lt = _hex(L, C, H)
    L = .70
    while _contrast(_hex(L, C, H), '#1c1c1e') < 7: L += .01
    dk = _hex(L, min(C, .14), H)
    on = _hex(.17, .03, H); fill = _hex(.70, C, H)
    return {'light': {'blue': lt, 'fill': lt, 'focus': lt, 'on-blue': '#fff', 'mark': _hex(.95, .035, H), 'sel': _hex(.87, .07, H), 'ac-soft': _hex(.93, .05, H), 'ac-hi': dk, 'ac-lo': lt},
            'dark': {'blue': dk, 'fill': fill, 'focus': dk, 'on-blue': on, 'mark': _hex(.30, .06, H), 'sel': _hex(.38, .09, H), 'ac-soft': _hex(.27, .06, H), 'ac-hi': dk, 'ac-lo': lt}}
def accent_css(seed):
    v = accent_vars(seed)
    decl = lambda t: ';'.join(f'--{k}:{x}' for k, x in v[t].items())
    return (f'\n/* per-game accent */\n:root{{{decl("light")}}}html[data-theme="dark"]{{{decl("dark")}}}'
            f'@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{{decl("dark")}}}}}\n')

HEX = re.compile(r'#[0-9a-fA-F]{3,8}')
def validate_map(d, ids):
    """Optional root worldMap / unlocks and chapter "area" (metroidvania guides). Ids must point at sections/unlocks."""
    errs = []; num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if 'images' in d and d['images'] not in ('embed', 'files'): errs.append('root: "images" must be "embed" or "files"')
    if d.get('profile', 'guide') not in ('guide', 'reference'): errs.append('root: "profile" must be "guide" or "reference"')
    if d.get('hero_fit', 'cover') not in ('cover', 'contain'): errs.append('root: "hero_fit" must be "cover" or "contain"')
    if 'section' in d and d['section'] not in ('games', 'controllers'): errs.append('root: "section" must be "games" or "controllers"')
    if 'back_href' in d and not _rel_html(d['back_href']): errs.append('root: "back_href" must be a relative .html path')
    if 'back_label' in d and not isinstance(d['back_label'], str): errs.append('root: "back_label" must be a string')
    if 'hero_alt' in d and not isinstance(d['hero_alt'], str): errs.append('root: "hero_alt" must be a string')
    if 'accent' in d and not (isinstance(d['accent'], str) and re.fullmatch(r'#[0-9a-fA-F]{6}', d['accent'])): errs.append('root: "accent" must be a #rrggbb colour')
    if 'site_root' in d and not _site_root(d['site_root']): errs.append('root: "site_root" must be a relative prefix such as ../../')
    if 'gallery' in d: errs.append('root: "gallery" belongs on a section, not the root')
    U = d.get('unlocks', [])
    if not isinstance(U, list): return errs + ['root: "unlocks" must be a list']
    uids = set()
    for i, u in enumerate(U):
        w = f'unlocks[{i}]'
        if not isinstance(u, dict) or not isinstance(u.get('id'), str) or not isinstance(u.get('name'), str): errs.append(f'{w}: needs string "id" and "name"'); continue
        if u['id'] in uids: errs.append(f'{w}: duplicate id {u["id"]}')
        uids.add(u['id'])
        if u.get('get_area') and u['get_area'] not in ids: errs.append(f'{w}: get_area {u["get_area"]} not found in sections')
        for o in u.get('opens', []):
            if o not in ids: errs.append(f'{w}: opens {o} not found in sections')
    def rq(lst, w):
        if not isinstance(lst, list): errs.append(f'{w}: requires must be a list'); return
        for r in lst:
            if r not in uids: errs.append(f'{w}: requires {r} not found in unlocks')
    for s in d['sections']:
        if 'area' not in s: continue
        a, w = s['area'], f'section {s.get("id")}.area'
        if not isinstance(a, dict): errs.append(f'{w}: must be an object'); continue
        rq(a.get('requires', []), w)
        for j, c in enumerate(a.get('connections', [])):
            if c.get('to') not in ids: errs.append(f'{w}.connections[{j}]: to {c.get("to")} not found in sections')
            rq(c.get('requires', []), f'{w}.connections[{j}]')
        for j, g in enumerate(a.get('gated', [])):
            if not isinstance(g.get('what'), str): errs.append(f'{w}.gated[{j}]: needs "what"')
            rq(g.get('requires', []), f'{w}.gated[{j}]')
    for k in ('route', 'bosses'):
        for s in d['sections']:
            for j, r in enumerate(s.get(k, []) if isinstance(s.get(k), list) else []):
                if isinstance(r, dict) and r.get('area') and r['area'] not in ids: errs.append(f'section {s.get("id")}.{k}[{j}]: area {r["area"]} not found in sections')
    m = d.get('worldMap')
    if m is None: return errs
    if not isinstance(m, dict): return errs + ['worldMap: must be an object']
    if not isinstance(m.get('image'), str): errs.append('worldMap: missing "image"')
    if not (isinstance(m.get('width'), int) and isinstance(m.get('height'), int) and m['width'] > 0 and m['height'] > 0): errs.append('worldMap: width/height must be positive ints (image pixels)')
    seen = set()
    for i, a in enumerate(m.get('areas', [])):
        w = f'worldMap.areas[{i}]'
        if a.get('id') not in ids: errs.append(f'{w}: id {a.get("id")} not found in sections')
        if a.get('id') in seen: errs.append(f'{w}: duplicate id {a.get("id")}')
        seen.add(a.get('id'))
        if a.get('labelColor') is not None and not HEX.fullmatch(str(a['labelColor'])): errs.append(f'{w}: labelColor must be #hex')
        polys, hs = a.get('polygons') or [], a.get('hotspot')
        if not all(isinstance(pg, list) and len(pg) >= 3 and all(isinstance(pt, list) and len(pt) == 2 and all(num(v) for v in pt) for pt in pg) for pg in polys):
            errs.append(f'{w}: polygons must be [[[x,y],...],...] with >= 3 points (% of image)')
        if not polys and not (isinstance(hs, dict) and all(num(hs.get(k)) for k in 'xywh')): errs.append(f'{w}: needs polygons or hotspot {{x,y,w,h}}')
        lb = a.get('label')
        if lb is not None and not (isinstance(lb, dict) and num(lb.get('x')) and num(lb.get('y'))): errs.append(f'{w}: label needs numeric x,y')
        if isinstance(lb, dict) and 'leader' in lb and not (isinstance(lb['leader'], list) and len(lb['leader']) == 2 and all(isinstance(pt, list) and len(pt) == 2 and all(num(v) for v in pt) for pt in lb['leader'])):
            errs.append(f'{w}: label.leader must be [[x1,y1],[x2,y2]]')
    return errs

# ---------- optional blocks: boss / branch / endings, section routes, map callouts ----------
def _strs(v): return isinstance(v, list) and all(isinstance(x, str) for x in v)
def ext_check(k, v, w):
    """Shape checks for the boss / branch / endings blocks. Section ids in branch are checked in validate_ext."""
    e, inl = [], lambda x, ww: check_inline(x, ww, e)
    if k == 'boss':
        if not isinstance(v, dict) or not isinstance(v.get('name'), str): return [f'{w}: boss needs a string "name"']
        if not isinstance(v.get('phases', []), list): return [f'{w}: boss.phases must be a list']
        for j, ph in enumerate(v.get('phases', [])):
            ww = f'{w}.boss.phases[{j}]'
            if not isinstance(ph, dict): e.append(f'{ww}: must be an object'); continue
            if 'label' in ph and not isinstance(ph['label'], str): e.append(f'{ww}: "label" must be a string')
            for f in ('moves', 'steps'):
                if not _strs(ph.get(f, [])): e.append(f'{ww}: "{f}" must be a list of strings')
                else: [inl(x, f'{ww}.{f}') for x in ph.get(f, [])]
        if 'note' in v: inl(v['note'], f'{w}.boss.note')
    elif k == 'branch':
        if not isinstance(v, dict): return [f'{w}: branch must be an object']
        for j, c in enumerate(v.get('choices', [])):
            ww = f'{w}.branch.choices[{j}]'
            if not isinstance(c, dict) or not isinstance(c.get('at'), str) or not isinstance(c.get('options'), list): e.append(f'{ww}: needs string "at" and list "options"'); continue
            for o in c['options']:
                if not isinstance(o, dict) or not isinstance(o.get('label'), str): e.append(f'{ww}.options: each option needs a string "label"'); continue
                for f in ('result', 'locked_until'):
                    if f in o and not isinstance(o[f], str): e.append(f'{ww}.options: "{f}" must be a string')
        for j, r in enumerate(v.get('routes', [])):
            if not isinstance(r, dict) or not isinstance(r.get('name'), str) or not _strs(r.get('sections')): e.append(f'{w}.branch.routes[{j}]: needs string "name" and "sections" (section ids)')
    elif k == 'endings':
        if not isinstance(v, list) or not v: return [f'{w}: endings must be a non-empty list']
        for j, r in enumerate(v):
            ww = f'{w}.endings[{j}]'
            if not isinstance(r, dict) or not isinstance(r.get('name'), str) or not isinstance(r.get('text'), str): e.append(f'{ww}: needs string "name" and "text"'); continue
            inl(r['text'], f'{ww}.text')
            if 'how' in r: inl(r['how'], f'{ww}.how')
    return e

def all_blocks(d):
    yield from d.get('intro', [])
    for s in d['sections']: yield from (s.get('blocks', []) if isinstance(s.get('blocks'), list) else [])

def validate_ext(d, ids):
    """Root chapter_mode, section routes, maps[].callouts and branch section ids."""
    errs = []; num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if d.get('chapter_mode', 'verse') not in ('verse', 'stage'): errs.append('root: "chapter_mode" must be "verse" or "stage"')
    for s in d['sections']:
        w = f'section {s.get("id")}'
        if 'routes' in s and not (_strs(s['routes']) and all(r and '|' not in r for r in s['routes'])): errs.append(f'{w}: "routes" must be a list of route names (no "|")')
        for j, m in enumerate(s.get('maps', []) if isinstance(s.get('maps'), list) else []):
            if not isinstance(m, dict) or 'callouts' not in m: continue
            if not isinstance(m['callouts'], list): errs.append(f'{w}.maps[{j}]: callouts must be a list'); continue
            for c in m['callouts']:
                if not (isinstance(c, dict) and isinstance(c.get('n'), (int, str)) and not isinstance(c.get('n'), bool) and num(c.get('x')) and num(c.get('y'))
                        and 0 <= c['x'] <= 100 and 0 <= c['y'] <= 100 and isinstance(c.get('text', ''), str)):
                    errs.append(f'{w}.maps[{j}].callouts: each needs n, x and y (0-100, % of image) and optional text'); break
    for b in all_blocks(d):
        br = b.get('branch') if isinstance(b, dict) else None
        if not isinstance(br, dict): continue
        for r in br.get('routes', []):
            for x in (r.get('sections') if isinstance(r, dict) and _strs(r.get('sections')) else []):
                if x not in ids: errs.append(f'branch route {r.get("name")}: section {x} not found in sections')
    return errs

def has_ext(d):
    """True when the guide uses any optional block/feature that needs template/blocks.css + blocks.js."""
    return (any(isinstance(b, dict) and (b.keys() & {'boss', 'branch', 'endings'} or (isinstance(b.get('table'), dict) and 'keys' in b['table'])) for b in all_blocks(d))
            or any('routes' in s or any(isinstance(m, dict) and m.get('callouts') for m in s.get('maps', [])) for s in d['sections']))

PDF_NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]*\.pdf')
BLOCKS = ('h2', 'h3', 'p', 'list', 'olist', 'table', 'checklist', 'totals', 'unlocks', 'file', 'boss', 'branch', 'endings', 'sources_index')
def block_check(b, w, errs, items, keys=None):
    k = [x for x in BLOCKS if x in b]
    if len(k) != 1: errs.append(f'{w}: block needs exactly one of ' + '/'.join(BLOCKS)); return
    k = k[0]
    if k == 'p': check_inline(b['p'], w, errs)
    if k == 'sources_index' and b['sources_index'] is not True: errs.append(f'{w}: sources_index must be true')
    if k in ('list', 'olist'): [check_inline(x, f'{w}.{k}', errs) for x in b[k]]
    if k == 'checklist': items(b['checklist'], w + '.checklist')
    if k == 'table':
        t = b['table']
        for r in t.get('rows', []):
            if len(r) != len(t.get('head', [])): errs.append(f'{w}: row has {len(r)} cells, head has {len(t.get("head", []))}')
        if 'bare' in t:  # optional: head columns (0-based) whose label is not repeated on phones
            bb = t['bare']
            if not isinstance(bb, list) or not all(isinstance(x, int) and not isinstance(x, bool) and 0 < x < len(t.get('head', [])) for x in bb):
                errs.append(f'{w}: table.bare must be a list of column indexes (1 to {len(t.get("head", [])) - 1})')
        if 'keys' in t:  # optional tick column: one checklist key per row (same rules as item keys)
            tk = t['keys']
            if not isinstance(tk, list) or len(tk) != len(t.get('rows', [])) or not all(isinstance(x, str) and x for x in tk):
                errs.append(f'{w}: table.keys must be a list of non-empty strings, one per row')
            elif keys is not None:
                for x in tk:
                    if x in keys: errs.append(f'{w}: duplicate key {x}')
                    keys.add(x)
    if k in ('boss', 'branch', 'endings'): errs += ext_check(k, b[k], w)
    if k == 'file':
        f = b['file']
        if not isinstance(f, dict) or not isinstance(f.get('label'), str) or not f.get('label'):
            errs.append(f'{w}: file needs a "label"')
        href = f.get('href') if isinstance(f, dict) else None
        if not isinstance(href, str) or not PDF_NAME.fullmatch(href) or '/' in href or '\\' in href:
            errs.append(f'{w}: file.href must be a same-folder .pdf filename')

# ---------- render: optional world map / areas / unlocks / spoilers ----------
def has_feat(d):
    return bool(d.get('worldMap') or d.get('unlocks') or any('area' in s or s.get('spoiler') for s in d['sections']))

def map_parts(d, ui, base, link):
    """Return helpers for worldMap, area headers and the unlocks table. All text escaped; ids validated."""
    WM = d.get('worldMap') or {}
    U = {u['id']: u for u in d.get('unlocks', [])}
    title = {s['id']: s['title'] for s in d['sections']}
    wname = {a['id']: a.get('name') for a in WM.get('areas', [])}
    name = lambda i: wname.get(i) or (d['sections_by_id'][i].get('area', {}).get('name_en') if 'area' in d['sections_by_id'][i] else None) or title[i]
    has_ul = any('unlocks' in b for s in d['sections'] for b in s.get('blocks', [])) or any('unlocks' in b for b in d.get('intro', []))
    def chip(r):
        u = U[r]; t = E(u['name'])
        return f'<a class="rq" href="#u-{E(r)}" title="{E(u.get("get", ""))}">{t}</a>' if has_ul else f'<span class="rq" title="{E(u.get("get", ""))}">{t}</span>'
    chips = lambda lst: ''.join(chip(r) for r in lst)
    alink = lambda i: f'<a href="#{E(i)}">{E(name(i))}</a>'
    def area_head(s):
        a = s['area']; o = [f'<dt>{E(ui["need"])}</dt><dd>' + (chips(a.get('requires', [])) or f'<span class="rq rq0">{E(ui["need_none"])}</span>') + '</dd>']
        if a.get('connections'):
            o.append(f'<dt>{E(ui["links"])}</dt><dd><ul>' + ''.join(f'<li>{alink(c["to"])}' + (f' · {E(c["via"])}' if c.get('via') else '') + (f' {chips(c["requires"])}' if c.get('requires') else '') + '</li>' for c in a['connections']) + '</ul></dd>')
        if a.get('gated'):
            o.append(f'<dt>{E(ui["gated"])}</dt><dd><ul>' + ''.join(f'<li>{E(g["what"])} {chips(g.get("requires", []))}</li>' for g in a['gated']) + '</ul></dd>')
        if a.get('bosses'):
            o.append(f'<dt>{E(ui["bosses"])}</dt><dd>' + ' · '.join(E(b) for b in a['bosses']) + '</dd>')
        return '<dl class="ah">' + ''.join(o) + '</dl>'
    def unlocks_tbl():
        rows = ''.join(f'<tr id="u-{E(u["id"])}"><td><b>{E(u["name"])}</b></td><td>' + (alink(u['get_area']) if u.get('get_area') else '-') + f'</td><td>{E(u.get("get", ""))}</td><td>' + (', '.join(alink(x) for x in u.get('opens', [])) or '-') + f'</td><td>{E(u.get("note", ""))}</td></tr>' for u in d.get('unlocks', []))
        return '<div class="tw"><table class="ut"><tr>' + ''.join(f'<th>{E(ui[k])}</th>' for k in ('u_name', 'u_get', 'u_how', 'u_opens', 'u_note')) + '</tr>' + rows + '</table></div>'
    def world(cap=None):
        W, H = WM['width'], WM['height']; sx, sy = W / 100, H / 100
        P = lambda x, y: f'{round(x * sx, 1):g},{round(y * sy, 1):g}'
        st = WM.get('labelStyle', {}); fs = round(float(st.get('fontSizePctOfWidth', 0.917)) * sx, 2)
        ff = E(st.get('fontFamily', 'sans-serif')); fw = E(st.get('fontWeight', 700))
        g = []
        for a in WM.get('areas', []):
            c = a.get('labelColor') or '#ffffff'; nm = f'{a.get("no", "")} {a.get("name") or name(a["id"])}'.strip()
            sh = ''.join(f'<polygon class="ws" points="{" ".join(P(*pt) for pt in pg)}"/>' for pg in a.get('polygons') or [])
            if not sh:
                h = a['hotspot']; sh = f'<rect class="ws" x="{round(h["x"] * sx, 1):g}" y="{round(h["y"] * sy, 1):g}" width="{round(h["w"] * sx, 1):g}" height="{round(h["h"] * sy, 1):g}"/>'
            lb = a.get('label'); lab = ''
            if lb:
                b = lb.get('box')
                if b: lab += f'<rect class="wb" x="{round(b["x"] * sx, 1):g}" y="{round(b["y"] * sy, 1):g}" width="{round(b["w"] * sx, 1):g}" height="{round(b["h"] * sy, 1):g}" rx="4"/>'
                if lb.get('leader'):
                    (x1, y1), (x2, y2) = lb['leader']
                    lab += f'<path class="wld" d="M{P(x1, y1)}L{P(x2, y2)}"/><circle class="wld" cx="{round(x2 * sx, 1):g}" cy="{round(y2 * sy, 1):g}" r="3"/>'
                anc = {'start': 'start', 'middle': 'middle', 'end': 'end'}.get(lb.get('anchor'), 'start')
                lab += f'<text class="wl" x="{round(lb["x"] * sx, 1):g}" y="{round(lb["y"] * sy, 1):g}" text-anchor="{anc}" dominant-baseline="central" font-size="{fs:g}" font-family="{ff}" font-weight="{fw}">{E(lb.get("text") or a.get("name", ""))}</text>'
            g.append(f'<a class="wa" href="#{E(a["id"])}" aria-label="{E(nm)}" style="--c:{E(c)}"><title>{E(nm)}</title>{sh}{lab}</a>')
        fp, mt, by = local_img(WM['image'], base, 'worldMap.image')
        src = f'{E(WM["image"])}" width="{W}" height="{H}' if link else f'data:{mt};base64,{base64.b64encode(by).decode()}" width="{W}" height="{H}'
        cap = cap or {}
        so = WM.get('source') or {}
        cr = E(cap.get('credit', '')) or (f'<a href="{E(so["url"])}">{E(so.get("label", so["url"]))}</a>' if re.match(r'^https?://', so.get('url', '')) else E(so.get('label', '')))
        fc = ' '.join(x for x in (E(cap.get('caption', '')), f'<span class="cr">{cr}</span>' if cr else '') if x)
        return (f'<figure class="wm"><p class="fhint wmh">{E(ui["map_hint"])}</p><div class="wmw"><div class="wmi"><img src="{src}" alt="{E(cap.get("caption", ""))}" decoding="async">'
                f'<svg class="wms" viewBox="0 0 {W} {H}" role="group" aria-label="{E(cap.get("caption") or "map")}">{"".join(g)}</svg></div></div>'
                + (f'<figcaption>{fc}</figcaption>' if fc else '') + '</figure>')
    return area_head, unlocks_tbl, world

def file_html(f, base):
    """Same-folder PDF link. The href is a filename already checked by block_check."""
    href = f['href']
    root = Path(base).resolve()
    fp = (root / href).resolve()
    if fp.parent != root or not fp.is_file():
        sys.exit(f'ERROR: file block: PDF not found next to the guide: {href}')
    return f'<p class="src"><a href="{E(href)}">{E(f["label"])}</a></p>'

def hud_title(title, ui):
    """HUD heading (DESIGN.md, game-UI direction B). "01 – Name" -> overline "Chapter 01" + "Name";
    "Chapter 2 – Name" -> overline "Chapter 2" + "Name". Only a short prefix with a digit is split,
    so "แผนที่โลก – กดเลือกพื้นที่" stays one heading. The overline sits inside the <h2>,
    so the accessible name still reads the whole title."""
    m = re.fullmatch(r'(.{1,28}?) – (.+)', title, re.S)
    if not m or not re.search(r'\d', m.group(1)):
        return E(title)
    pre = m.group(1)
    over = f"{ui['ch_over']} {pre}" if pre.isdigit() else pre
    return f'<span class="ov">{E(over)}</span>{E(m.group(2))}'

def hero_heading(h):
    """Hero <h1>: show only the game's name. "Name – คู่มือ…" keeps the guide-type tail for
    screen readers (visually hidden), because on the hero it read as part of the game's title."""
    name, sep, tail = h.partition(' – ')
    return E(name) + (f'<span class="sr"> – {E(tail)}</span>' if sep else '')

def render(d, base=ROOT):
    stage = d.get('chapter_mode') == 'stage'
    ui = {**UI, **(STAGE_UI if stage else {}), **d.get('ui', {})}; T = d['types']
    ui['to_start'] = ui['to_start'].lstrip('↑ ').strip() or UI['to_start']  # the button draws its own icon
    link = d.get('images') == 'files'; feat = has_feat(d); ext = has_ext(d)
    d = {**d, 'sections_by_id': {s['id']: s for s in d['sections']}}
    area_head, unlocks_tbl, world = map_parts(d, ui, base, link) if feat else (None, None, None)
    WM = d.get('worldMap'); wm_img = WM['image'] if WM else None
    wm_host = next((s['id'] for s in d['sections'] if any(isinstance(m, dict) and m.get('file') == wm_img for m in s.get('maps', []))), None) if WM else None
    def smaps(s):
        if s['id'] != wm_host: body = maps_html(s, base, link)
        else:
            cap = next(m for m in s['maps'] if m.get('file') == wm_img)
            body = world(cap) + maps_html(s, base, link, {wm_img})
        return f'<div class="shots">{body}</div>' if s.get('gallery') and body else body
    badge = lambda t: f'<span class="b" style="--c:{T[t]["color"]}">{E(T[t]["short"])}</span>'
    def checklist(lst):
        o = []
        for it in lst:
            head = f'{badge(it["type"])} <b>{E(T[it["type"]]["label"])}</b>' if 'type' in it else f'<b>{E(it["label"])}</b>'
            w = (it['short'] + ' — ' + it['where']) if it.get('short') else it['where']
            en = f'<div class="en" lang="en">EN: {E(it["en"])}</div>' if it.get('en') else ''
            o.append(f'<li><label><input type="checkbox" data-k="{E(it["key"])}"> {head}</label><div class="w">{E(w)}</div>{en}</li>')
        return ''.join(o)
    counts = {}
    def cnt(lst):
        for it in lst:
            if 'type' in it: counts[it['type']] = counts.get(it['type'], 0) + 1
    def tbl(t):
        bare = set(t.get('bare', []))
        th = lambda i, h: f'<th class="nl">{E(h)}</th>' if i in bare else f'<th>{E(h)}</th>'
        if 'keys' in t:  # tick column: same localStorage/Gist keys as checklist items
            return ('<div class="tw"><table class="tck"><tr>' + f'<th><span class="sr">{E(ui["done"])}</span></th>' + ''.join(th(i, h) for i, h in enumerate(t['head'])) + '</tr>'
                    + ''.join(f'<tr><td><input type="checkbox" data-k="{E(k)}" aria-label="{E(r[0] if r else k)}"></td>' + ''.join(f'<td>{E(c)}</td>' for c in r) + '</tr>' for k, r in zip(t['keys'], t['rows'])) + '</table></div>')
        return '<div class="tw"><table><tr>' + ''.join(th(i, h) for i, h in enumerate(t['head'])) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{E(c)}</td>' for c in r) + '</tr>' for r in t['rows']) + '</table></div>'
    # route chips (section "routes" + branch block). Colors follow first appearance.
    rcol = {}
    for r in [r for s in d['sections'] for r in s.get('routes', [])] + [r.get('name') for b in all_blocks(d) if 'branch' in b for r in b['branch'].get('routes', [])]:
        rcol.setdefault(r, ROUTE_COLORS[len(rcol) % len(ROUTE_COLORS)])
    rchip = lambda r: f'<span class="rt" style="--c:{rcol[r]}">{E(r)}</span>'
    pshort = {it['id']: it['short'] for g in d['picker'] for it in g.get('items', [])}
    def schip(i):
        if i not in d['sections_by_id']: return E(i)
        t = d['sections_by_id'][i]['title']
        return f'<a class="sc" href="#{E(i)}" title="{E(t)}">{E(pshort.get(i) or t)}</a>'
    def boss(b):
        o = [f'<div class="boss"><p class="bn">{E(b["name"])}</p>']
        for ph in b.get('phases', []):
            o.append('<div class="bph">' + (f'<p class="bpl">{E(ph["label"])}</p>' if ph.get('label') else '')
                     + (f'<p class="bk">{E(ui["boss_moves"])}</p><ul>' + ''.join(f'<li>{sanitize_inline(x)[0]}</li>' for x in ph['moves']) + '</ul>' if ph.get('moves') else '')
                     + (f'<p class="bk">{E(ui["boss_steps"])}</p><ol>' + ''.join(f'<li>{sanitize_inline(x)[0]}</li>' for x in ph['steps']) + '</ol>' if ph.get('steps') else '') + '</div>')
        if b.get('note'): o.append(f'<p class="lg">{sanitize_inline(b["note"])[0]}</p>')
        return ''.join(o) + '</div>'
    def branch(b):
        o = ['<div class="br">']
        for c in b.get('choices', []):
            o.append(f'<div class="brc"><p class="bk">{E(ui["branch_at"])} {schip(c["at"])}</p><ul class="bro">' + ''.join(
                f'<li><b>{E(x["label"])}</b>' + (f' <span class="arw" aria-hidden="true">→</span> {rchip(x["result"]) if x.get("result") in rcol else E(x.get("result", ""))}' if x.get('result') else '')
                + (f' <span class="lk">🔒 {E(ui["locked"])} {E(x["locked_until"])}</span>' if x.get('locked_until') else '') + '</li>' for x in c['options']) + '</ul></div>')
        for r in b.get('routes', []):
            o.append(f'<div class="brr">{rchip(r["name"])}<span class="brs">' + '<span class="arw" aria-hidden="true">→</span>'.join(schip(x) for x in r['sections']) + '</span></div>')
        return ''.join(o) + '</div>'
    def endings(lst):
        return '<ul class="ends">' + ''.join(
            f'<li><p class="en0"><b>{E(r["name"])}</b>' + (f' <span class="mut">{sanitize_inline(r["how"])[0]}</span>' if r.get('how') else '') + '</p>'
            f'<button type="button" class="enb" aria-expanded="false" data-alt="{E(ui["end_hide"])}">{E(ui["end_show"])}</button><div class="enc" inert><p>{sanitize_inline(r["text"])[0]}</p></div></li>' for r in lst) + '</ul>'
    def sources_index():
        """Every chapter's sources, grouped by chapter and linked back to it (the folds at chapter ends
        stay the place to check one chapter; this is the complete list in one place)."""
        o = [f'<h3>{E(ui["sources_index"])}</h3><div class="sx">']
        for s in d['sections']:
            xs = s.get('sources', []) if s.get('kind') == 'chapter' else []
            if not xs: continue
            o.append(f'<h4><a href="#{E(s["id"])}">{E(s["title"])}</a> <span class="mut">· {len(xs)}</span></h4><ul>'
                     + ''.join(f'<li><a href="{E(x["url"])}">{E(x["label"])}</a></li>' for x in xs) + '</ul>')
        return ''.join(o) + '</div>'
    def blocks(bl, intro=False):
        o = []
        for b in bl:
            if 'h2' in b: o.append(f'<h2 class="h3">{E(b["h2"])}</h2>')
            elif 'h3' in b: o.append(f'<h3>{E(b["h3"])}</h3>')
            elif 'p' in b: o.append((f'<p class="{E(b["class"])}">' if b.get('class') else '<p>') + sanitize_inline(b['p'])[0] + '</p>')
            elif 'list' in b: o.append('<ul>' + ''.join(f'<li>{sanitize_inline(x)[0]}</li>' for x in b['list']) + '</ul>')
            elif 'olist' in b: o.append('<ol>' + ''.join(f'<li>{sanitize_inline(x)[0]}</li>' for x in b['olist']) + '</ol>')
            elif 'table' in b: o.append(tbl(b['table']))
            elif 'file' in b: o.append(file_html(b['file'], base))
            elif 'checklist' in b: o.append(f'<ul class="ck">{checklist(b["checklist"])}</ul>')
            elif 'totals' in b: o.append('{{TOTALS}}')
            elif 'sources_index' in b: o.append(sources_index())
            elif 'unlocks' in b: o.append(unlocks_tbl() if unlocks_tbl else '')
            elif 'boss' in b: o.append(boss(b['boss']))
            elif 'branch' in b: o.append(branch(b['branch']))
            elif 'endings' in b: o.append(endings(b['endings']))
        return ('\n' if intro else '').join(o)
    secs = []
    for s in d['sections']:
        op = '' if s.get('open') is False else ' open'
        if s['kind'] == 'chapter':
            its = s['items']; typed = [x for x in its if 'type' in x]; cnt(its)
            for b in s.get('blocks', []):
                if 'checklist' in b: cnt(b['checklist'])
            summ = {}
            for x in typed: summ[x['type']] = summ.get(x['type'], 0) + 1
            sm = ' '.join(f'{badge(t)}×{n}' for t, n in summ.items()) or f'<span class="mut">{E(ui["no_items_summary"])}</span>'
            v = s.get('verses', 0)
            nodes = [{'k': 'start', 'l': ui['start'], 's': '' if stage else ui['verses'].format(n=v) if v else ui['no_verses'], 'c': C_SE}]
            nodes += [{'k': 'it', 'l': f'#{i+1} {T[x["type"]]["short"]}', 's': x.get('short') or x['where'], 'c': T[x['type']]['color'], **({'b': 1} if x.get('backtrack') else {})} for i, x in enumerate(typed)]
            nodes += [{'k': 'boss', 'l': e, 's': ui['enemy_sub'], 'c': C_BOSS} for e in s.get('enemies', [])]
            nodes += [{'k': 'end', 'l': ui['end'], 's': '', 'c': C_SE}]
            flow = E(json.dumps({'label': 'Walkthrough ' + s['title'], 'nodes': nodes}, ensure_ascii=False, separators=(',', ':')))
            # static text for no-JS / search / text diff; replaced by SVG at runtime
            fallback = '<ol class="flx">' + ''.join(f'<li>{E(n["l"])}{(" · " + E(n["s"])) if n["s"] else ""}</li>' for n in nodes) + '</ol>'
            srcs = s.get('sources', [])
            # folded per-chapter sources (maintainer chose option C): closed by default, one line
            src = (f'<details class="srcf"><summary>{E(ui["sources_n"].format(n=len(srcs)))}</summary><ul>'
                   + ''.join(f'<li><a href="{E(x["url"])}">{E(x["label"])}</a></li>' for x in srcs) + '</ul></details>') if srcs else ''
            secs.append(f'''<details class="ch" id="{E(s['id'])}"{op}><summary><h2>{hud_title(s['title'], ui)}</h2><span class="cnt">{len(typed)} {E(ui['unit'])}</span></summary>
<p class="sm">{sm}</p>{('<p class="rts">' + ''.join(rchip(r) for r in s['routes']) + '</p>') if s.get('routes') else ''}{area_head(s) if 'area' in s and area_head else ''}{smaps(s)}{blocks(s.get('blocks', []))}
''' + ('' if s.get('flow') is False else f'''<h3>{E(ui['walkthrough'])}</h3><div class="lgk"><span style="--k:{C_SE}">{E(ui['legend_se'])}</span><span style="--k:{C_BOSS}">{E(ui['legend_boss'])}</span><span class="dash" style="--k:#f59e0b">{E(ui['legend_back'])}</span></div><p class="fhint">{E(ui['scroll_hint'])}</p><div class="flow" data-flow="{flow}">{fallback}</div>
<p class="lg">{E(ui['flow_note'])}</p>
''') + f'''<h3>{E(ui['checklist'])}</h3><ul class="ck">{checklist(its) or f'<li class="mut">{E(ui["no_items"])}</li>'}</ul>
<h3>{E(ui['tips'])}</h3><ul>{''.join(f"<li>{sanitize_inline(t)[0]}</li>" for t in s.get('tips', []))}</ul>
''' + src + '</details>')
        else:
            for b in s['blocks']:
                if 'checklist' in b: cnt(b['checklist'])
            rts = ('<p class="rts">' + ''.join(rchip(r) for r in s['routes']) + '</p>') if s.get('routes') else ''
            secs.append(f'<details id="{E(s["id"])}"{op}><summary><h2>{hud_title(s["title"], ui)}</h2></summary>{rts}{smaps(s)}{blocks(s["blocks"])}</details>')
        if s.get('spoiler'):  # blurred + inert until the reveal button is pressed (template/map.js)
            h = secs[-1].replace('<details class="ch" ', '<details class="ch spl" ', 1).replace('<details id=', '<details class="spl" id=', 1)
            i = h.index('</summary>') + len('</summary>')
            secs[-1] = h[:i] + f'<button type="button" class="spb">{E(ui["spoiler"])}</button><div class="spc" inert>' + h[i:-len('</details>')] + '</div></details>'
    totals = '<ul>' + ''.join(f'<li>{badge(t)} {E(T[t]["label"])}: <b>{n}</b></li>' for t, n in sorted(counts.items(), key=lambda a: -a[1])) + '</ul>'
    full = {s['id']: s['title'] for s in d['sections']}
    cls = {'main': 'gm', 'side': 'gj', 'ref': 'gr'}
    def pk(it):
        f = full[it['id']]; sub = f.split(' – ', 1)[1] if ' – ' in f else f
        rr = d['sections_by_id'][it['id']].get('routes')
        dr = f' data-r="{E("|".join(rr))}"' if rr else ''
        return f'<a href="#{E(it["id"])}" data-s="{E(it["id"])}"{dr} title="{E(f)}" aria-label="{E(f)}"><b>{E(it["short"])}</b><span>{E(sub)}</span></a>'
    sroutes = [r for r in rcol if any(r in s.get('routes', []) for s in d['sections'])]
    picker = (f'<div class="rtf" role="group" aria-label="{E(ui["route_filter"])}"><button type="button" aria-pressed="true" data-r="">{E(ui["route_all"])}</button>'
              + ''.join(f'<button type="button" aria-pressed="false" data-r="{E(r)}" style="--c:{rcol[r]}">{E(r)}</button>' for r in sroutes) + '</div>') if sroutes else ''
    picker += ''.join(f'<div class="pg"><h2 class="pgh">{E(g["title"])}</h2><div class="grid {cls[g["style"]]}">' + ''.join(pk(i) for i in g['items']) + '</div></div>' for g in d['picker'])
    cfg = json.dumps({'key': d['storage_key'], 'lang': d.get('lang', 'th'), 'ui': {k: ui[k] for k in ('collected', 'unit', 's_cleared', 's_playing', 's_state')}}, ensure_ascii=False).replace('</', '<\\/')
    js = (TPL / 'state.js').read_text(encoding='utf-8') + '\n' + (TPL / 'app.js').read_text(encoding='utf-8') + ((TPL / 'map.js').read_text(encoding='utf-8') if feat else '') + ((TPL / 'blocks.js').read_text(encoding='utf-8') if ext else '')
    # Must match template/page.html exactly: <script>const GG={{config}};\n{{js}}</script>
    # The head boot script is hashed too (it does not contain {{ }} placeholders).
    script = 'const GG=' + cfg + ';\n' + js
    tpl = (TPL / 'page.html').read_text(encoding='utf-8')
    bodies = [script if '{{' in raw else raw for raw in re.findall(r'<script>(.*?)</script>', tpl, flags=re.S)]
    if not bodies: raise Bad('template has no inline script')
    hashes = [base64.b64encode(hashlib.sha256(s.encode('utf-8')).digest()).decode('ascii') for s in bodies]
    # style attributes (badge colors, legend, svg) need 'unsafe-inline'. A style hash would
    # disable that keyword, so styles are not hashed. Scripts are hashed per page because GG= changes.
    csp = (
        "default-src 'self'; "
        "script-src 'self' " + ' '.join(f"'sha256-{h}'" for h in hashes) + "; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "connect-src https://api.github.com; "
        "object-src 'none'; base-uri 'none'"
    )
    hero = ''
    hp = Path(base) / 'hero.webp'
    if hp.is_file():
        wh = img_size(hp.read_bytes()) or (1280, 480)
        hero = f'<img src="hero.webp" width="{wh[0]}" height="{wh[1]}" alt="{E(d.get("hero_alt") or "")}" decoding="async">'
    ref = d.get('profile') == 'reference'
    root = d.get('site_root', '../../')
    section = d.get('section')
    if section:
        here = 'page' if d.get('section_here') else 'location'
        def nav_a(key, href, label):
            cur = f' aria-current="{here}"' if section == key else ''
            return f'<a href="{E(href)}"{cur}>{E(label)}</a>'
        site_nav = '<nav class="sitenav" aria-label="เมนูหลัก">' + nav_a('games', root + 'index.html', 'Game Guides') + nav_a('controllers', root + 'controllers/index.html', 'Controller Guide') + '</nav>'
    else:
        site_nav = ''
    # style.css lives in template/, so url("fonts/…") is correct for index.html.
    # Built guides inline that CSS at guides/<game>/, where the same files are two levels up.
    css = (TPL / 'style.css').read_text(encoding='utf-8') + ((TPL / 'map.css').read_text(encoding='utf-8') if feat else '') + ((TPL / 'blocks.css').read_text(encoding='utf-8') if ext else '')
    css = css.replace('url("fonts/', 'url("../../template/fonts/')
    if d.get('accent'): css += accent_css(d['accent'])
    rep = {'lang': E(d.get('lang', 'th')), 'title': E(d['title']), 'heading': hero_heading(d['heading']), 'slug': E(d.get('game', '')), 'hero': hero, 'picker': picker,
           'intro': blocks(d.get('intro', []), True).replace('{{TOTALS}}', totals), 'sections': '\n'.join(secs).replace('{{TOTALS}}', totals),
           'footer': E(d.get('footer', '')), 'config': cfg, 'csp': csp,
           'css': css, 'js': js,
           'body_attr': ' data-kind="reference"' if ref else '',
           'hero_attr': ' data-hero="contain"' if d.get('hero_fit') == 'contain' else '',
           'back_href': E(d.get('back_href') or '../../index.html'),
           'back_label': E(d.get('back_label') or 'กลับไปคู่มือทั้งหมด'),
           'cleared': '' if ref else CLEARED_BTN,
           'hero_over': E(d.get('ui', {}).get('hero_over') or ('Controller Guide' if ref else ui['hero_over'])),
           'hero_stats': '' if ref else ('<dl class="hs">' + ''.join(f'<div><dt>{E(ui[k])}</dt><dd id="{i}">–</dd></div>' for k, i in (('s_collected', 'hs1'), ('s_done', 'hs2'), ('s_state', 'hs3'))) + '</dl>'),
           'site_nav': site_nav}
    rep.update({f'ui.{k}': E(v) for k, v in ui.items()})
    return re.sub(r'\{\{([\w.]+)\}\}', lambda m: rep[m.group(1)], tpl), counts

def guard(page):
    """Final scan of built HTML. Allows builder map <img> (data URI or plain relative path) and JS property assignments inside <script>."""
    scan = re.sub(r'<script\b[^>]*>.*?</script>', '', page, flags=re.S | re.I)
    scan = re.sub(r'<img\b[^>]*\bsrc="data:image/(?:webp|jpe?g|png);base64,[^"]*"[^>]*>', '', scan, flags=re.I)
    # relative image (root "images": "files"): only the exact attribute set the builder emits, no scheme, no "..", no "//"
    scan = re.sub(r'<img src="(?![^"]*(?:\.\.|//))[A-Za-z0-9_][A-Za-z0-9_./-]*\.(?:webp|jpe?g|png)"(?: width="\d+" height="\d+")? alt="[^"<>]*"(?: loading="lazy")? decoding="async">', '', scan)
    # Self-hosted font preload only. Any other <link href> (CDN, stylesheet, script) still fails.
    scan = re.sub(r'<link rel="preload" href="(?:\.\./\.\./)?template/fonts/[A-Za-z0-9._-]+\.woff2" as="font" type="font/woff2" crossorigin>', '', scan)
    # on\w+ must be the whole attribute name. content= and aria-controls= contain that
    # substring but are not event handlers; .onchange= inside <script> is removed above.
    return re.findall(r'<iframe|<script[^>]+src=|<link[^>]+href=|@import|url\(\s*["\']?https?:|(?<![A-Za-z0-9_])on\w+\s*=|<img\b', scan, re.I)

def main():
    ap = argparse.ArgumentParser(description='Build a single-file game guide from data.json')
    ap.add_argument('src', help='guides/<game>/data.json or just <game>')
    ap.add_argument('-o', '--out', help='output .html (default guides/<game>/<data.output>)')
    ap.add_argument('--check', action='store_true', help='validate only')
    a = ap.parse_args()
    p = Path(a.src)
    if not p.suffix: p = ROOT / 'guides' / a.src / 'data.json'
    try: d = json.loads(p.read_text(encoding='utf-8'))
    except FileNotFoundError: sys.exit(f'ERROR: not found: {p}')
    except json.JSONDecodeError as e: sys.exit(f'ERROR: {p} is not valid JSON: {e}')
    errs = validate(d)
    if errs: print('\n'.join('ERROR: ' + e for e in errs), file=sys.stderr); sys.exit(1)
    print(f'OK  schema valid: {len(d["sections"])} sections')
    if a.check: return
    page, counts = render(d, p.parent)
    bad = guard(page)
    if bad: sys.exit(f'ERROR: external resource, event handler, or <img> found: {bad[:3]}')
    bodies = re.findall(r'<script>(.*?)</script>', page, re.S)
    if not bodies: sys.exit('ERROR: missing inline script')
    for body in bodies:
        digest = base64.b64encode(hashlib.sha256(body.encode('utf-8')).digest()).decode('ascii')
        if f"'sha256-{digest}'" not in page:
            sys.exit('ERROR: CSP script hash does not match an inline script')
    out = Path(a.out) if a.out else p.parent / d.get('output', f'{d["game"]}_Guide.html')
    if d.get('images') == 'files' and out.resolve().parent != p.parent.resolve():
        print(f'WARN  "images": "files" -> image paths are relative to {p.parent}; copy its image folders next to {out}', file=sys.stderr)
    out.write_text(page, encoding='utf-8')
    n = len(page.encode())
    print(f'OK  wrote {out}  {n:,} bytes ({n/1024:.0f} KB), {sum(counts.values())} collectibles')
    if n > LIMIT: print(f'WARN  file is over 500 KB ({n/1024:.0f} KB)', file=sys.stderr)

if __name__ == '__main__': main()
