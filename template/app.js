/* game-guides runtime: walkthrough SVG layout, checklist+storage, counters, search, chapter picker */
(()=>{ // 1) Walkthrough: lay out boxes, wrap text by measuring real glyph widths -> never overflows
const NS='http://www.w3.org/2000/svg',C=5,W=170,GX=30,GY=34,LH=18,PAD=14,MAXW=W-2*PAD-6;
const seg=(()=>{try{const s=new Intl.Segmenter(GG.lang||'th',{granularity:'word'});return t=>[...s.segment(t)].map(x=>x.segment)}catch(e){return t=>t.split(/(\s+)/)}})();
const ms=document.createElementNS(NS,'svg');ms.setAttribute('class','fl');ms.setAttribute('aria-hidden','true');ms.style.cssText='position:absolute;left:-9999px;top:0;width:10px;height:10px;visibility:hidden';document.body.appendChild(ms);
const mt={};['nl','nd'].forEach(c=>{const t=document.createElementNS(NS,'text');t.setAttribute('class',c);ms.appendChild(t);mt[c]=t});
const wd=(c,s)=>{mt[c].textContent=s;return mt[c].getComputedTextLength()};
function wrap(text,c){if(!text)return[];const L=[];let cur='';
 for(const tk of seg(text)){const n=cur+tk;if(wd(c,n.trim())<=MAXW){cur=(cur||/\S/.test(tk))?n:'';continue}
  if(cur.trim())L.push(cur.trim());cur=/\S/.test(tk)?tk:'';
  while(cur&&wd(c,cur)>MAXW){let i=1;const a=[...cur];while(i<a.length&&wd(c,a.slice(0,i+1).join(''))<=MAXW)i++;while(i<a.length&&/[\u0E31\u0E34-\u0E3A\u0E47-\u0E4E\u0300-\u036f]/.test(a[i]))i++;L.push(a.slice(0,i).join(''));cur=a.slice(i).join('')}}
 if(cur.trim())L.push(cur.trim());return L}
const el=(n,a,p)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e};
function render(box){const F=JSON.parse(box.dataset.flow),N=F.nodes;
 const lab=N.map(n=>wrap(n.l,'nl')),sub=N.map(n=>wrap(n.s,'nd'));
 const hs=N.map((n,i)=>Math.max(54,21+(lab[i].length-1)*LH+(sub[i].length?19+(sub[i].length-1)*LH:0)+14));
 const rows=[];for(let r=0;r<N.length;r+=C)rows.push([...Array(Math.min(C,N.length-r)).keys()].map(j=>r+j));
 const pos=[],rowof=[];let y=14;rows.forEach((row,ri)=>{const rh=Math.max(...row.map(k=>hs[k]));row.forEach((k,j)=>{const c=ri%2?C-1-j:j;pos[k]=[14+c*(W+GX),y];rowof[k]=ri});y+=rh+GY});
 const TW=14+C*(W+GX),TH=y-GY+16;const sv=el('svg',{class:'fl',viewBox:`0 0 ${TW} ${TH}`,width:TW,role:'img','aria-label':F.label});
 for(let k=0;k<N.length-1;k++){const[x1,y1]=pos[k],[x2,y2]=pos[k+1];let d;if(rowof[k]===rowof[k+1]){const ym=y1+27;d=`M${x2>x1?x1+W:x1} ${ym}H${x2>x1?x2:x2+W}`}else d=`M${x1+W/2} ${y1+hs[k]}V${y2}`;el('path',{d,class:'ed'+(N[k+1].b?' bk':''),'marker-end':'url(#ah)'},sv)}
 N.forEach((n,i)=>{const[x,y]=pos[i],h=hs[i],g=el('g',{'data-n':1},sv);el('title',{},g).textContent=n.l+(n.s?' · '+n.s:'');
  const r={class:'nb',x,y,width:W,height:h,rx:8,stroke:n.c,'stroke-width':n.k==='boss'?2:1.3};if(n.b)r['stroke-dasharray']='4 3';el('rect',r,g);
  el('rect',{x,y,width:6,height:h,rx:3,fill:n.c},g);const cx=x+W/2+3;let ty=y+21;
  const put=(L,c)=>{if(!L.length)return;const t=el('text',{x:cx,y:ty,class:c},g);L.forEach((s,j)=>{const sp=el('tspan',{x:cx,dy:j?LH:0},t);sp.textContent=s});ty+=(L.length-1)*LH};
  put(lab[i],'nl');ty+=LH+4;put(sub[i],'nd')});
 box.replaceChildren(sv)}
const all=()=>{document.querySelectorAll('.flow[data-flow]').forEach(render);mt.nl.textContent=mt.nd.textContent=''};all();
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(all);})();

