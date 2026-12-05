# data.json schema (v1) — สำหรับโซอี้ / for ZOE (content author)

โซอี้เขียนแค่ไฟล์ `guides/<game>/data.json` แล้วรัน `python3 build.py <game>` ได้ HTML ไฟล์เดียวค่ะ
You only write data.json. Layout, CSS, JS, walkthrough boxes, checklist, search and picker come from `template/`.

## กฎสำคัญ / Rules
- UTF-8 JSON. ข้อความธรรมดา (plain text) จะถูก escape ให้อัตโนมัติ
- ฟิลด์ที่ระบุว่า **inline HTML** ใช้ได้เฉพาะ `<b> <strong> <i> <em> <a href="https://…|#id"> <span class="mut"> <br> <code>` (build จะ error ถ้าใช้แท็กอื่น / no other tags, no scripts, no iframes)
- `key` ของเช็กลิสต์ห้ามซ้ำ และ **อย่าเปลี่ยนหลังเผยแพร่** (เบราว์เซอร์จำการติ๊กด้วย key) / never rename keys after publishing
- ชื่อไฟล์ output ไม่มีเลขเวอร์ชัน / no version numbers in `output`

## Root
| field | type | required | ความหมาย |
|---|---|---|---|
| `game` | string `[A-Za-z0-9_-]` | ✔ | ชื่อโฟลเดอร์เกม เช่น `bayonetta3` |
| `output` | string `*.html` | | ชื่อไฟล์ผลลัพธ์ เช่น `Bayonetta3_Guide_TH.html` (default `<game>_Guide.html`) |
| `lang` | string | | default `th` |
| `title` | string | ✔ | `<title>` ของหน้า |
| `heading` | string | ✔ | หัวเรื่องใหญ่ด้านบน |
| `storage_key` | string | ✔ | prefix localStorage ต่อเกม เช่น `b3guide:` (ต้องไม่ซ้ำกับเกมอื่น) |
| `footer` | string | | บรรทัดท้ายหน้า |
| `ui` | object | | เปลี่ยนข้อความ UI ได้ (ดู `UI` ใน build.py) เช่น `search_placeholder`, `empty`, `unit` |
| `types` | object | ✔ | ประเภทของสะสม (ป้ายสี) |
| `intro` | block[] | | เนื้อหาส่วนแนะนำด้านบน |
| `picker` | group[] | ✔ | ปุ่มในเมนู "เลือกบท" |
| `sections` | section[] | ✔ | บท + หน้าอ้างอิง เรียงตามลำดับที่แสดง |

