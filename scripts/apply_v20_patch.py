from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
if 'APEX_RUSH_V20_BROADCAST_CONTROLS' in s:
 print('v2.0 already applied'); raise SystemExit(0)
def rep(old,new,label):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(f'{label}: expected exactly one match, found {n}')
 s=s.replace(old,new,1)
css=r'''<style id="apex-v20-broadcast">
#leader,#apexSideTiming{display:none!important}
#apexBroadcast{position:absolute;z-index:18;left:10px;top:92px;width:min(430px,calc(100vw - 20px));max-height:min(54vh,390px);display:flex;flex-direction:column;overflow:hidden;border:1px solid #ffffff26;border-left:3px solid #e10623;border-radius:9px;background:rgba(5,10,18,.94);box-shadow:0 12px 34px #0009;color:#f4f6fa;font:10px/1.25 Arial,sans-serif;pointer-events:auto;backdrop-filter:blur(8px)}
#apexBroadcast .ab-head{display:flex;align-items:center;justify-content:space-between;padding:8px 10px;background:linear-gradient(90deg,#171f2c,#0a111b);border-bottom:1px solid #ffffff1c}
#apexBroadcast .ab-title{font-weight:1000;letter-spacing:1.7px;color:#fff;font-size:10px}#apexBroadcast .ab-sub{color:#92a1b4;font-size:8px;letter-spacing:1px;margin-top:3px}
#apexBroadcast .ab-tabs{display:flex;gap:4px}#apexBroadcast .ab-tab{border:1px solid #ffffff1a;border-radius:4px;padding:5px 7px;background:#1b2634;color:#aab7c7;font:bold 8px Arial}
#apexBroadcast .ab-tab.active{background:#e10623;color:white;border-color:#ff5268}
#apexBroadcast .ab-scroll{overflow:auto;overscroll-behavior:contain;scrollbar-width:thin}
#apexBroadcast table{width:100%;border-collapse:collapse;table-layout:fixed;font-variant-numeric:tabular-nums}
#apexBroadcast th{position:sticky;top:0;z-index:1;background:#101925;color:#8e9eb1;font-size:7px;letter-spacing:.8px;text-align:right;padding:6px 4px;border-bottom:1px solid #ffffff18}
#apexBroadcast th:nth-child(2),#apexBroadcast td:nth-child(2){text-align:left;width:88px}
#apexBroadcast td{padding:6px 4px;text-align:right;border-bottom:1px solid #ffffff0d;color:#dce3ec;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:9px}
#apexBroadcast tr.player{background:#e106231b}#apexBroadcast tr.player td:nth-child(2){color:#ff7183;font-weight:900}
#apexBroadcast .pos{color:#aebacc;font-weight:900;width:24px}#apexBroadcast .teambar{display:inline-block;width:3px;height:17px;vertical-align:middle;margin-right:5px;border-radius:2px}
#apexBroadcast .driver{font-weight:900;letter-spacing:.35px}#apexBroadcast .number{font-size:8px;color:#8291a5;margin-left:4px}
#apexBroadcast .gap{color:#e7edf5}#apexBroadcast .best{color:#c58bff}#apexBroadcast .last.pb{color:#31d58b}#apexBroadcast .sector-purple{color:#d78aff}#apexBroadcast .sector-green{color:#35d88e}
#apexBroadcast .tyre{display:inline-flex;align-items:center;gap:3px;font-weight:900}#apexBroadcast .tyre i{display:inline-block;width:7px;height:7px;border:2px solid currentColor;border-radius:50%}
#apexBroadcast .ab-foot{display:flex;justify-content:space-between;gap:8px;padding:6px 9px;background:#0b121d;color:#8c9bb0;font-size:8px;letter-spacing:.6px}
#apexBroadcast .ab-foot b{color:#e8edf4}
#apexSteerMode{width:56px;height:48px;font-size:9px;line-height:1.2}
#apexTiltHelp{position:absolute;z-index:17;left:50%;bottom:98px;transform:translateX(-50%);padding:7px 10px;border:1px solid #ffffff25;border-radius:7px;background:#07101ddd;color:#eaf0f8;font:9px Arial;white-space:nowrap;display:none;pointer-events:none}
#apexTiltHelp.show{display:block}
@media(max-width:700px){#apexBroadcast{left:6px;top:88px;width:min(365px,calc(100vw - 12px));max-height:36vh}#apexBroadcast td{padding:5px 3px;font-size:8px}#apexBroadcast th{font-size:6px;padding:5px 2px}#apexBroadcast th:nth-child(2),#apexBroadcast td:nth-child(2){width:70px}#apexBroadcast .ab-head{padding:6px 7px}#apexBroadcast .ab-foot{padding:5px 7px;font-size:7px}}
@media(orientation:portrait){#apexBroadcast{top:78px;width:calc(100vw - 12px);max-height:29vh}#apexBroadcast .ab-scroll{max-height:22vh}#apexBroadcast td{padding:4px 3px}#apexBroadcast th:nth-child(2),#apexBroadcast td:nth-child(2){width:66px}}
</style>'''
rep('</head>',css+'\n</head>','broadcast CSS')
rep('<script src="three.min.js"></script>','<script src="three.min.js" defer></script>','defer Three.js for fast menu')
rep('<div id="hud" class="hidden">','''<div id="hud" class="hidden">
 <section id="apexBroadcast" aria-label="Live race classification">
  <div class="ab-head"><div><div class="ab-title">LIVE CLASSIFICATION</div><div class="ab-sub" id="abSession">RACE · TIMING TOWER</div></div><div class="ab-tabs"><button class="ab-tab active" data-ab-tab="race">RACE</button><button class="ab-tab" data-ab-tab="sectors">SECTORS</button></div></div>
  <div class="ab-scroll"><table><thead id="abThead"></thead><tbody id="abRows"></tbody></table></div>
  <div class="ab-foot"><span>LAP <b id="abLap">1/3</b> · <b id="abFlag">GREEN</b></span><span>TRACK <b id="abTrackTemp">DRY</b> · PIT <b id="abPit">OPEN</b></span></div>
 </section>
 <div id="apexTiltHelp">TILT STEERING ON · MOVE PHONE LEFT / RIGHT</div>''','broadcast HTML')