const K=GG.key;const LS={g(k){try{return localStorage.getItem(k)}catch(e){return null}},s(k,v){try{localStorage.setItem(k,v)}catch(e){}}};document.querySelectorAll('input[data-k]').forEach(c=>{c.checked=LS.g(K+c.dataset.k)==='1';c.onchange=()=>{LS.s(K+c.dataset.k,c.checked?'1':'0');pg()}});
function pg(){const a=[...document.querySelectorAll('input[data-k]')];const el=document.getElementById('prog');if(!a.length){el.textContent='';return}const l=document.createElement('span');l.className='pgl';l.textContent=GG.ui.collected+' ';el.replaceChildren(l,a.filter(x=>x.checked).length+'/'+a.length)}pg();
document.getElementById('q').oninput=e=>{const v=e.target.value.toLowerCase().trim();document.querySelectorAll('main details').forEach(d=>{let any=false;d.querySelectorAll('.ck li,tr').forEach(li=>{const m=!v||li.textContent.toLowerCase().includes(v);li.classList.toggle('hide',!m&&li.tagName!=='TR'||(!m&&li.querySelector('td')));if(m)any=true});const show=!v||any||d.textContent.toLowerCase().includes(v);d.classList.toggle('hide',!show);if(v&&show)d.open=true})};
(()=>{const q=document.getElementById('q'),hdr=document.querySelector('header'),bar=document.querySelector('#pbar i'),em=document.getElementById('empty');
const setH=()=>document.documentElement.style.setProperty('--hh',hdr.offsetHeight+8+'px');setH();addEventListener('resize',setH);if(window.ResizeObserver)new ResizeObserver(setH).observe(hdr);
/* Mobile: search lives behind #qb so the sticky header stays one row. Closing clears the query. */
const qb=document.getElementById('qb');const qOpen=on=>{hdr.classList.toggle('sq',on);qb.setAttribute('aria-expanded',on?'true':'false');if(on)q.focus();else if(q.value){q.value='';q.oninput({target:q})}};
if(qb)qb.addEventListener('click',()=>qOpen(!hdr.classList.contains('sq')));
const secs=[...document.querySelectorAll('main details')];const open0=new Map(secs.map(d=>[d,d.open]));
secs.forEach(d=>{const c=d.querySelector('.cnt');const b=[...d.querySelectorAll('input[data-k]')];if(!c||!b.length)return;let was=null;const u=()=>{const n=b.filter(x=>x.checked).length,full=n===b.length;c.textContent=n+'/'+b.length+' '+GG.ui.unit;c.classList.toggle('done',full);if(was===false&&full){c.classList.remove('lvl');void c.offsetWidth;c.classList.add('lvl')}was=full};b.forEach(x=>x.addEventListener('change',u));u()});
/* Tick feedback: replay the pop on the row that was just checked. */
document.querySelectorAll('.ck input[data-k]').forEach(x=>x.addEventListener('change',()=>{const li=x.closest('li');if(!li||!x.checked)return;li.classList.remove('tick');void li.offsetWidth;li.classList.add('tick')}));
document.addEventListener('animationend',e=>{const t=e.target;if(e.animationName==='gg-row')t.classList.remove('tick');else if(e.animationName==='gg-lvl')t.classList.remove('lvl')});
const all=[...document.querySelectorAll('input[data-k]')];const up=()=>{bar.style.width=(all.length?all.filter(x=>x.checked).length/all.length*100:0)+'%'};all.forEach(x=>x.addEventListener('change',up));up();
const run=q.oninput;let t;q.oninput=e=>{clearTimeout(t);t=setTimeout(()=>{run(e);const v=q.value.trim();if(!v)secs.forEach(d=>{d.open=open0.get(d)});em.style.display=v&&secs.every(d=>d.classList.contains('hide'))?'block':'none'},120)};
q.addEventListener('keydown',e=>{if(e.key==='Escape'){if(hdr.classList.contains('sq')){qOpen(false);qb.focus()}else{q.value='';q.oninput({target:q})}}});})();
(()=>{const b=document.getElementById('pkb'),p=document.getElementById('pk'),bg=document.getElementById('pkbg'),cur=document.getElementById('pkc'),x=p.querySelector('.pkx');
const links=[...p.querySelectorAll('a[data-s]')];
const open=()=>{p.hidden=false;bg.hidden=false;b.setAttribute('aria-expanded','true');const c=p.querySelector('a[aria-current=true]');(c||links[0]).focus({preventScroll:true});if(c&&c.offsetTop+c.offsetHeight>p.clientHeight-8)p.scrollTop=c.offsetTop-(p.clientHeight-c.offsetHeight)/2};
const close=(f)=>{p.hidden=true;bg.hidden=true;b.setAttribute('aria-expanded','false');if(f)b.focus({preventScroll:true})};
b.onclick=()=>p.hidden?open():close(true);x.onclick=()=>close(true);bg.onclick=()=>close(true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!p.hidden){close(true)}});
document.addEventListener('pointerdown',e=>{if(!p.hidden&&!p.contains(e.target)&&!b.contains(e.target))close(false)});
links.forEach(a=>a.addEventListener('click',e=>{const t=document.getElementById(a.dataset.s);if(t&&t.tagName==='DETAILS')t.open=true;close(false)}));
p.addEventListener('keydown',e=>{if(!/^Arrow/.test(e.key))return;const i=links.indexOf(document.activeElement);if(i<0)return;e.preventDefault();const d={ArrowRight:1,ArrowDown:1,ArrowLeft:-1,ArrowUp:-1}[e.key];links[(i+d+links.length)%links.length].focus()});
const short={};links.forEach(a=>short[a.dataset.s]=a.querySelector('b')?a.querySelector('b').textContent:'');
const targets=links.map(a=>document.getElementById(a.dataset.s)).filter(Boolean);
const mark=id=>{links.forEach(a=>a.setAttribute('aria-current',a.dataset.s===id?'true':'false'));cur.textContent=id&&id!=='intro'?'· '+short[id]:''};
let tk=0;const upd=()=>{tk=0;const y=document.querySelector('header').getBoundingClientRect().bottom+12;let id='intro',best=-1e9;for(const t of targets){const tp=t.getBoundingClientRect().top;if(tp<=y&&tp>best&&!t.classList.contains('hide')){best=tp;id=t.id}}mark(id)};
addEventListener('scroll',()=>{if(!tk)tk=requestAnimationFrame(upd)},{passive:true});upd();})();
/* Picker tiles show each section's checklist progress as a thin bar; a full section is "cleared"
   (.won: accent tile + check). The count is added to the accessible name, which aria-label otherwise fixes. */
