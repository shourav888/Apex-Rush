from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
if 'APEX_RUSH_V16_MENU_REBUILD' in s:
 print('v1.6 already applied'); raise SystemExit(0)
# Remove the v1.5 module-scoped picker; v1.6 owns the only picker and modal.
import re
s,n=re.subn(r'// APEX RUSH v1\.5 — reliable Grand Prix picker and premium responsive menu\..*?\}\)\(\);\s*', '', s, count=1, flags=re.S)
if n: print('Removed conflicting v1.5 picker')
css=r"""<style id="apex-v16-ui">
:root{--apx-red:#e10623;--apx-ink:#070b12;--apx-panel:#101925;--apx-line:#ffffff20}
#menu{position:fixed!important;inset:0!important;z-index:50!important;display:flex!important;align-items:center!important;justify-content:center!important;transform:none!important;width:100%!important;height:100%!important;max-height:none!important;overflow:auto!important;padding:clamp(12px,3vw,34px)!important;background:radial-gradient(ellipse at 50% 0%,#243247 0%,#0b111b 48%,#03060b 100%)!important;border:0!important;border-radius:0!important;box-shadow:none!important;backdrop-filter:none!important}
#menu.hidden{display:none!important}
#menu>.panel{position:relative!important;width:min(960px,96vw)!important;max-height:94dvh!important;overflow-y:auto!important;margin:auto!important;padding:clamp(20px,3.2vw,42px)!important;border:1px solid #ffffff25!important;border-top:4px solid var(--apx-red)!important;border-radius:18px!important;background:linear-gradient(125deg,#121d2bfa,#080e17fc 65%,#180d14fa)!important;box-shadow:0 24px 90px #000c!important}
#menu .logo{font:1000 italic clamp(42px,8vw,78px)/.88 Arial,sans-serif!important;letter-spacing:-4px!important;color:#f5f7fb!important;text-shadow:0 7px 35px #e1062330!important}
#menu .logo b{color:var(--apx-red)!important}
#menu .sub{font:900 9px Arial!important;letter-spacing:2.8px!important;color:#8798ad!important;margin:12px 0 26px!important}
#menu .section{font:900 10px Arial!important;letter-spacing:2.2px!important;color:#9bacc0!important;margin:23px 0 11px!important}
#menu .choices{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:10px!important}
#menu .pick{min-height:58px!important;padding:14px 16px!important;border:1px solid #ffffff20!important;border-radius:10px!important;background:linear-gradient(145deg,#1c2939,#121b28)!important;color:#eaf0f8!important;font:900 12px Arial!important;letter-spacing:1.1px!important;text-align:left!important;transition:border-color .15s,background .15s!important}
#menu .pick.selected{border-color:#ff4059!important;background:linear-gradient(100deg,#e10623,#9c0d27)!important;box-shadow:0 8px 24px #e1062330!important}
#menu #trackSelect{display:block!important;width:100%!important;min-height:54px!important;margin:0!important;padding:12px 15px!important;border:1px solid #ffffff26!important;border-left:3px solid var(--apx-red)!important;border-radius:10px!important;background:#111c2a!important;color:white!important;font:900 13px Arial!important}
#menu #laps .pick{min-height:50px!important}
#menu #start{min-height:60px!important;margin-top:24px!important;border:0!important;border-radius:10px!important;background:linear-gradient(100deg,#f31336,#a40020)!important;color:white!important;font:1000 14px Arial!important;letter-spacing:1.8px!important;box-shadow:0 10px 28px #e1062340!important}
#menu .note{font:10px/1.6 Arial!important;color:#718197!important;margin-top:18px!important}
#apexGpModal{position:fixed;inset:0;z-index:1000;display:none;align-items:center;justify-content:center;padding:12px;background:#02050aeb;backdrop-filter:blur(14px)}
#apexGpModal.open{display:flex}
#apexGpPanel{width:min(900px,96vw);max-height:92dvh;display:flex;flex-direction:column;overflow:hidden;border:1px solid #ffffff24;border-top:4px solid var(--apx-red);border-radius:16px;background:linear-gradient(145deg,#152131,#070c14);box-shadow:0 25px 90px #000d}
#apexGpHead{display:flex;align-items:center;justify-content:space-between;padding:20px 22px;border-bottom:1px solid #ffffff18}
#apexGpHead small{display:block;color:#91a3b9;font:900 9px Arial;letter-spacing:2.4px;margin-bottom:7px}
#apexGpHead strong{color:white;font:1000 italic 26px Arial;letter-spacing:-.5px}
#apexGpClose{width:42px;height:42px;border:1px solid #ffffff24;border-radius:9px;background:#202c3b;color:white;font-size:24px}
#apexGpSearch{margin:14px 18px;padding:14px 15px;border:1px solid #ffffff20;border-radius:9px;background:#080f19;color:white;font:14px Arial}
#apexGpGrid{overflow:auto;padding:0 18px 18px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.ar-gp-card{display:grid;grid-template-columns:100px minmax(0,1fr);align-items:center;gap:12px;min-height:94px;padding:10px;border:1px solid #ffffff18;border-radius:10px;background:linear-gradient(140deg,#1a2737,#101824);color:white;text-align:left;cursor:pointer}
.ar-gp-card:active,.ar-gp-card.selected{border-color:#f33b55;background:linear-gradient(140deg,#351724,#151d29)}
.ar-gp-map{width:100px;height:68px;background:#0b131e;border-radius:6px}
.ar-gp-map polyline{fill:none;stroke:#f02b48;stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round}
.ar-gp-map circle{fill:white;stroke:#e10623;stroke-width:1.5}
.ar-gp-name{display:block;font:900 12px Arial;line-height:1.3}.ar-gp-city{display:block;margin-top:5px;color:#98a9bd;font:10px Arial}.ar-gp-length{display:block;margin-top:7px;color:#ff5269;font:900 10px Arial;letter-spacing:.5px}
#apexGpEmpty{display:none;padding:22px;text-align:center;color:#9aaabe;font:12px Arial}
#apexUiToast{position:fixed;z-index:2000;left:50%;bottom:22px;transform:translateX(-50%);max-width:90vw;padding:12px 16px;border:1px solid #ff536977;border-radius:9px;background:#101925;color:#fff;font:12px Arial;box-shadow:0 10px 35px #000b;display:none}
@media(max-width:620px){#menu>.panel{width:96vw!important;padding:20px 17px!important}#menu .choices{gap:8px!important}#menu .pick{min-height:54px!important;padding:12px 10px!important;font-size:10px!important}#apexGpGrid{grid-template-columns:1fr}.ar-gp-card{grid-template-columns:88px minmax(0,1fr);min-height:82px}.ar-gp-map{width:88px;height:60px}}
@media(max-height:520px) and (orientation:landscape){#menu{padding:8px!important}#menu>.panel{width:min(1000px,98vw)!important;max-height:96dvh!important;padding:14px 22px!important}#menu .logo{font-size:42px!important}#menu .sub{margin:6px 0 12px!important}#menu .section{margin:10px 0 7px!important}#menu .pick{min-height:42px!important;padding:8px 12px!important}#menu #start{min-height:46px!important;margin-top:12px!important}#menu .note{display:none!important}}
</style>"""
s=s.replace('</head>',css+'\n</head>',1)
fallback=r"""<script>
/* Apex Rush v1.6: menu and circuit picker work independently of the 3D module. */
(()=>{
 const $=id=>document.getElementById(id),menu=$('menu'),select=$('trackSelect');if(!menu||!select)return;
 const toast=document.createElement('div');toast.id='apexUiToast';document.body.appendChild(toast);
 let toastTimer;function say(t){toast.textContent=t;toast.style.display='block';clearTimeout(toastTimer);toastTimer=setTimeout(()=>toast.style.display='none',2600)}
 const section=[...menu.querySelectorAll('.section')].find(e=>/SELECT GRAND PRIX CIRCUIT/i.test(e.textContent));
 const gp=document.createElement('button');gp.type='button';gp.id='apexOpenGP';gp.className='pick';gp.style.cssText='width:100%;min-height:54px;text-align:left;border-left:3px solid #e10623!important';gp.innerHTML='<span style="display:flex;justify-content:space-between;align-items:center"><span><small style="display:block;color:#91a3b9;font-size:9px;letter-spacing:2px;margin-bottom:5px">GRAND PRIX CIRCUIT</small><b id="apexGpCurrent">SELECT A CIRCUIT</b></span><b style="font-size:24px;color:#ff4059">›</b></span>';
 if(section)section.replaceWith(gp);else select.parentNode.insertBefore(gp,select);
 select.style.display='none';
 const modal=document.createElement('div');modal.id='apexGpModal';modal.innerHTML='<section id="apexGpPanel" role="dialog" aria-modal="true"><header id="apexGpHead"><div><small>APEX RUSH · WORLD SERIES</small><strong>SELECT GRAND PRIX</strong></div><button id="apexGpClose" type="button" aria-label="Close">×</button></header><input id="apexGpSearch" type="search" placeholder="Search Grand Prix or city…"><div id="apexGpGrid"></div><div id="apexGpEmpty">No matching circuit found.</div></section>';document.body.appendChild(modal);
 const grid=$('apexGpGrid'),search=$('apexGpSearch');
 function trackPoints(opt){return opt.dataset.points?JSON.parse(opt.dataset.points):null}
 function draw(q=''){q=q.toLowerCase().trim();grid.innerHTML='';let count=0;[...select.options].forEach((o,i)=>{if(!o.value)return;const label=o.textContent||'';if(q&&!label.toLowerCase().includes(q))return;count++;const b=document.createElement('button');b.type='button';b.className='ar-gp-card'+(o.value===select.value?' selected':'');let pts=trackPoints(o),map='';if(pts&&pts.length){const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]),mnx=Math.min(...xs),mxx=Math.max(...xs),mny=Math.min(...ys),mxy=Math.max(...ys),dx=mxx-mnx||1,dy=mxy-mny||1;map='<svg class="ar-gp-map" viewBox="0 0 100 68"><polyline points="'+pts.map(p=>(5+(p[0]-mnx)/dx*90)+','+(5+(1-(p[1]-mny)/dy)*58)).join(' ')+'"/></svg>'}else map='<div class="ar-gp-map" style="display:grid;place-items:center;color:#e10623;font-size:28px">⌁</div>';const km=(o.dataset.length?Number(o.dataset.length)/1000:0).toFixed(3);b.innerHTML=map+'<span><span class="ar-gp-name"></span><span class="ar-gp-city"></span><span class="ar-gp-length">'+(km!=='0.000'?km+' KM':'F1 CIRCUIT')+'</span></span>';b.querySelector('.ar-gp-name').textContent=label.split(' · ')[0];b.querySelector('.ar-gp-city').textContent=label.split(' · ')[1]||'FORMULA RACING';b.addEventListener('click',()=>{select.value=o.value;select.dispatchEvent(new Event('change',{bubbles:true}));$('apexGpCurrent').textContent=label;hide()});grid.appendChild(b)});$('apexGpEmpty').style.display=count?'none':'block'}
 function show(){draw(search.value);modal.classList.add('open');search.value='';search.focus()}
 function hide(){modal.classList.remove('open')}
 gp.addEventListener('click',show);$('apexGpClose').addEventListener('click',hide);modal.addEventListener('click',e=>{if(e.target===modal)hide()});search.addEventListener('input',()=>draw(search.value));document.addEventListener('keydown',e=>{if(e.key==='Escape')hide()});
 function sync(){const o=select.options[select.selectedIndex];if(o)$('apexGpCurrent').textContent=o.textContent}
 select.addEventListener('change',sync);
 let attempts=0;const wait=setInterval(()=>{attempts++;if(select.options.length){sync();clearInterval(wait)}else if(attempts>100){clearInterval(wait);say('Circuit list failed to load. Check your internet connection and reload.')}},100);
 document.querySelectorAll('[data-mode]').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('[data-mode]').forEach(x=>x.classList.toggle('selected',x===b))}));
 document.querySelectorAll('[data-laps]').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('[data-laps]').forEach(x=>x.classList.toggle('selected',x===b))}));
 $('start').addEventListener('click',()=>{if(!window.__apexGameReady){say('3D game engine did not load. Check internet connection, then reload.')}},true);
 window.addEventListener('error',e=>{if(e.message)say('Game error: '+e.message.slice(0,100))});
})();
</script>"""
s=s.replace('<script type="module">',fallback+'\n<script type="module">',1)
# Provide complete track selection metadata to the fallback script's SVG renderer.
old="trackSelect.innerHTML=APEX_TRACKS.map(t=>'<option value=\"'+t.id+'\">'+t.location+' · '+(t.length/1000).toFixed(3)+' km</option>').join('');"
new="trackSelect.innerHTML=APEX_TRACKS.map(t=>'<option data-length=\"'+t.length+'\" data-points=\"'+JSON.stringify(t.points).replace(/&/g,'&amp;').replace(/\"/g,'&quot;')+'\" value=\"'+t.id+'\">'+t.name+' · '+t.location+' · '+(t.length/1000).toFixed(3)+' km</option>').join('');"
if old not in s: raise SystemExit('Could not find circuit option builder')
s=s.replace(old,new,1)
# Keep existing module controls but mark readiness only after all handlers are registered.
needle="$('start').onclick=startRace;"
if needle not in s: raise SystemExit('Could not locate start button handler')
s=s.replace(needle,"window.__apexGameReady=true;"+needle,1)
s += '\n<!-- APEX_RUSH_V16_MENU_REBUILD: full-size responsive menu, fallback circuit picker and interaction guards -->\n'
p.write_text(s,encoding='utf-8')
print('Applied Apex Rush v1.6 full-screen UI and independent Grand Prix picker')