rep('<button class="control smallbtn" id="drsbtn">DRS<br>OFF</button><button class="control pedal brake" id="brake">BRAKE</button>','''<button class="control smallbtn" id="drsbtn">DRS<br>OFF</button><button class="control smallbtn" id="apexSteerMode">TILT<br>OFF</button><button class="control pedal brake" id="brake">BRAKE</button>''','tilt toggle button')
rep("const steerInput=(keys.left?-1:0)+(keys.right?1:0);steer=THREE.MathUtils.damp(steer,steerInput,5,dt);","const buttonSteer=(keys.left?-1:0)+(keys.right?1:0);const tiltSteer=tiltEnabled?tiltValue:0;const steerInput=THREE.MathUtils.clamp(buttonSteer+tiltSteer,-1,1);steer=THREE.MathUtils.damp(steer,steerInput,7,dt);",'steering input')
rep("player.rotation.y=Math.atan2(tangent.x,tangent.z)-steer*.13;","player.rotation.y=Math.atan2(tangent.x,tangent.z)+steer*.13;",'steering yaw direction')
needle="const cars=[];const player=makeCar(0xe5263d,11,true);cars.push({mesh:player,player:true,progress:0,lane:0,speed:0,team:0});\nfor(let i=0;i<21;i++){const team=Math.floor(i/2),car=makeAICar(teams[team],i+1,false);cars.push({mesh:car,player:false,progress:-((i+1)*.008),lane:(i%2?1:-1)*2.7,speed:0,team,skill:.88+(i%5)*.035,phase:i*.7})}"
grid="""const APEX_2026_GRID=[
 {n:81,t:'PIA',name:'PIASTRI',team:'McLAREN',color:'#ff8700'},{n:1,t:'NOR',name:'NORRIS',team:'McLAREN',color:'#ff8700'},
 {n:16,t:'LEC',name:'LECLERC',team:'FERRARI',color:'#e8002d'},{n:44,t:'HAM',name:'HAMILTON',team:'FERRARI',color:'#e8002d'},
 {n:3,t:'VER',name:'VERSTAPPEN',team:'RED BULL',color:'#3671c6'},{n:6,t:'HAD',name:'HADJAR',team:'RED BULL',color:'#3671c6'},
 {n:63,t:'RUS',name:'RUSSELL',team:'MERCEDES',color:'#27f4d2'},{n:12,t:'ANT',name:'ANTONELLI',team:'MERCEDES',color:'#27f4d2'},
 {n:18,t:'STR',name:'STROLL',team:'ASTON MARTIN',color:'#229971'},{n:14,t:'ALO',name:'ALONSO',team:'ASTON MARTIN',color:'#229971'},
 {n:31,t:'OCO',name:'OCON',team:'HAAS',color:'#b6babd'},{n:87,t:'BEA',name:'BEARMAN',team:'HAAS',color:'#b6babd'},
 {n:41,t:'LIN',name:'LINDBLAD',team:'RACING BULLS',color:'#6692ff'},{n:30,t:'LAW',name:'LAWSON',team:'RACING BULLS',color:'#6692ff'},
 {n:23,t:'ALB',name:'ALBON',team:'WILLIAMS',color:'#1868db'},{n:55,t:'SAI',name:'SAINZ',team:'WILLIAMS',color:'#1868db'},
 {n:10,t:'GAS',name:'GASLY',team:'ALPINE',color:'#ff87bc'},{n:43,t:'COL',name:'COLAPINTO',team:'ALPINE',color:'#ff87bc'},
 {n:27,t:'HUL',name:'HULKENBERG',team:'AUDI',color:'#f50537'},{n:5,t:'BOR',name:'BORTOLETO',team:'AUDI',color:'#f50537'},
 {n:77,t:'BOT',name:'BOTTAS',team:'CADILLAC',color:'#b4a77e'}
];
const cars=[];const player=makeCar(0x101820,11,true);cars.push({mesh:player,player:true,progress:0,lane:0,speed:0,team:10,driver:{n:11,t:'YOU',name:'YOU',team:'CADILLAC',color:'#b4a77e'}});
for(let i=0;i<21;i++){const driver=APEX_2026_GRID[i];const teamIndex=Math.max(0,['McLAREN','FERRARI','RED BULL','MERCEDES','ASTON MARTIN','HAAS','RACING BULLS','WILLIAMS','ALPINE','AUDI','CADILLAC'].indexOf(driver.team));const car=makeAICar(parseInt(driver.color.slice(1),16),driver.n,false);cars.push({mesh:car,player:false,progress:-((i+1)*.008),lane:(i%2?1:-1)*2.7,speed:0,team:teamIndex,skill:.88+(i%5)*.035,phase:i*.7,driver})}
function resetCarTiming(c){const phase=((c.progress%1)+1)%1;c.timing={lap:0,sector:Math.min(2,Math.floor(phase*3)),sectorStart:0,sectors:['--','--','--'],bestSectors:[Infinity,Infinity,Infinity],lastLap:0,bestLap:Infinity,lapStart:0,tyre:c.player?'SOFT':(['SOFT','MEDIUM','HARD'][c.team%3]),tyreAge:0,pits:0,lastPB:false}}
function updateCarTiming(c,clock){if(!c.timing)resetCarTiming(c);const lap=Math.max(0,Math.floor(c.progress+1e-8)),phase=((c.progress%1)+1)%1,sector=Math.min(2,Math.floor(phase*3));if(lap>c.timing.lap){const s3=clock-c.timing.sectorStart;c.timing.sectors[2]=s3;c.timing.bestSectors[2]=Math.min(c.timing.bestSectors[2],s3);const lapTime=clock-c.timing.lapStart;if(c.timing.lap>=0){c.timing.lastLap=lapTime;c.timing.lastPB=lapTime<c.timing.bestLap;c.timing.bestLap=Math.min(c.timing.bestLap,lapTime);c.timing.tyreAge++}c.timing.lap=lap;c.timing.lapStart=clock;c.timing.sectorStart=clock;c.timing.sector=0}else if(sector!==c.timing.sector){if(sector>c.timing.sector){const split=clock-c.timing.sectorStart;c.timing.sectors[c.timing.sector]=split;c.timing.bestSectors[c.timing.sector]=Math.min(c.timing.bestSectors[c.timing.sector],split)}else{c.timing.sectors=['--','--','--'];c.timing.lapStart=clock}c.timing.sectorStart=clock;c.timing.sector=sector}}
"""
rep(needle,grid,'2026 driver grid and telemetry')
rep("const keys={};function bindHold(id,fn){","""const keys={};let tiltEnabled=false,tiltValue=0,tiltCenter=0,tiltSamples=[],tiltAxis='gamma',tiltSign=1,tiltSeen=false;
function handleOrientation(e){let raw;if(Math.abs((screen.orientation&&screen.orientation.angle)||0)%180===90){raw=e.beta;tiltAxis='beta';tiltSign=(screen.orientation.angle===90?-1:1)}else{raw=e.gamma;tiltAxis='gamma';tiltSign=1}if(typeof raw!=='number'||!Number.isFinite(raw))return;tiltSeen=true;if(tiltSamples.length<18){tiltSamples.push(raw);if(tiltSamples.length===18)tiltCenter=tiltSamples.reduce((a,b)=>a+b,0)/tiltSamples.length;return}const delta=(raw-tiltCenter)*tiltSign;const dead=2.2;const normalized=Math.abs(delta)<dead?0:Math.sign(delta)*Math.min(1,(Math.abs(delta)-dead)/17);tiltValue=THREE.MathUtils.damp(tiltValue,normalized,5,.033)}
function enableTilt(){if(tiltEnabled){tiltEnabled=false;tiltValue=0;$('apexSteerMode').innerHTML='TILT<br>OFF';$('apexSteerMode').classList.remove('on');$('apexTiltHelp').classList.remove('show');return}const begin=()=>{tiltSamples=[];tiltCenter=0;tiltSeen=false;tiltEnabled=true;addEventListener('deviceorientation',handleOrientation,true);$('apexSteerMode').innerHTML='TILT<br>ON';$('apexSteerMode').classList.add('on');$('apexTiltHelp').textContent='TILT ON · HOLD PHONE LEVEL TO CALIBRATE';$('apexTiltHelp').classList.add('show');setTimeout(()=>{$('apexTiltHelp').classList.remove('show');if(!tiltSeen){tiltEnabled=false;tiltValue=0;$('apexSteerMode').innerHTML='TILT<br>N/A';$('apexSteerMode').classList.remove('on');$('apexTiltHelp').textContent='SENSOR NOT AVAILABLE · USE LEFT / RIGHT BUTTONS';$('apexTiltHelp').classList.add('show');setTimeout(()=>$('apexTiltHelp').classList.remove('show'),2400)}},1800)};if(typeof DeviceOrientationEvent!=='undefined'&&typeof DeviceOrientationEvent.requestPermission==='function'){DeviceOrientationEvent.requestPermission().then(v=>{if(v==='granted')begin();else $('apexSteerMode').innerHTML='TILT<br>DENIED'}).catch(()=>{$('apexSteerMode').innerHTML='TILT<br>N/A'})}else if('DeviceOrientationEvent'in window){begin()}else{$('apexSteerMode').innerHTML='TILT<br>N/A'}}
$('apexSteerMode').addEventListener('click',enableTilt);
function bindHold(id,fn){""",'tilt sensor')
rep("function startRace(){running=false;paused=false;finished=false;racePhase='countdown';","function startRace(){tiltValue=0;running=false;paused=false;finished=false;racePhase='countdown';",'timing reset')
rep("placeOnTrack(c.mesh,c.progress,c.lane)});$('menu')", "placeOnTrack(c.mesh,c.progress,c.lane);resetCarTiming(c)});$('menu')",'reset timing after grid placement')
rep("playerProgress+=(speed/APEX_TRACK.length)*dt;const lateral=steer*dt*speed*.045;","playerProgress+=(speed/APEX_TRACK.length)*dt;cars[0].progress=playerProgress;updateCarTiming(cars[0],elapsed);const lateral=steer*dt*speed*.045;",'player sector timing')
rep("c.progress+=c.speed*dt/22.0;if(ahead&&Math.sin(elapsed*1.8+c.phase)>.1)","c.progress+=c.speed*dt/22.0;updateCarTiming(c,elapsed);if(ahead&&Math.sin(elapsed*1.8+c.phase)>.1)",'AI sector timing')
tick=chr(96);old="$('timing').innerHTML=sorted.slice(0,5).map((c,i)=>"+tick+"P$"+"{i+1} $"+"{c.player?'YOU':'TEAM '+(c.team+1)}"+tick+").join('<br>');"
new="$('timing').innerHTML=sorted.slice(0,5).map((c,i)=>'P'+(i+1)+' '+(c.player?'YOU':c.driver.t)).join('<br>');if(!window.__abLast||elapsed-window.__abLast>.24){window.__abLast=elapsed;renderBroadcast(sorted)}"
rep(old,new,'remove fake classification')
needle2="function fmt(s){const m=Math.floor(s/60),sec=(s%60).toFixed(1).padStart(4,'0');return String(m).padStart(2,'0')+':'+sec}"
renderer=r'''function fmt(s){const m=Math.floor(s/60),sec=(s%60).toFixed(1).padStart(4,'0');return String(m).padStart(2,'0')+':'+sec}
function fmtGap(s){if(!Number.isFinite(s)||s<0)return'—';return'+'+s.toFixed(1)}
let abMode='race';document.querySelectorAll('[data-ab-tab]').forEach(b=>b.addEventListener('click',()=>{abMode=b.dataset.abTab;document.querySelectorAll('[data-ab-tab]').forEach(x=>x.classList.toggle('active',x===b));if(window.__abSorted)renderBroadcast(window.__abSorted)}));
const abHead=$('abThead'),abRows=$('abRows');
function renderBroadcast(sorted){window.__abSorted=sorted;const head=abMode==='race'?['POS','DRIVER','GAP','INT','LAST','BEST','TYRE','PIT']:['POS','DRIVER','S1','S2','S3','LAST','BEST','TYRE'];abHead.innerHTML='<tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr>';const leader=sorted[0],sessionBestLap=Math.min(...sorted.map(c=>c.timing?.bestLap??Infinity)),sessionBestSectors=[0,1,2].map(k=>Math.min(...sorted.map(c=>c.timing?.bestSectors?.[k]??Infinity))),refSpeed=c=>Math.max(22,c.player?speed:(c.speed||.4)*APEX_TRACK.length/22);const rows=sorted.map((c,i)=>{const prev=sorted[i-1],gap=i?((leader.progress-c.progress)*APEX_TRACK.length)/Math.max(22,(refSpeed(leader)+refSpeed(c))*.5):0,interval=i?((prev.progress-c.progress)*APEX_TRACK.length)/Math.max(22,(refSpeed(prev)+refSpeed(c))*.5):0,t=c.timing||{},d=c.driver||{t:c.player?'YOU':'CAR',n:c.mesh.userData.number,color:'#e10623'},tyreColor=t.tyre==='SOFT'?'#e34b58':t.tyre==='MEDIUM'?'#f1c84b':'#e9e9e9',tyreLetter=t.tyre==='SOFT'?'S':t.tyre==='MEDIUM'?'M':'H';const lapsBehind=i?Math.max(0,Math.floor(leader.progress)-Math.floor(c.progress)):0,prevLapsBehind=i?Math.max(0,Math.floor(prev.progress)-Math.floor(c.progress)):0;const driver='<span class="teambar" style="background:'+d.color+'"></span><span class="driver">'+d.t+'</span><span class="number">'+d.n+'</span>';const tyre='<span class="tyre" style="color:'+tyreColor+'"><i></i>'+tyreLetter+(t.tyreAge||0)+'</span>';let cells;if(abMode==='race'){cells=['<span class="pos">'+(i+1)+'</span>',driver,'<span class="gap">'+(i?(lapsBehind?'+'+lapsBehind+' LAP':fmtGap(gap)):'LEADER')+'</span>','<span>'+(i?(prevLapsBehind?'+'+prevLapsBehind+' LAP':fmtGap(interval)):'—')+'</span>','<span class="'+(t.lastPB?'last pb':'last')+'">'+(t.lastLap?fmt(t.lastLap):'--:--.-')+'</span>','<span class="'+(t.bestLap===sessionBestLap?'best':'last pb')+'">'+(Number.isFinite(t.bestLap)?fmt(t.bestLap):'--:--.-')+'</span>',tyre,'<span>'+(t.pits||0)+'</span>']}else{cells=['<span class="pos">'+(i+1)+'</span>',driver];t.sectors.forEach((v,k)=>cells.push('<span class="'+(typeof v==='number'&&v===sessionBestSectors[k]?'sector-purple':typeof v==='number'&&v<=t.bestSectors[k]?'sector-green':'')+'">'+(typeof v==='number'?fmt(v):'--:--.-')+'</span>'));cells.push('<span>'+(t.lastLap?fmt(t.lastLap):'--:--.-')+'</span>','<span class="'+(t.bestLap===sessionBestLap?'best':'last pb')+'">'+(Number.isFinite(t.bestLap)?fmt(t.bestLap):'--:--.-')+'</span>',tyre)}return'<tr class="'+(c.player?'player':'')+'">'+cells.map(x=>'<td>'+x+'</td>').join('')+'</tr>'}).join('');abRows.innerHTML=rows;$('abLap').textContent=$('lap').textContent;$('abSession').textContent=mode+' · '+APEX_TRACK.name.toUpperCase();$('abFlag').textContent='GREEN';$('abTrackTemp').textContent='DRY';$('abPit').textContent='OPEN'}'''
rep(needle2,renderer,'broadcast renderer')
oldcap="$('start').addEventListener('click',()=>{if(!window.__apexGameReady){say('3D game engine did not load. Check internet connection, then reload.')}},true);"
newcap="$('start').addEventListener('click',e=>{if(!window.__apexGameReady){e.preventDefault();e.stopImmediatePropagation();if(window.__apexBooting)return;window.__apexBooting=true;say('Loading race engine…');let tries=0;const boot=()=>{if(window.THREE){try{window.__apexInitGame();window.__apexStartRace();window.__apexBooting=false}catch(err){window.__apexBooting=false;say('Engine error: '+String(err&&err.message||err).slice(0,110))}}else if(++tries<100){setTimeout(boot,50)}else{window.__apexBooting=false;say('3D engine failed to load. Reload and try again.')}};setTimeout(boot,20)}},true);"
rep(oldcap,newcap,'lazy engine start')
rep('<script>\nconst THREE=window.THREE;','<script>\nwindow.__apexInitGame=()=>{\nconst THREE=window.THREE;','lazy engine wrapper')
rep("window.__apexGameReady=true;$('start').onclick=startRace;","window.__apexStartRace=startRace;$('start').onclick=startRace;",'lazy engine ready')
rep('\n</script>\n</body></html>','\nwindow.__apexGameReady=true;};\n</script>\n</body></html>','lazy engine wrapper close')
s+='\n<!-- APEX_RUSH_V20_BROADCAST_CONTROLS: F1-style timing tower, live lap/sector timing, corrected steering, tilt sensor, lazy scene init -->\n'
p.write_text(s,encoding='utf-8')
blocks=re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S)
for i,b in enumerate(blocks):
 if not b.strip(): continue
 f=p.parent/f'apexrush_v20_script_{i}.js';f.write_text(b,encoding='utf-8')
 subprocess.run(['node','--check',str(f)],check=True);f.unlink()
print('Applied v2.0 broadcast/classification, steering and tilt controls; inline JS syntax passed')