(()=>{const p=document.getElementById('pk');if(!p)return;const rows=[];
p.querySelectorAll('.grid a[data-s]').forEach(a=>{const d=document.getElementById(a.dataset.s);const bx=d?[...d.querySelectorAll('input[data-k]')]:[];if(!bx.length)return;const i=document.createElement('i');i.className='pc';i.setAttribute('aria-hidden','true');i.innerHTML='<s></s><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5L20 7"/></svg>';a.append(i);rows.push([a,bx,i.firstChild,a.getAttribute('aria-label')||''])});
if(!rows.length)return;
const u=()=>{for(const[a,bx,bar,t]of rows){const n=bx.filter(x=>x.checked).length,m=bx.length;bar.style.width=(n/m*100).toFixed(1)+'%';a.classList.toggle('won',n===m);const l=t+' · '+GG.ui.collected+' '+n+'/'+m;a.setAttribute('aria-label',l);a.title=l}};
document.addEventListener('change',e=>{if(e.target.matches&&e.target.matches('input[data-k]'))u()});u()})();
/* Optional checklist sync via one secret GitHub Gist (checklist.json).
   Checklist arrays stay under each game slug. Cleared dates live in _cleared
   {"<slug>":"<ISO>"} and never replace those arrays.
   Merge: checklist union on load; cleared union (earlier date wins).
   Writes read-modify-write and replace only this game's checklist key, or
   only this game's entry inside _cleared. Token travels only in the
   Authorization header to api.github.com. */
