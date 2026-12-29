from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
if 'APEX_RUSH_V15_UI_FIX' in s:
 print('v1.5 already applied'); raise SystemExit(0)
css=r"""<style id="apex-v15-ui">
:root{--ar-red:#e10623}
#menu{position:absolute!important;z-index:30!important;left:50%!important;top:50%!important;transform:translate(-50%,-50%)!important;width:min(92vw,570px)!important;max-height:92dvh!important;overflow-y:auto!important;box-sizing:border-box!important;padding:clamp(20px,5vw,34px)!important;border:1px solid #ffffff25!important;border-top:3px solid var(--ar-red)!important;border-radius:18px!important;background:radial-gradient(ellipse at 90% 0%,#e106232e,transparent 42%),linear-gradient(145deg,#121a27f7,#05080efc)!important;box-shadow:0 28px 90px #000c!important;backdrop-filter:blur(18px)!important;color:#f4f6fa!important}
#menu h1{font:1000 italic clamp(38px,10vw,68px) Arial!important;line-height:.9!important;letter-spacing:-3px!important;color:#f7f8fb!important;margin:7px 0 9px!important}
#menu .sub{font:10px Arial!important;letter-spacing:2.4px!important;color:#aab6c5!important;text-transform:uppercase!important;margin:0 0 20px!important}
#menu .section{font:900 9px Arial!important;letter-spacing:2px!important;color:#94a3b7!important;margin:17px 0 9px!important}
#menu #trackSelect{display:none!important}
#apexOpenGP{display:flex;align-items:center;justify-content:space-between;width:100%;min-height:72px;padding:13px 15px;border:1px solid #ffffff25;border-left:3px solid var(--ar-red);border-radius:11px;background:linear-gradient(110deg,#202b3b,#111925);color:white;text-align:left;cursor:pointer}
#apexOpenGP .ar-gp-k{display:block;color:#aab7c7;font:900 9px Arial;letter-spacing:2px;margin-bottom:7px}#apexOpenGP .ar-gp-v{font:900 18px Arial}#apexOpenGP .ar-gp-arrow{font-size:23px;color:#ff3850}
#menu #laps{display:flex!important;gap:8px!important;flex-wrap:wrap!important}
#menu #laps button,#menu button{min-height:42px!important;border:1px solid #ffffff24!important;border-radius:9px!important;background:linear-gradient(145deg,#202b3b,#121a26)!important;color:#eef2f8!important;font:900 11px Arial!important;letter-spacing:1px!important}
#menu #laps button.selected,#menu button#start,#menu button.primary{background:linear-gradient(100deg,#f20d32,#a90020)!important;border-color:#ff5367!important}
#apexGpModal{position:fixed;inset:0;z-index:1000;display:none;align-items:center;justify-content:center;padding:14px;background:#02050add;backdrop-filter:blur(14px)}#apexGpModal.open{display:flex}
#apexGpPanel{width:min(100%,720px);max-height:90dvh;overflow:hidden;display:flex;flex-direction:column;border:1px solid #ffffff22;border-top:3px solid var(--ar-red);border-radius:16px;background:linear-gradient(145deg,#151e2c,#080c13)}
#apexGpHead{display:flex;align-items:center;justify-content:space-between;padding:17px;border-bottom:1px solid #ffffff17}#apexGpHead small{display:block;color:#a4b1c2;font:900 9px Arial;letter-spacing:2px;margin-bottom:5px}#apexGpHead strong{font:900 22px Arial;color:white}#apexGpClose{width:38px;height:38px;border:1px solid #ffffff25;border-radius:9px;background:#202b3b;color:white;font-size:22px}
#apexGpSearch{margin:13px 16px;padding:12px;border:1px solid #ffffff20;border-radius:9px;background:#080e18;color:white;font:14px Arial}
#apexGpGrid{overflow:auto;padding:0 14px 16px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
.ar-gp-card{display:grid;grid-template-columns:86px 1fr;align-items:center;gap:10px;min-height:84px;padding:9px;border:1px solid #ffffff16;border-radius:10px;background:linear-gradient(140deg,#1a2534,#101722);color:white;text-align:left;cursor:pointer;min-width:0}
.ar-gp-card.selected{border-color:#f52c49;background:linear-gradient(140deg,#3b1722,#151b27)}
.ar-gp-map{width:86px;height:60px;background:#111925;border-radius:6px}.ar-gp-map polyline{fill:none;stroke:#e10623;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}.ar-gp-map circle{fill:white;stroke:#e10623;stroke-width:1.5}
.ar-gp-name{display:block;font:900 12px Arial;overflow-wrap:anywhere}.ar-gp-city{display:block;margin-top:5px;color:#9eacbd;font:10px Arial}.ar-gp-length{display:block;margin-top:7px;color:#f34a60;font:900 10px Arial}
#apexGpEmpty{display:none;padding:20px;text-align:center;color:#aab6c5}
@media(max-width:520px){#menu{width:94vw!important;padding:19px!important}#apexGpGrid{grid-template-columns:1fr}.ar-gp-card{grid-template-columns:80px 1fr;min-height:76px}.ar-gp-map{width:80px;height:54px}}
@media(max-height:520px) and (orientation:landscape){#menu{max-height:94dvh!important;width:min(88vw,650px)!important;padding:12px 20px!important}#menu h1{font-size:38px!important;margin:3px 0!important}}
</style>"""
s=s.replace('</head>',css+'\n</head>',1) if '</head>' in s else css+s
js=r"""// APEX RUSH v1.5 — reliable Grand Prix picker and premium responsive menu.
(()=>{
 const $=id=>document.getElementById(id),menu=$('menu'),select=$('trackSelect');
 if(!menu||!select||!Array.isArray(APEX_TRACKS))return;
 const heading=[...menu.querySelectorAll('.section')].find(x=>/SELECT GRAND PRIX CIRCUIT/i.test(x.textContent));
 const open=document.createElement('button');open.type='button';open.id='apexOpenGP';open.innerHTML='<span><span class="ar-gp-k">CURRENT GRAND PRIX · CHANGE CIRCUIT</span><span class="ar-gp-v" id="arSelectedGP"></span></span><span class="ar-gp-arrow">›</span>';
 if(heading)heading.replaceWith(open);else select.parentNode.insertBefore(open,select);
 const modal=document.createElement('div');modal.id='apexGpModal';modal.innerHTML='<section id="apexGpPanel" role="dialog" aria-modal="true"><header id="apexGpHead"><div><small>APEX RUSH · 2026 WORLD SERIES</small><strong>SELECT GRAND PRIX</strong></div><button id="apexGpClose" type="button">×</button></header><input id="apexGpSearch" type="search" placeholder="Search circuit or city…"><div id="apexGpGrid"></div><div id="apexGpEmpty">No circuit found.</div></section>';document.body.appendChild(modal);
 const grid=$('apexGpGrid'),search=$('apexGpSearch');
 const esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function map(t){const p=t.points||[],x=p.map(a=>a[0]),y=p.map(a=>a[1]),mnx=Math.min(...x),mxx=Math.max(...x),mny=Math.min(...y),mxy=Math.max(...y),dx=mxx-mnx||1,dy=mxy-mny||1,pts=p.map(a=>`${8+(a[0]-mnx)/dx*70},${6+(1-(a[1]-mny)/dy)*48}`).join(' ');return `<svg class="ar-gp-map" viewBox="0 0 86 60"><polyline points="${pts}"/><circle cx="${8+(p[0][0]-mnx)/dx*70}" cy="${6+(1-(p[0][1]-mny)/dy)*48}" r="3"/></svg>`}
 function draw(q=''){q=q.trim().toLowerCase();let n=0;grid.innerHTML='';APEX_TRACKS.forEach(t=>{if(q&&!(`${t.name} ${t.location} ${t.id}`).toLowerCase().includes(q))return;n++;const b=document.createElement('button');b.type='button';b.className='ar-gp-card'+(t.id===APEX_TRACK.id?' selected':'');b.innerHTML=map(t)+`<span><span class="ar-gp-name">${esc(t.name)}</span><span class="ar-gp-city">${esc(t.location)}</span><span class="ar-gp-length">${(t.length/1000).toFixed(3)} KM</span></span>`;b.addEventListener('click',()=>choose(t.id));grid.appendChild(b)});$('apexGpEmpty').style.display=n?'none':'block'}
 function choose(id){if(!APEX_TRACKS.some(t=>t.id===id))return;try{localStorage.setItem('apexrush-last-track',id)}catch(e){}location.hash=id;location.reload()}
 function show(){draw(search.value);modal.classList.add('open');search.value='';search.focus()}
 function hide(){modal.classList.remove('open')}
 open.addEventListener('click',show);select.addEventListener('click',show);select.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();show()}});
 $('apexGpClose').addEventListener('click',hide);modal.addEventListener('click',e=>{if(e.target===modal)hide()});search.addEventListener('input',()=>draw(search.value));document.addEventListener('keydown',e=>{if(e.key==='Escape')hide()});
 select.onchange=()=>{if(APEX_TRACKS.some(t=>t.id===select.value))choose(select.value)};
 const current=APEX_TRACKS.find(t=>t.id===select.value)||APEX_TRACK;$('arSelectedGP').textContent=current.location.toUpperCase()+' · '+(current.length/1000).toFixed(3)+' KM';
 if(!menu.querySelector('.ar-menu-eyebrow')){const e=document.createElement('div');e.className='ar-menu-eyebrow';e.textContent='APEX RUSH / MOTORSPORT';e.style.cssText='font:900 9px Arial;letter-spacing:3px;color:#ff5367;margin-bottom:10px';menu.insertBefore(e,menu.firstChild)}
})();"""
i=s.rfind('</script>')
if i<0: raise SystemExit('Cannot locate game script')
s=s[:i]+js+'\n'+s[i:]
s+='\n<!-- APEX_RUSH_V15_UI_FIX -->\n'
p.write_text(s,encoding='utf-8')
print('Applied Apex Rush v1.5 Grand Prix picker and UI redesign')