| `images` | `"embed"`\|`"files"` | | default `embed` (รูปฝังเป็น base64 ในไฟล์ HTML) · `files` = ใช้ `<img src="img/…">` ไฟล์รูปอยู่ข้างไฟล์ HTML (โฟลเดอร์เกม) ไฟล์ HTML เล็กลงมาก |
| `profile` | `"guide"`\|`"reference"` | | default `guide` · `reference` = หน้าอ้างอิงที่ไม่มีเช็กลิสต์ (เช่นคู่มือจอย) ซ่อนปุ่ม Mark as cleared, แถบความคืบหน้า และปุ่มซิงก์ |
| `section` | `"games"`\|`"controllers"` | | ถ้าใส่ จะแสดงเมนูบนสุด Game Guides / Controller Guide · ค่าเริ่มต้นของลิงก์คิดจาก `site_root` (`../../`) |
| `back_href` / `back_label` | string | | ลิงก์ปุ่มกลับ ค่าเริ่มต้น `../../index.html` และ «กลับไปคู่มือทั้งหมด» · `back_href` ต้องเป็นพาธ `.html` แบบสัมพัทธ์ |
| `hero_fit` | `"cover"`\|`"contain"` | | default `cover` · `contain` โชว์ภาพสินค้าทั้งชิ้นบนพื้นเข้ม |
| `hero_alt` | string | | คำอธิบายภาพ hero |
| `accent` | `"#rrggbb"` | | สีประจำเกม หยิบจากภาพปก/key art · build ใช้แค่เฉดสีกับความสด แล้วคำนวณความสว่างให้อ่านออกทั้งธีมสว่างและมืดเอง (ลิงก์ ปุ่มหลัก แถบความคืบหน้า ช่องติ๊ก ไฮไลต์) · ไม่ใส่ = Controller Blue |
| `ui.ch_over` | string | | ป้ายบรรทัดเล็กเหนือชื่อบทแบบ HUD เมื่อชื่อบทขึ้นต้นด้วยเลข เช่น `"01 – ..."` → `CHAPTER 01` · ค่าเริ่มต้น `Chapter` (`Stage` เมื่อ `chapter_mode: "stage"`) · เช่น `Area`, `Mission` |
| `worldMap` | object | | แผนที่โลกคลิกได้ (ดูหัวข้อ worldMap) |
| `unlocks` | unlock[] | | ability/กุญแจ/อีเวนต์ที่เปิดทาง (ดูหัวข้อ worldMap) |
| `chapter_mode` | `"verse"`\|`"stage"` | | default `verse` · `stage` = เกมแบบด่าน (stage-based): ไม่มีคำว่า Verse ในกล่องเริ่มบท, `verses` ไม่บังคับ, ข้อความ UI ตั้งต้นเปลี่ยนเป็น «เลือกด่าน / เริ่มด่าน / จบด่าน» (ยัง override ด้วย `ui` ได้) · ใช้แทนการแก้ขัดด้วย `ui.no_verses` |

## types
```json
"types": { "Fig": {"label": "Figure Box (โมเดล 3D)", "short": "Fig", "color": "#34d399"} }
```
`short` = ข้อความบนป้ายสี (สั้นๆ), `label` = ชื่อเต็มในเช็กลิสต์/สรุปรวม, `color` = #hex

## section (kind = "chapter") — บทที่มี Walkthrough
| field | type | |
|---|---|---|
| `id` | string ✔ | anchor เช่น `c1` (ห้ามซ้ำ, ห้ามใช้ `intro`) |
| `kind` | `"chapter"` ✔ | |
| `title` | string ✔ | เช่น `Chapter 1 – Scrambling for Answers` (ส่วนหลัง ` – ` จะโชว์ใต้ปุ่มใน picker) |
| `open` | bool | default true |
| `verses` | int ✔ | จำนวน Verse (0 = "ไม่มี Verse") · ไม่บังคับและไม่แสดงเมื่อ root `chapter_mode` = `"stage"` |
| `enemies` | string[] | ชื่อศัตรู/บอส → กล่องขอบชมพูท้าย Walkthrough |
| `items` | item[] ✔ | ของสะสมเรียงตามเส้นทาง (ว่าง `[]` ได้) |
| `tips` | inline-HTML[] | ทิปบอส/การสู้ |
| `sources` | `{label,url}`[] | ลิงก์แหล่งท้ายบท แสดงเป็นแถบพับ "แหล่งข้อมูล (n)" ที่ปิดไว้ก่อน กดแล้วกางเป็นรายการลิงก์ |
| `flow` | bool | default true · `false` = ซ่อนไดอะแกรม Walkthrough แนวนอน (หัวข้อ, legend, กล่อง) ของบทนี้ เช็กลิสต์/ทิปยังอยู่ |
| `blocks` | block[] | เนื้อหาเพิ่ม (แบบเดียวกับ page) แสดงต่อจากแมพ ก่อน Walkthrough · checklist ในนี้นับรวมในสรุป |
| `maps` | map[] | ภาพประกอบ/แผนที่ของบท แสดงใต้หัวบท ก่อน `blocks` (ดูหัวข้อ maps) |
| `routes` | string[] | ชื่อเส้นทางที่บทนี้อยู่ เช่น `["Spare Dyson"]` → ชิปสีใต้หัวบท + ปุ่มกรองเส้นทางในเมนู «เลือกบท» (บทที่ไม่มี `routes` = ทุกเส้นทาง แสดงเสมอ) · ใช้กับ page ได้ด้วย · ชื่อห้ามมี `\|` |