(()=>{const CF=GGState.SYNC_KEY,SLUG=GGState.slugOf(GG.key);
const $=i=>document.getElementById(i),btn=$('syb'),st=$('sys'),dlg=$('syd');
const boxes=[...document.querySelectorAll('input[data-k]')],keys=new Set(boxes.map(c=>c.dataset.k));
const ID_RE=GGState.ID_RE,TK_RE=GGState.TK_RE;
const cfg=()=>{try{return GGState.syncConfig(LS.g(CF))}catch(e){return null}};
const say=(t,err)=>{if(!st||!btn)return;st.textContent=t;st.classList.toggle('err',!!err);const k=!t?'':err?'err':/กำลัง/.test(t)?'busy':/ออฟไลน์/.test(t)?'off':'ok';if(k)btn.dataset.s=k;else delete btn.dataset.s;btn.title=btn.ariaLabel=t?'ตั้งค่าซิงก์ · '+t:'ตั้งค่าซิงก์'};
const checked=()=>boxes.filter(b=>b.checked).map(b=>b.dataset.k).sort();
const msg=e=>!navigator.onLine||e instanceof TypeError?['ออฟไลน์ ใช้ข้อมูลในเครื่อง',0]:e===401||e===403?['ซิงก์ไม่สำเร็จ: token ไม่ถูกต้องหรือหมดอายุ',1]:e===404?['ซิงก์ไม่สำเร็จ: ไม่พบ Gist',1]:e==='nofile'?['ซิงก์ไม่สำเร็จ: ไม่พบไฟล์ checklist.json ใน Gist',1]:['ซิงก์ไม่สำเร็จ ใช้ข้อมูลในเครื่อง',1];
const localMap=()=>{try{return GGState.normCleared(JSON.parse(LS.g(GGState.CLEARED_KEY)||'{}'))}catch(e){return {}}};
const saveMap=m=>{try{LS.s(GGState.CLEARED_KEY,JSON.stringify(m))}catch(e){}};
const paintClr=()=>{const b=$('clr');if(!b)return;const on=!!localMap()[SLUG];b.setAttribute('aria-pressed',on?'true':'false');const t=$('clrl');if(t)t.textContent=on?'Cleared':'Mark as cleared';const i=b.querySelector('.clr-i');if(i)i.hidden=!on};
let busy=false,localRev=0,gate=Promise.resolve();
const enqueue=fn=>{const run=gate.then(fn,fn);gate=run.then(()=>{},()=>{});return run};
async function push(){const c=cfg();if(!c)return;const o=await GGState.gistRead(c);await GGState.gistWrite(c,GGState.writeChecklist(o,SLUG,checked()))}
async function pushClear(iso){const c=cfg();if(!c)return;const o=await GGState.gistRead(c);await GGState.gistWrite(c,GGState.writeCleared(o,SLUG,iso))}
let t;const later=()=>{if(!cfg()||busy)return;clearTimeout(t);say('กำลังซิงก์…');t=setTimeout(()=>enqueue(()=>push().then(()=>say('ซิงก์แล้ว')).catch(e=>{const[m,x]=msg(e);say(m,x)})),1500)};
boxes.forEach(b=>b.addEventListener('change',later));
async function pull(){const c=cfg();if(!c){say('');return}say('กำลังซิงก์…');const seen=localRev;try{const o=await GGState.gistRead(c),rem=Array.isArray(o[SLUG])?o[SLUG].filter(k=>typeof k==='string'&&keys.has(k)):[];
 let merged=null;if(localRev===seen){merged=GGState.mergeCleared(localMap(),o[GGState.RESERVED]);saveMap(merged);paintClr()}
 busy=true;boxes.forEach(b=>{if(!b.checked&&rem.includes(b.dataset.k)){b.checked=true;b.dispatchEvent(new Event('change'))}});busy=false;
 const now=checked();if(now.length!==rem.length||now.some(k=>!rem.includes(k)))await push();
 if(merged){const remote=GGState.normCleared(o[GGState.RESERVED]);if((merged[SLUG]||'')!==(remote[SLUG]||''))await pushClear(merged[SLUG]||null)}
 say('ซิงก์แล้ว')}catch(e){busy=false;const[m,x]=msg(e);say(m,x)}}
paintClr();
const clr=$('clr');if(clr)clr.addEventListener('click',()=>{localRev++;const m=localMap(),iso=m[SLUG]?null:new Date().toISOString();if(iso)m[SLUG]=iso;else delete m[SLUG];saveMap(m);paintClr();if(!cfg())return;say('กำลังซิงก์…');enqueue(()=>pushClear(iso).then(()=>say('ซิงก์แล้ว')).catch(e=>{const[m2,x]=msg(e);say(m2,x)}))});
if(btn&&dlg){const idI=$('syi'),tkI=$('syk'),er=$('sye');
btn.onclick=()=>{const c=cfg();idI.value=c?c.id:'';tkI.value='';tkI.placeholder=c?'บันทึกไว้แล้ว (ใส่ใหม่เพื่อเปลี่ยน)':'';er.textContent='';dlg.showModal();idI.focus()};
dlg.addEventListener('close',()=>{tkI.value='';btn.focus({preventScroll:true})});
$('syf').addEventListener('submit',e=>{if(e.submitter&&e.submitter.value!=='save')return;const id=idI.value.trim(),old=cfg(),tok=tkI.value.trim()||(old&&old.id&&old.tok)||'';
 if(!ID_RE.test(id)){e.preventDefault();er.textContent='Gist ID ต้องเป็นตัวอักษร 0-9 a-f ยาว 20–40 ตัว';idI.focus();return}
 if(!TK_RE.test(tok)){e.preventDefault();er.textContent='รูปแบบ token ไม่ถูกต้อง';tkI.focus();return}
 try{localStorage.setItem(CF,JSON.stringify({id,tok}))}catch(x){e.preventDefault();er.textContent='บันทึกในเบราว์เซอร์นี้ไม่ได้';return}enqueue(()=>pull())});
$('syx').onclick=()=>{try{localStorage.removeItem(CF)}catch(e){}clearTimeout(t);say('');dlg.close()}}
enqueue(()=>pull())})();
GGState.bindThemeSwitch(document.getElementById('thm'));
/* Phones: wide or wordy tables read as stacked rows (CSS under 640px).
   Picks tables with >=4 columns, or 3 columns whose non-key cells average >32 chars.
   Tables sharing the same header text are judged together so one page stays consistent.
   Each cell gets data-label from its column header; ARIA roles keep table semantics
   once CSS changes display. Search's .hide on rows still applies. */
