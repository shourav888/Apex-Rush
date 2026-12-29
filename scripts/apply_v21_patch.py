from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
if 'APEX_RUSH_V21_COMPACT_BROADCAST_STEERING' in s:
 print('v2.1 already applied'); raise SystemExit(0)
def rep(old,new,label):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(f'{label}: expected one match, found {n}')
 s=s.replace(old,new,1)

css=r"""
<style id="apex-v21-compact">
#apexBroadcast{display:none!important}
#apexMiniTiming{position:absolute;z-index:16;left:8px;top:calc(50% - 74px);width:126px;max-height:158px;overflow:hidden;border:1px solid #ffffff24;border-left:3px solid #e10623;border-radius:7px;background:rgba(5,10,17,.82);box-shadow:0 5px 18px #0006;color:#eef3f8;font:9px/1.2 Arial,sans-serif;pointer-events:none;backdrop-filter:blur(5px)}
#apexMiniTiming .mt-head{padding:5px 7px;border-bottom:1px solid #ffffff18;color:#aebbd0;font-weight:900;font-size:8px;letter-spacing:1.1px;display:flex;justify-content:space-between}
#apexMiniTiming .mt-row{height:22px;display:grid;grid-template-columns:17px 4px minmax(0,1fr) auto;align-items:center;gap:4px;padding:0 6px;border-bottom:1px solid #ffffff0b;font-variant-numeric:tabular-nums}
#apexMiniTiming .mt-row.you{background:#e1062326;color:#fff;font-weight:900}
#apexMiniTiming .mt-pos{color:#91a0b3;font-weight:900}
#apexMiniTiming .mt-team{width:3px;height:13px;border-radius:2px}
#apexMiniTiming .mt-name{font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#apexMiniTiming .mt-gap{color:#aebbd0;font-size:8px}
#apexMiniTiming .mt-foot{padding:4px 7px;color:#8190a4;font-size:7px;letter-spacing:.6px}
#apexDataModal{position:fixed;z-index:40;inset:0;display:none;align-items:center;justify-content:center;padding:12px;background:#02050bdc}
#apexDataModal.open{display:flex}
#apexDataPanel{width:min(760px,96vw);max-height:88vh;display:flex;flex-direction:column;gap:8px;padding:10px;border:1px solid #ffffff28;border-top:2px solid #e10623;border-radius:10px;background:#0b121d;box-shadow:0 20px 60px #000b}
#apexDataHead{display:flex;align-items:center;justify-content:space-between;color:#f4f6fa;font:900 12px Arial;letter-spacing:1.3px}
#apexDataHead small{display:block;margin-top:4px;color:#8fa0b4;font-size:8px;font-weight:500;letter-spacing:1px}
#apexDataClose,#apexRaceData{border:1px solid #ffffff28;border-radius:6px;background:#1a2635;color:#fff;padding:8px 12px;font:bold 10px Arial}
#apexDataPanel #apexBroadcast{display:flex!important;position:relative;inset:auto;width:100%;max-height:calc(88vh - 68px);box-shadow:none;backdrop-filter:none}
#apexDataPanel #apexBroadcast .ab-scroll{max-height:calc(88vh - 145px)}
#pausebox .panel{max-height:88vh;overflow:auto}
#pausebox #apexRaceData{display:block;width:100%;margin:8px 0}
#bottom .control,#bottom button{touch-action:none;-webkit-user-select:none;user-select:none}
@media(max-width:700px){#apexMiniTiming{left:5px;top:42%;width:108px;max-height:135px}#apexMiniTiming .mt-row{height:19px;font-size:8px}#apexMiniTiming .mt-head{font-size:7px;padding:4px 5px}#apexMiniTiming .mt-foot{font-size:6px;padding:3px 5px}}
@media(orientation:portrait){#apexMiniTiming{top:39%;width:100px}}
</style>
"""
rep('</head>',css+'\n</head>','compact broadcast CSS')
rep('<section id="apexBroadcast" aria-label="Live race classification">','''<section id="apexBroadcast" aria-label="Live race classification">''','preserve full data panel')
rep(''' <div id="apexTiltHelp">TILT STEERING ON · MOVE PHONE LEFT / RIGHT</div>''',''' <aside id="apexMiniTiming" aria-label="Nearby race positions"><div class="mt-head"><span>LIVE</span><span id="mtLap">LAP 1/3</span></div><div id="mtRows"></div><div class="mt-foot">GAP TO CAR AHEAD</div></aside>
 <div id="apexTiltHelp">TILT STEERING ON · MOVE PHONE LEFT / RIGHT</div>''','mini leaderboard')