### item (ใช้ทั้งใน chapter.items และ block checklist)
| field | type | |
|---|---|---|
| `key` | string ✔ | id ของ checkbox เช่น `c1-0` |
| `type` | string | key ใน `types` → มีป้ายสี, นับในสรุป, และเป็นกล่องใน Walkthrough |
| `label` | string | ใช้แทน `type` สำหรับของที่ไม่ใช่ประเภทหลัก (เช่น `Fast Food ×4`) → ไม่นับ/ไม่ขึ้น Walkthrough |
| `short` | string | สรุปตำแหน่งสั้นๆ (ไทย) → ข้อความในกล่อง Walkthrough และขึ้นต้นบรรทัดเช็กลิสต์ `short — where` |
| `where` | string ✔ | คำอธิบายตำแหน่งเต็ม (ไทย) |
| `en` | string | ต้นฉบับภาษาอังกฤษ (บรรทัดเล็ก "EN:") |
| `backtrack` | bool | true = ต้องย้อนกลับ/หันหลัง → กล่องเส้นประ |

กล่อง Walkthrough ตัดบรรทัดอัตโนมัติด้วยการวัดความกว้างจริงในเบราว์เซอร์ (รองรับภาษาไทยด้วย Intl.Segmenter) ไม่ต้องใส่ขึ้นบรรทัดเองค่ะ ข้อความยาวแค่ไหนก็ไม่ล้น (กล่องสูงขึ้นแทน) แต่แนะนำ `short` ≲ 60 ตัวอักษร

## section (kind = "page") — หน้าอ้างอิง/ตาราง/หมายเหตุ
`{ "id": "ref-w", "kind": "page", "title": "อาวุธทั้งหมด", "open": true, "blocks": [ ... ] }`