(()=>{const ts=[],grp=new Map();
for(const t of document.querySelectorAll('main table')){const rows=[...t.rows];if(rows.length<2)continue;
const head=[...rows[0].cells];if(!head.length||head.some(c=>c.tagName!=='TH'))continue;
const key=head.map(c=>c.textContent.trim()).join('|'),g=grp.get(key)||{s:0,n:0};
rows.slice(1).forEach(r=>[...r.cells].slice(1).forEach(c=>{g.s+=c.textContent.trim().length;g.n++}));grp.set(key,g);ts.push([t,rows,head,key])}
for(const [t,rows,head,key] of ts){const n=head.length,g=grp.get(key),avg=g.n?g.s/g.n:0;if(!(n>=4||(n===3&&avg>32)))continue;
const body=rows.slice(1);
t.classList.add('tc');if(t.classList.contains('tck'))t.classList.add('tcx');t.setAttribute('role','table');
rows.forEach(r=>r.setAttribute('role','row'));head.forEach(c=>c.setAttribute('role','columnheader'));
body.forEach(r=>[...r.cells].forEach((c,i)=>{c.setAttribute('role','cell');const l=head[i]&&!head[i].classList.contains('nl')&&head[i].textContent.trim();if(l)c.dataset.label=l}))}})();
/* Back-to-top: appears after two screens of scroll; returns focus to the picker. */
(()=>{const b=document.getElementById('totop');if(!b)return;let tk=0;
const upd=()=>{tk=0;b.classList.toggle('on',scrollY>innerHeight*2)};addEventListener('scroll',()=>{if(!tk)tk=requestAnimationFrame(upd)},{passive:true});upd();
b.addEventListener('click',()=>{const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;scrollTo({top:0,behavior:rm?'auto':'smooth'});const p=document.getElementById('pkb');if(p)p.focus({preventScroll:true})})})();

