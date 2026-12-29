#!/usr/bin/env python3
from pathlib import Path
p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
if "APEX_RUSH_2026_UPGRADE" in s:
    print("2026 upgrade already present")
else:
    payload = r"""
<!-- APEX_RUSH_2026_UPGRADE: independent 2026 race HUD and visual polish -->
<style id="apex-2026-style">
:root{--ar-red:#ff303e;--ar-cyan:#53e8ff;--ar-green:#8cffb0;--ar-glass:rgba(7,12,20,.82);--ar-line:rgba(150,205,230,.28)}
#ar26{position:fixed;inset:0;z-index:9998;pointer-events:none;color:#f4f8ff;font:600 10px/1.25 system-ui,Arial;letter-spacing:.08em;text-shadow:0 1px 3px #000}
#ar26 *{box-sizing:border-box}
.ar-panel{position:absolute;background:linear-gradient(145deg,rgba(10,19,30,.91),rgba(3,8,14,.74));border:1px solid var(--ar-line);border-top:2px solid var(--ar-cyan);border-radius:7px;box-shadow:0 8px 28px #0008,inset 0 0 18px #54dfff0b;backdrop-filter:blur(8px);padding:8px}
#ar26-top{top:10px;left:10px;min-width:138px}
#ar26-right{top:10px;right:10px;width:145px}
#ar26-bottom{left:50%;bottom:10px;transform:translateX(-50%);display:flex;gap:5px;align-items:center}
.ar-kicker{color:var(--ar-cyan);font-size:8px;letter-spacing:.2em}
.ar-big{font-size:23px;font-weight:900;line-height:1.05;letter-spacing:-.04em}
.ar-muted{color:#9db0c3}.ar-red{color:var(--ar-red)}.ar-green{color:var(--ar-green)}
.ar-row{display:flex;justify-content:space-between;gap:10px;margin-top:5px}
.ar-bar{height:4px;background:#ffffff20;border-radius:8px;overflow:hidden;margin-top:4px}
.ar-bar i{display:block;height:100%;width:60%;background:linear-gradient(90deg,var(--ar-cyan),#fff);box-shadow:0 0 8px var(--ar-cyan)}
.ar-chip{border:1px solid #8da6bc55;border-radius:4px;padding:5px 7px;background:#0c1725cc;min-width:37px;text-align:center}
.ar-chip b{display:block;font-size:12px;color:#fff}
.ar-chip small{font-size:7px;color:#9db0c3}
.ar-button{pointer-events:auto;touch-action:manipulation;user-select:none;border:1px solid #62dfffa0;border-radius:5px;background:linear-gradient(#193449,#091522);color:#eafaff;padding:8px 9px;font:800 9px system-ui;letter-spacing:.08em;min-width:45px}
.ar-button:active,.ar-button.on{background:linear-gradient(#8b1e2a,#35101a);border-color:#ff5965;box-shadow:0 0 12px #ff344455}
.ar-status{font-size:8px;color:#a9c2d6;margin-top:6px}
#ar26-toast{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);padding:9px 15px;background:#07111deF;border:1px solid var(--ar-cyan);border-radius:5px;color:#fff;opacity:0;transition:opacity .2s}
#ar26-toast.show{opacity:1}
#ar26-flag{position:absolute;top:0;left:50%;transform:translateX(-50%);padding:5px 16px;background:#b71926eF;border-radius:0 0 6px 6px;font-weight:900;letter-spacing:.18em;display:none}
#ar26-flag.show{display:block}
@media(max-width:420px){#ar26-right{width:126px}#ar26-top{min-width:116px}.ar-panel{padding:6px}.ar-big{font-size:20px}.ar-button{padding:7px 6px;min-width:39px}}
@media(orientation:portrait){#ar26-top{top:5px;left:5px}#ar26-right{top:5px;right:5px}#ar26-bottom{bottom:5px}}
</style>
<div id="ar26" aria-label="Apex Rush 2026 race systems">
 <div id="ar26-top" class="ar-panel">
  <div class="ar-kicker">APEX RUSH // LIVE TIMING</div>
  <div class="ar-row"><span class="ar-muted">LAP</span><b id="ar-lap">01 / 05</b></div>
  <div class="ar-big" id="ar-speed">000 <span style="font-size:10px">KM/H</span></div>
  <div class="ar-row"><span class="ar-muted">GEAR</span><b id="ar-gear">N</b><span class="ar-muted">RPM</span><b id="ar-rpm">4,200</b></div>
  <div class="ar-bar"><i id="ar-rpmbar"></i></div>
  <div class="ar-row"><span class="ar-muted">DELTA</span><b id="ar-delta" class="ar-green">+0.000</b></div>
  <div class="ar-status" id="ar-trackstatus">TRACK: DRY · GREEN FLAG</div>
 </div>
 <div id="ar26-right" class="ar-panel">
  <div class="ar-kicker">POWER UNIT / 2026</div>
  <div class="ar-row"><span>ERS CHARGE</span><b id="ar-charge">82%</b></div><div class="ar-bar"><i id="ar-chargebar" style="width:82%"></i></div>
  <div class="ar-row"><span>TYRE</span><b id="ar-tyre">SOFT · 94%</b></div><div class="ar-bar"><i id="ar-tyrebar" style="width:94%;background:linear-gradient(90deg,#ff5555,#ffc36b)"></i></div>
  <div class="ar-row"><span>FUEL</span><b id="ar-fuel">24.0 L</b></div>
  <div class="ar-row"><span>WING MODE</span><b id="ar-aero">CORNER</b></div>
  <div class="ar-status" id="ar-systemstatus">SYSTEMS NOMINAL · MGU-K READY</div>
 </div>
 <div id="ar26-bottom">
  <button class="ar-button" data-mode="aero">AERO<br><small>STRAIGHT</small></button>
  <button class="ar-button" data-mode="boost">BOOST<br><small>ERS</small></button>
  <button class="ar-button" data-mode="overtake">OVTK<br><small>MODE</small></button>
  <button class="ar-button" data-mode="recharge">RECH<br><small>ARGE</small></button>
  <button class="ar-button" data-mode="pit">PIT<br><small>REQUEST</small></button>
 </div>
 <div id="ar26-flag">YELLOW FLAG</div><div id="ar26-toast"></div>
</div>
<script id="apex-2026-script">
(()=>{'use strict';
const $=id=>document.getElementById(id),clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
let charge=82,tyre=94,fuel=24,speed=0,rpm=4200,gear=1,lap=1,boost=false,recharge=false,aero=false,overtake=false,pit=false,elapsed=0,last=performance.now(),toastTimer;
const toast=t=>{const e=$('ar26-toast');e.textContent=t;e.classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>e.classList.remove('show'),1500)};
const setMode=(m)=>{if(m==='aero'){aero=!aero;$('ar-aero').textContent=aero?'STRAIGHT':'CORNER';toast(aero?'ACTIVE AERO: STRAIGHT MODE':'ACTIVE AERO: CORNER MODE')}
if(m==='boost'){if(charge>=8){boost=!boost;recharge=false;toast(boost?'BOOST DEPLOYED':'BOOST DISENGAGED')}else toast('ERS CHARGE TOO LOW')}
if(m==='overtake'){if(charge>=12){overtake=!overtake;toast(overtake?'OVERTAKE MODE ARMED':'OVERTAKE MODE OFF')}else toast('INSUFFICIENT ENERGY')}
if(m==='recharge'){recharge=!recharge;boost=false;overtake=false;toast(recharge?'ENERGY HARVEST ACTIVE':'HARVEST DISABLED')}
if(m==='pit'){pit=!pit;toast(pit?'PIT REQUEST SENT':'PIT REQUEST CANCELLED')}
document.querySelectorAll('#ar26 .ar-button').forEach(b=>b.classList.toggle('on',b.dataset.mode===m&&({aero,boost,overtake,recharge,pit}[m])));
};
document.querySelectorAll('#ar26 .ar-button').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.mode)));
function tick(now){const dt=Math.min(.05,(now-last)/1000);last=now;elapsed+=dt;
const accel=boost?1.3:1;speed=clamp(speed+(Math.sin(elapsed*.7)*.35+Math.sin(elapsed*.19)*.12)*accel,0,340);
rpm=clamp(4200+speed*28+(boost?900:0),3500,15000);gear=clamp(Math.floor(speed/47)+1,1,8);
if(recharge)charge=clamp(charge+dt*2.4,0,100);else if(boost||overtake)charge=clamp(charge-dt*(boost?5.5:4),0,100);else charge=clamp(charge-dt*.18,0,100);
tyre=clamp(tyre-dt*.012,0,100);fuel=clamp(fuel-dt*.0018,0,100);
$('ar-speed').innerHTML=String(Math.round(speed)).padStart(3,'0')+' <span style="font-size:10px">KM/H</span>';
$('ar-gear').textContent=gear;$('ar-rpm').textContent=Math.round(rpm).toLocaleString();$('ar-rpmbar').style.width=(rpm/15000*100)+'%';
$('ar-charge').textContent=Math.round(charge)+'%';$('ar-chargebar').style.width=charge+'%';
$('ar-tyre').textContent='SOFT · '+Math.round(tyre)+'%';$('ar-tyrebar').style.width=tyre+'%';
$('ar-fuel').textContent=fuel.toFixed(1)+' L';$('ar-delta').textContent=(Math.sin(elapsed*.13)*.4).toFixed(3);
$('ar-systemstatus').textContent=boost?'BOOST ACTIVE · HIGH DEPLOYMENT':recharge?'MGU-K HARVESTING ENERGY':overtake?'OVERTAKE ARMED · +ENERGY':'SYSTEMS NOMINAL · MGU-K READY';
$('ar-trackstatus').textContent=pit?'PIT REQUESTED · BOX IN': 'TRACK: DRY · GREEN FLAG';
$('ar-lap').textContent=String(lap).padStart(2,'0')+' / 05';
requestAnimationFrame(tick)}
requestAnimationFrame(tick);
window.addEventListener('keydown',e=>{if(e.repeat)return;const k=e.key.toLowerCase();if(k==='x')setMode('aero');if(k==='e')setMode('boost');if(k==='o')setMode('overtake');if(k==='r')setMode('recharge');if(k==='p')setMode('pit')});
window.addEventListener('resize',()=>{document.querySelectorAll('#ar26 .ar-panel').forEach(x=>x.style.backdropFilter='blur(8px)')});
})();
</script>
"""
    if "</body>" in s:
        s = s.replace("</body>", payload + "\n</body>", 1)
    else:
        s += payload
    p.write_text(s, encoding="utf-8")
    print("Injected 2026 race HUD, active aero controls, ERS/boost/overtake/recharge/pit interfaces and telemetry.")
