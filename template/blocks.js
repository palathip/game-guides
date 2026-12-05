/* Optional (only in guides with endings / section routes): per-row ending spoilers; route filter in the picker */
(()=>{document.querySelectorAll('.enb').forEach(b=>b.addEventListener('click',()=>{const li=b.closest('li'),c=li.querySelector('.enc'),on=b.getAttribute('aria-expanded')!=='true';
 b.setAttribute('aria-expanded',on?'true':'false');li.classList.toggle('rev',on);c.inert=!on;const t=b.textContent;b.textContent=b.dataset.alt;b.dataset.alt=t}));
const f=document.querySelector('.rtf');if(!f)return;const bs=[...f.querySelectorAll('button')],p=f.parentElement;
bs.forEach(b=>b.addEventListener('click',()=>{const r=b.dataset.r;bs.forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'));
 p.querySelectorAll('a[data-s]').forEach(a=>{const rr=a.dataset.r;a.classList.toggle('rto',!!r&&!!rr&&!rr.split('|').includes(r))});
 p.querySelectorAll('.pg').forEach(g=>g.classList.toggle('rto',!!r&&!g.querySelector('a[data-s]:not(.rto)')))}));})();