/* Hero save slot: collected n/m, sections complete x/y, state (cleared date from Mark as cleared, else playing). */
(()=>{const h1=document.getElementById('hs1');if(!h1)return;const h2=document.getElementById('hs2'),h3=document.getElementById('hs3');
const all=[...document.querySelectorAll('input[data-k]')];const secs=[...document.querySelectorAll('main>details')].map(d=>[...d.querySelectorAll('input[data-k]')]).filter(b=>b.length);
const U=GG.ui;const u=()=>{const n=all.filter(x=>x.checked).length;h1.textContent=n+'/'+all.length;const c=secs.filter(b=>b.every(x=>x.checked)).length;h2.textContent=c+'/'+secs.length;h2.classList.toggle('won',secs.length>0&&c===secs.length);
let iso='';try{iso=GGState.normCleared(JSON.parse(localStorage.getItem(GGState.CLEARED_KEY)||'{}'))[GGState.slugOf(GG.key)]||''}catch(e){}const dt=iso?new Date(iso):null;
const ok=!!dt&&!isNaN(dt);h3.textContent=ok?dt.toLocaleDateString(GG.lang==='th'?'th-TH':undefined,{day:'numeric',month:'short'}):U.s_playing;h3.previousElementSibling.textContent=ok?U.s_cleared:U.s_state;h3.classList.toggle('won',ok)};
document.addEventListener('change',e=>{if(e.target.matches&&e.target.matches('input[data-k]'))u()});
const b=document.getElementById('clr');if(b)new MutationObserver(u).observe(b,{attributes:true,attributeFilter:['aria-pressed']});
addEventListener('storage',e=>{if(!e.key||e.key==='gg-cleared')u()});u()})();
/* CLEAR stamp lands with a thunk when the reader marks the game cleared. */
(()=>{const b=document.getElementById('clr');if(!b)return;b.addEventListener('click',()=>{requestAnimationFrame(()=>{if(b.getAttribute('aria-pressed')!=='true')return;b.classList.remove('thunk');void b.offsetWidth;b.classList.add('thunk')})});b.addEventListener('animationend',()=>b.classList.remove('thunk'))})();