rep('''<div id="pausebox" class="hidden"><div class="panel"><div class="logo">RACE <b>PAUSED</b></div><button class="primary" id="resume">RESUME</button><button class="secondary" id="quit">MAIN MENU</button></div></div>''','''<div id="pausebox" class="hidden"><div class="panel"><div class="logo">RACE <b>PAUSED</b></div><button class="primary" id="resume">RESUME</button><button id="apexRaceData" type="button">RACE DATA · FULL CLASSIFICATION</button><button class="secondary" id="quit">MAIN MENU</button></div></div>
<div id="apexDataModal" aria-hidden="true"><section id="apexDataPanel"><header id="apexDataHead"><div>RACE DATA<small>FULL CLASSIFICATION · SECTOR TIMING · TYRE INFORMATION</small></div><button id="apexDataClose" type="button">CLOSE ×</button></header></section></div>''','pause data modal')
rep("const buttonSteer=(keys.left?-1:0)+(keys.right?1:0);const tiltSteer=tiltEnabled?tiltValue:0;","const buttonSteer=(keys.left?1:0)+(keys.right?-1:0);const tiltSteer=tiltEnabled?-tiltValue:0;",'reverse inverted steering axis')
rep("function bindHold(id,fn){const el=$(id);el.addEventListener('pointerdown',e=>{e.preventDefault();fn(true);el.classList.add('on')});for(const ev of ['pointerup','pointercancel','pointerleave'])el.addEventListener(ev,()=>{fn(false);el.classList.remove('on')})}","function bindHold(id,fn){const el=$(id);let activePointer=null;const release=()=>{if(activePointer!==null){try{el.releasePointerCapture(activePointer)}catch(e){}activePointer=null}fn(false);el.classList.remove('on')};el.addEventListener('pointerdown',e=>{e.preventDefault();if(activePointer!==null)return;activePointer=e.pointerId;try{el.setPointerCapture(e.pointerId)}catch(err){}fn(true);el.classList.add('on')});for(const ev of ['pointerup','pointercancel','lostpointercapture'])el.addEventListener(ev,release);el.addEventListener('contextmenu',e=>e.preventDefault())}",'robust touch steering')
needle="function renderBroadcast(sorted){"
if s.count(needle)!=1: raise SystemExit('broadcast renderer function not found')
mini=r"""function renderMiniTiming(sorted){const at=sorted.findIndex(c=>c.player),from=Math.max(0,Math.min(at-2,sorted.length-5)),slice=sorted.slice(from,from+5),refSpeed=c=>Math.max(22,c.player?speed:(c.speed||.4)*APEX_TRACK.length/22),html=slice.map((c,j)=>{const idx=from+j,d=c.driver||{t:c.player?'YOU':'CAR',color:'#e10623'},gap=c.player?'YOU':idx===0?'LEAD':((c.progress-sorted[at].progress)>=0?'+':'-')+Math.abs((c.progress-sorted[at].progress)*APEX_TRACK.length/Math.max(22,(refSpeed(c)+refSpeed(sorted[at]))*.5)).toFixed(1)+'s';return '<div class="mt-row '+(c.player?'you':'')+'"><span class="mt-pos">'+(idx+1)+'</span><i class="mt-team" style="background:'+d.color+'"></i><span class="mt-name">'+d.t+'</span><span class="mt-gap">'+gap+'</span></div>'}).join('');$('mtRows').innerHTML=html;$('mtLap').textContent='LAP '+$('lap').textContent;if(dataModal.classList.contains('open'))renderBroadcast(sorted)}
const dataModal=$('apexDataModal'),dataPanel=$('apexDataPanel'),fullBoard=$('apexBroadcast');dataPanel.appendChild(fullBoard);
$('apexRaceData').addEventListener('click',()=>{dataModal.classList.add('open');dataModal.setAttribute('aria-hidden','false');if(window.__abSorted)renderBroadcast(window.__abSorted)});
$('apexDataClose').addEventListener('click',()=>{dataModal.classList.remove('open');dataModal.setAttribute('aria-hidden','true')});
"""
s=s.replace(needle,mini+needle,1)
rep("if(!window.__abLast||elapsed-window.__abLast>.24){window.__abLast=elapsed;renderBroadcast(sorted)}","if(!window.__abLast||elapsed-window.__abLast>.24){window.__abLast=elapsed;renderMiniTiming(sorted)}",'compact timing update')
# full classification should update only when opened, not on every frame
rep("window.__abSorted=sorted;const head=abMode==='race'?","window.__abSorted=sorted;if(!dataModal.classList.contains('open'))return;const head=abMode==='race'?","defer full classification render")
# Ensure race data opens from pause only and escape closes data first
rep("$('pausebox').addEventListener('click',e=>{if(e.target===$('pausebox'))return});","$('pausebox').addEventListener('click',e=>{if(e.target===$('pausebox'))return});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&dataModal.classList.contains('open')){$('apexDataClose').click()}});",'modal close handling')
# Avoid reversed camera response: keep visual yaw consistent with actual lateral movement; button and tilt now share same calibrated axis.
s += '\n<!-- APEX_RUSH_V21_COMPACT_BROADCAST_STEERING: compact nearby timing tower, full data moved to pause, steering polarity corrected, pointer capture -->\n'
p.write_text(s,encoding='utf-8')
blocks=re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S)
for i,b in enumerate(blocks):
 if not b.strip():continue
 f=p.parent/f'apexrush_v21_{i}.js';f.write_text(b,encoding='utf-8')
 subprocess.run(['node','--check',str(f)],check=True);f.unlink()
print('Applied v2.1 compact live timing, pause data, steering polarity and touch capture; inline JS syntax passed')