### block — แต่ละ block มี key เดียวจากนี้
| block | ผลลัพธ์ |
|---|---|
| `{"h2": "text"}` | หัวข้อ (ใช้ใน intro) |
| `{"h3": "text"}` | หัวข้อย่อย |
| `{"p": "inline HTML", "class": "note"\|"src"\|"lg"}` | ย่อหน้า (`note` = กล่องเน้น, `src` = แหล่งที่มา ตัวเล็ก) |
| `{"list": ["inline HTML", ...]}` | bullet list |
| `{"olist": ["inline HTML", ...]}` | ลิสต์ตัวเลข 1. 2. 3. (เหมาะกับขั้นตอน/เส้นทาง) |
| `{"table": {"head": ["A","B"], "rows": [["a","b"]]}}` | ตาราง (plain text, จำนวนช่องต้องเท่า head) |
| `{"table": {"head": […], "rows": […], "keys": ["ach-1", …]}}` | ตารางติ๊กได้ เช่นรายการ Achievement: `keys` หนึ่งค่าต่อแถว (กฎเดียวกับ `key` ของเช็กลิสต์ ห้ามซ้ำ ห้ามเปลี่ยน) → ช่องติ๊กคอลัมน์แรก จำในเบราว์เซอร์ + ซิงก์ Gist และนับในแถบความคืบหน้า (ไม่นับใน `totals`) |
| `{"table": {"head": ["รายการ","ค่า","แหล่งที่มา"], "rows": […], "bare": [1]}}` | ไม่ต้องแสดงชื่อคอลัมน์ซ้ำบนมือถือ: `bare` คือเลขคอลัมน์ (นับจาก 0, ห้ามเป็น 0) ที่ตอนตารางเรียงเป็นการ์ดบนจอแคบจะไม่โชว์ป้ายชื่อคอลัมน์ เช่นคอลัมน์ "ค่า" ในตารางสเปก หัวตารางบนจอกว้างยังอยู่ครบ |
| `{"sources_index": true}` | รวม `sources` ของทุกบท (kind chapter) เป็นรายการเดียว จัดกลุ่มตามบท หัวกลุ่มลิงก์กลับไปที่บท ใช้ในหัวข้อแหล่งข้อมูลล่างสุดของคู่มือ build สร้างให้เอง ห้ามพิมพ์ลิงก์ซ้ำเอง |
| `{"boss": {"name": "…", "phases": [{"label": "เฟส 1", "moves": ["inline HTML"], "steps": ["inline HTML"]}], "note": "inline HTML"}}` | การ์ดบอสขอบชมพู: แต่ละเฟสมีหัวข้อ, ท่าโจมตี (bullet) และวิธีรับมือ (ลำดับ 1. 2. 3.) · `label`/`moves`/`steps`/`note` ไม่บังคับ |
| `{"branch": {"choices": [{"at": "s8", "options": [{"label": "…", "result": "…", "locked_until": "…"}]}], "routes": [{"name": "…", "sections": ["s1", "a9"]}]}}` | ผังทางเลือก/เส้นทาง: `at` = section id (เป็นชิปลิงก์) หรือข้อความ · `result` ที่ตรงกับชื่อเส้นทางจะเป็นชิปสีเดียวกัน · `locked_until` = ป้าย 🔒 «ปลดล็อกหลัง …» · `routes[].sections` = section id เรียงตามลำดับเล่น → ชิปลิงก์ด่านต่อกันด้วยลูกศร (build ตรวจว่า id มีจริง) |
| `{"endings": [{"name": "…", "how": "inline HTML", "text": "inline HTML"}]}` | รายการฉากจบ: `name` + เงื่อนไข `how` แสดงตลอด, `text` เบลอไว้ กดปุ่มทีละแถวเพื่อเปิด/ปิดสปอยล์ |
| `{"checklist": [item, ...]}` | เช็กลิสต์ติ๊กได้ (นับรวมในสรุป) |
| `{"totals": true}` | สรุปจำนวนของสะสมทุกประเภท (คำนวณให้อัตโนมัติ) |
| `{"unlocks": true}` | ตาราง unlocks จาก root `unlocks` (ได้ที่ไหน ลิงก์ไปพื้นที่ เปิดพื้นที่ไหน) · ชิปเงื่อนไขในหัวพื้นที่จะลิงก์มาที่แถวนี้ |
| `{"file": {"href": "manual.pdf", "label": "คู่มือ PDF"}}` | ลิงก์ไฟล์ PDF ที่อยู่โฟลเดอร์เดียวกับ data.json ชื่อไฟล์เท่านั้น ห้ามมีพาธ |

หน้า `kind: "page"` ใส่ `"gallery": true` ได้ รูปใน `maps` จะเรียงเป็นการ์ด เพิ่มจอยรุ่นใหม่: ดูหัวข้อ Controller Guide ใน `README.md`

## maps (chapter และ page)
`"maps": [{"file": "img/s1.webp", "caption": "…", "credit": "…", "callouts": [{"n": 1, "x": 12.5, "y": 60, "text": "ลังกระสุน"}]}]`
- `file` = พาธสัมพัทธ์ในโฟลเดอร์เกม (webp/jpg/png, แนะนำไม่เกิน ~300 KB) · `caption` ข้อความใต้ภาพ · `credit` เครดิตภาพ (ตัวเล็ก)
- `callouts` (ไม่บังคับ): หมุดตัวเลขบนภาพ `x`/`y` เป็น % ของความกว้าง/สูงของภาพ (0–100, จุดกึ่งกลางหมุด) · `n` ควรตรงกับเลขขั้นตอนใน `olist` ของบท · `text` → รายการคำอธิบายใต้ภาพ · เหมาะกับเกม side-scroller ที่ไม่มีแผนที่ให้ปักหมุด
- ฟีเจอร์เสริมทั้งหมดในหัวข้อนี้และ block `boss`/`branch`/`endings`/ตารางติ๊กได้/`routes` ใช้ CSS/JS จาก `template/blocks.*` ซึ่งถูกฝังเฉพาะเกมที่ใช้

## worldMap / unlocks / area (ไม่บังคับ สำหรับเกมแนว metroidvania)
- `worldMap`: `{image, width, height, source{label,url}, labelStyle{fontSizePctOfWidth, fontFamily, fontWeight}, areas:[{id, name, no, polygons:[[[x,y],…]], hotspot{x,y,w,h}, label{text,x,y,anchor,box{x,y,w,h},leader:[[x1,y1],[x2,y2]]}, labelColor}]}` — ทุกพิกัดเป็น % ของรูป · `id` ต้องตรงกับ section · ไม่มี polygons ใช้ hotspot แทน · ถ้า section ไหนมี `maps` เป็นรูปเดียวกับ `image` แผนที่คลิกได้จะแทนรูปนั้น (ไม่งั้นขึ้นบนสุดของ intro)
- `unlocks`: `[{id, name, type, get, get_area, opens[], note}]` · `get_area`/`opens` = section id
- chapter `area`: `{requires[], connections[{to, via, requires[]}], gated[{what, requires[]}], bosses[]}` → หัวพื้นที่ (ชิปเงื่อนไข ทางเชื่อม ของที่ต้องกลับมาเอา) · `requires` = unlock id
- section `spoiler: true` → เนื้อหาเบลอ กดปุ่มก่อนถึงจะอ่านได้
- build ตรวจว่า id ทั้งหมดชี้ไปที่ section/unlock ที่มีจริง

## picker
```json
"picker": [ {"title": "เนื้อเรื่องหลัก", "style": "main", "items": [{"id": "c1", "short": "1"}]} ]
```
`style`: `main` (5 คอลัมน์), `side` (4), `ref` (4, โชว์แค่ `short`). `id` ต้องมีใน sections

## Minimal example
```json
{
 "game": "mygame", "output": "MyGame_Guide_TH.html", "title": "My Game – คู่มือ", "heading": "🎮 My Game คู่มือ",
 "storage_key": "mygame:", "footer": "ทำโดยโซอี้",
 "ui": {"search_placeholder": "ค้นหา…"},
 "types": {"Gem": {"label": "อัญมณี (Gem)", "short": "Gem", "color": "#a78bfa"}},
 "intro": [{"p": "ติ๊กช่องเมื่อเก็บของแล้ว"}, {"h2": "รวมของสะสม"}, {"totals": true}],
 "picker": [{"title": "บท", "style": "main", "items": [{"id": "c1", "short": "1"}]},
            {"title": "อ้างอิง", "style": "ref", "items": [{"id": "notes", "short": "หมายเหตุ"}]}],
 "sections": [
  {"id": "c1", "kind": "chapter", "title": "Chapter 1 – Start", "verses": 3, "enemies": ["Slime King"],
   "items": [{"key": "c1-0", "type": "Gem", "short": "หลังน้ำตก", "where": "เดินอ้อมหลังน้ำตกด้านซ้าย", "en": "Behind the waterfall."},
             {"key": "c1-1", "type": "Gem", "short": "ย้อนกลับไปห้องแรก", "where": "หลังได้กุญแจ กลับไปห้องแรก", "backtrack": true}],
   "tips": ["หลบท่ากระแทกพื้นแล้ว<b>ตีหลัง</b>"],
   "sources": [{"label": "Wiki", "url": "https://example.com/c1"}]},
  {"id": "notes", "kind": "page", "title": "หมายเหตุ", "blocks": [{"list": ["ยังไม่ยืนยันจำนวน Gem"]}]}
 ]
}
```
ตรวจอย่างเดียว / validate only: `python3 build.py mygame --check`
