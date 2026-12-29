#!/usr/bin/env python3
from pathlib import Path
import re
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
if "APEX_RUSH_V11_CORE" in s:
 print("v1.1 already applied"); raise SystemExit(0)
def rep(old,new,label):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(label+": expected 1 match, found "+str(n))
 s=s.replace(old,new,1)
s,n=re.subn(r'\n<!-- APEX_RUSH_2026_UPGRADE: independent 2026 race HUD and visual polish -->.*?</script>','',s,count=1,flags=re.S)
if n: print("Removed prototype HUD and fake telemetry loop")
rep('''#center small{display:block;font-size:11px;letter-spacing:3px;color:#ff5367}
''','''#center small{display:block;font-size:11px;letter-spacing:3px;color:#ff5367}
#startLights{position:absolute;top:calc(17% + 72px);left:50%;transform:translateX(-50%);display:flex;gap:9px;padding:10px 15px;background:#050a12d9;border:1px solid #ffffff38;border-radius:12px;box-shadow:0 8px 28px #0009}
.start-light{width:clamp(18px,5vw,27px);height:clamp(18px,5vw,27px);border-radius:50%;background:#242b35;border:2px solid #66717e;box-shadow:inset 0 2px 5px #000}
.start-light.lit{background:#ff1838;border-color:#ff8290;box-shadow:0 0 15px #ff1838,inset 0 0 5px #fff}
@media(orientation:portrait){#startLights{top:calc(25% + 68px)}}
''',"countdown CSS")
rep(''' <div id="center"><small>RACE CONTROL</small><span id="call">LIGHTS OUT</span></div>
''',''' <div id="center"><small>RACE CONTROL</small><span id="call">GET READY</span></div>
 <div id="startLights" class="hidden" aria-label="Starting lights"><i class="start-light"></i><i class="start-light"></i><i class="start-light"></i><i class="start-light"></i><i class="start-light"></i></div>
''',"start lights")
rep('''  <div class="tile"><div class="k">SPEED</div><div class="v"><span id="speed">0</span><span class="unit"> km/h</span></div></div>
''','''  <div class="tile"><div class="k">SPEED</div><div class="v"><span id="speed">0</span><span class="unit"> km/h</span></div><div class="k">GEAR <b id="gear">N</b> · RPM <b id="rpm">0</b></div></div>
''',"gear RPM")
rep(''' <div id="status">ERS <b id="ers">100%</b><br>DRS <b id="drs">OFF</b><br>TYRE <b id="tyre">SOFT</b></div>
''',''' <div id="status">ERS <b id="ers">100%</b><br>DRS <b id="drs">OFF</b><br>TYRE <b id="tyre">SOFT</b><br><span id="lapTimes">LAST --:-- · BEST --:--</span></div>
''',"lap timing")
rep("const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});\nrenderer.setPixelRatio(Math.min(devicePixelRatio,1.25));renderer.setSize(innerWidth,innerHeight);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;renderer.info.autoReset=true;document.body.prepend(renderer.domElement);","const renderer=new THREE.WebGLRenderer({antialias:false,powerPreference:'low-power',stencil:false,depth:true});\nrenderer.setPixelRatio(Math.min(devicePixelRatio,1.0));renderer.setSize(innerWidth,innerHeight);renderer.shadowMap.enabled=false;renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.NoToneMapping;renderer.info.autoReset=true;document.body.prepend(renderer.domElement);","renderer profile")
rep("sun.position.set(-65,95,30);sun.castShadow=true;sun.shadow.mapSize.set(768,768);sun.shadow.camera.left=-110;sun.shadow.camera.right=110;sun.shadow.camera.top=110;sun.shadow.camera.bottom=-110;scene.add(sun);","sun.position.set(-65,95,30);sun.castShadow=false;scene.add(sun);","shadows")
rep("const particleCount=100;","const particleCount=36;","particles")
needle="const cars=[];const player=makeCar(0xe5263d,11,true);cars.push({mesh:player,player:true,progress:0,lane:0,speed:0,team:0});\nfor(let i=0;i<21;i++){const team=Math.floor(i/2),car=makeCar(teams[team],i+1,false);"
replacement="""function makeAICar(color,number){
 const g=new THREE.Group(),body=mat(color,.48,.18),dark=carbon;
 box(g,.92,.25,2.55,body,0,.48,-.05);box(g,.46,.2,2.15,body,0,.65,.05);
 const nose=new THREE.Mesh(new THREE.ConeGeometry(.3,2.15,4),body);nose.rotation.x=Math.PI/2;nose.position.set(0,.48,1.55);g.add(nose);
 box(g,2.05,.1,.35,dark,0,.3,1.92);box(g,1.75,.12,.42,dark,0,.66,-1.55);
 box(g,.55,.38,.95,body,-.62,.45,-.35);box(g,.55,.38,.95,body,.62,.45,-.35);
 const cockpit=new THREE.Mesh(new THREE.SphereGeometry(.29,8,6),glass);cockpit.scale.set(1,.48,1.1);cockpit.position.set(0,.85,.15);g.add(cockpit);
 const wheels=[];for(const x of [-.78,.78])for(const z of [-1.22,1.28]){const w=new THREE.Mesh(new THREE.CylinderGeometry(.39,.39,.25,10),rubber);w.rotation.z=Math.PI/2;w.position.set(x,.38,z);g.add(w);wheels.push(w)}
 g.userData={wheels,number,color};scene.add(g);return g;
}
const cars=[];const player=makeCar(0xe5263d,11,true);cars.push({mesh:player,player:true,progress:0,lane:0,speed:0,team:0});
for(let i=0;i<21;i++){const team=Math.floor(i/2),car=makeAICar(teams[team],i+1,false);"""
rep(needle,replacement,"AI LOD")
rep("let mode='QUICK RACE',laps=3,running=false,paused=false,finished=false,elapsed=0,speed=0,steer=0,throttle=false,braking=false,ersOn=false,drsOn=false,camMode=0,playerProgress=0,tyreWear=0,ersEnergy=100;","let mode='QUICK RACE',laps=3,running=false,paused=false,finished=false,elapsed=0,speed=0,steer=0,throttle=false,braking=false,ersOn=false,drsOn=false,camMode=0,playerProgress=0,tyreWear=0,ersEnergy=100,racePhase='menu',countdownElapsed=0,lapStartElapsed=0,lastLapTime=0,bestLap=Infinity,lastLapIndex=0;","race state")
old="function startRace(){running=true;paused=false;finished=false;elapsed=0;speed=0;steer=0;playerProgress=0;tyreWear=0;ersEnergy=100;ersOn=false;drsOn=false;throttle=false;braking=false;keys.left=false;keys.right=false;player.userData.lateral=0;cars.forEach((c,i)=>{c.progress=c.player?0:-.018-(i-1)*.006;c.speed=c.player?0:0.44+(i%6)*.012;c.lane=c.player?0:(i%2?2.6:-2.6);placeOnTrack(c.mesh,c.progress,c.lane)});$('menu').classList.add('hidden');$('pausebox').classList.add('hidden');$('finishbox').classList.add('hidden');$('hud').classList.remove('hidden');$('call').textContent='LIGHTS OUT';setTimeout(()=>{if(running)$('call').textContent=''},1700)}"
new="function startRace(){running=false;paused=false;finished=false;racePhase='countdown';countdownElapsed=0;elapsed=0;lapStartElapsed=0;lastLapTime=0;bestLap=Infinity;lastLapIndex=0;speed=0;throttle=false;steer=0;playerProgress=0;tyreWear=0;ersEnergy=100;ersOn=false;drsOn=false;braking=false;keys.left=false;keys.right=false;player.userData.lateral=0;cars.forEach((c,i)=>{c.progress=c.player?0:-.018-(i-1)*.006;c.speed=0;c.lane=c.player?0:(i%2?2.6:-2.6);placeOnTrack(c.mesh,c.progress,c.lane)});$('menu').classList.add('hidden');$('pausebox').classList.add('hidden');$('finishbox').classList.add('hidden');$('hud').classList.remove('hidden');$('call').textContent='GET READY';$('startLights').classList.remove('hidden');document.querySelectorAll('.start-light').forEach(x=>x.className='start-light');$('time').textContent='00:00';$('speed').textContent='0';$('gear').textContent='N';$('rpm').textContent='0';$('lapTimes').textContent='LAST --:-- · BEST --:--';}"
rep(old,new,"race start")
rep("if(!running||paused||finished)return;elapsed+=dt;","if(paused||finished)return;\n if(racePhase==='countdown'){countdownElapsed+=dt;const lit=Math.min(5,Math.floor(countdownElapsed/.72)+1);document.querySelectorAll('.start-light').forEach((x,i)=>x.className='start-light'+(countdownElapsed<4.35&&i<lit?' lit':''));if(countdownElapsed>=4.35){racePhase='running';running=true;$('startLights').classList.add('hidden');$('call').textContent='LIGHTS OUT';setTimeout(()=>{if(racePhase==='running')$('call').textContent=''},1200);}else{return}}\n if(!running)return;elapsed+=dt;\n const completedLaps=Math.floor(playerProgress);if(completedLaps>lastLapIndex){lastLapTime=elapsed-lapStartElapsed;bestLap=Math.min(bestLap,lastLapTime);lapStartElapsed=elapsed;lastLapIndex=completedLaps;}","countdown and lap timer")
rep("for(let i=1;i<cars.length;i++){const c=cars[i];let ahead=cars.filter((o,j)=>j!==i&&o.progress>c.progress&&o.progress-c.progress<.018&&Math.abs(o.lane-c.lane)<2.4).length;const target=.48*c.skill+(ahead?-.06:0);","for(let i=1;i<cars.length;i++){const c=cars[i];let ahead=0;for(let j=0;j<cars.length;j++){if(j!==i){const o=cars[j];if(o.progress>c.progress&&o.progress-c.progress<.018&&Math.abs(o.lane-c.lane)<2.4)ahead++;}}const target=.48*c.skill+(ahead?-.06:0);","AI scan")
rep("$('pos').textContent='P'+pos;$('lap').textContent=Math.min(laps,Math.floor(playerProgress)+1)+'/'+laps;$('speed').textContent=Math.round(speed*3.6);$('time').textContent=fmt(elapsed);$('ers').textContent=","$('pos').textContent='P'+pos;$('lap').textContent=Math.min(laps,Math.floor(playerProgress)+1)+'/'+laps;$('speed').textContent=Math.round(speed*3.6);const currentGear=speed<1?'N':Math.min(8,Math.floor(speed/10.8)+1);$('gear').textContent=currentGear;$('rpm').textContent=speed<1?'0':Math.round(4200+(speed%10.8)*930).toLocaleString();$('time').textContent=fmt(elapsed);$('lapTimes').textContent='LAST '+(lastLapTime?fmt(lastLapTime):'--:--')+' · BEST '+(Number.isFinite(bestLap)?fmt(bestLap):'--:--');$('ers').textContent=","race HUD")
rep("camera.position.lerp(target,1-Math.exp(-dt*5));camera.position.y+=(Math.random()-.5)*Math.min(.035,speed*.00035);camera.lookAt(player.position.clone().addScaledVector(forward,camMode?16:3).add(new THREE.Vector3(0,camMode?.8:1,0)));camera.fov=THREE.MathUtils.damp(camera.fov,62+speed*.075,2.2,dt);camera.updateProjectionMatrix();","camera.position.lerp(target,1-Math.exp(-dt*5));camera.lookAt(player.position.clone().addScaledVector(forward,camMode?16:3).add(new THREE.Vector3(0,camMode?.8:1,0)));","camera optimisation")
rep("if(playerProgress>=laps){finished=true;running=false;","if(playerProgress>=laps){finished=true;running=false;racePhase='finished';","finish state")
rep("function frame(now){const dt=Math.min((now-last)/1000,.04);last=now;update(dt);renderer.render(scene,camera);requestAnimationFrame(frame)}requestAnimationFrame(frame);","let lastFrame=0;function frame(now){if(now-lastFrame<33){requestAnimationFrame(frame);return}const dt=Math.min((now-last)/1000,.05);last=now;lastFrame=now;update(dt);renderer.render(scene,camera);requestAnimationFrame(frame)}requestAnimationFrame(frame);","30fps pacing")
rep("$('quit').onclick=$('home').onclick=()=>{running=false;","$('quit').onclick=$('home').onclick=()=>{running=false;racePhase='menu';$('startLights').classList.add('hidden');","menu reset")
s += "\n<!-- APEX_RUSH_V11_CORE: proper race lights, timing, 30fps pacing, low-power renderer and lightweight rivals -->\n"
p.write_text(s,encoding="utf-8")
print("Applied Apex Rush v1.1 race start, timing and performance upgrade")


# Apex Rush v1.2: redesigned race interface, detailed aero kit and contact physics.
if "APEX_RUSH_V12_MASSIVE" not in s:
 css = r"""
<style id="apex-v12-style">
:root{--ar-red:#ff2948;--ar-cyan:#4de6ff;--ar-panel:rgba(5,10,18,.88);--ar-line:rgba(255,255,255,.14)}
#hud{font-family:Inter,Roboto,Arial,sans-serif!important;color:#f5f7fb!important}
#hud .tile,#status,#center{background:linear-gradient(145deg,rgba(11,19,31,.94),rgba(3,7,13,.88))!important;border:1px solid var(--ar-line)!important;border-radius:13px!important;box-shadow:0 8px 28px #0008!important;backdrop-filter:blur(9px)}
#hud .tile{padding:9px 12px!important;min-width:76px}
#hud .k{font-size:9px!important;letter-spacing:1.8px!important;color:#9caec3!important}
#hud .v{font-weight:900!important;font-style:italic!important;letter-spacing:-1px!important}
#hud #pos{color:var(--ar-red)!important;text-shadow:0 0 16px #ff294855}
#center{border-top:2px solid var(--ar-red)!important;padding:9px 18px!important}
#center span{font-size:clamp(16px,3vw,25px)!important;font-weight:900!important;letter-spacing:2px!important}
#status{line-height:1.9!important;padding:10px 13px!important;font-size:11px!important}
#menu{background:radial-gradient(ellipse at 70% 20%,#25364d 0%,#101a2b 38%,#05080e 78%)!important}
#menu h1{font-size:clamp(38px,9vw,76px)!important;font-weight:1000!important;font-style:italic!important;letter-spacing:-3px!important;text-shadow:0 5px 30px #ff294855!important}
#menu button,#pausebox button,#finishbox button{border-radius:9px!important;font-weight:900!important;letter-spacing:1px!important;text-transform:uppercase!important}
#menu button:first-of-type{background:linear-gradient(100deg,#ff2948,#c90d2b)!important;box-shadow:0 8px 25px #ff294844!important}
#apexRaceTop{position:absolute;z-index:12;top:10px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:12px;padding:7px 13px;border:1px solid #ffffff25;border-radius:8px;background:linear-gradient(90deg,#080d16ed,#141e2ced);font:900 10px/1.2 Arial;letter-spacing:1.5px;pointer-events:none;white-space:nowrap}
#apexRaceTop b{color:var(--ar-red);font-size:12px}
#apexRaceTop .ar-dot{width:6px;height:6px;background:#ff2948;border-radius:50%;box-shadow:0 0 10px #ff2948}
#apexSideTiming{position:absolute;z-index:12;top:68px;left:10px;width:116px;padding:9px;background:#050a12d9;border:1px solid #ffffff20;border-left:2px solid var(--ar-red);border-radius:7px;color:#eaf1fa;font:10px/1.8 Arial;pointer-events:none}
#apexSideTiming strong{display:block;color:#8ea3bb;font-size:8px;letter-spacing:1.5px}
#apexSideTiming .ar-pos{font-size:24px;font-weight:1000;color:#ff2948;font-style:italic}
#apexSideTiming .ar-muted{color:#8b9bb0}
#apexContact{position:absolute;z-index:15;top:42%;left:50%;transform:translate(-50%,-50%);font:1000 18px Arial;letter-spacing:3px;color:#ff304f;text-shadow:0 0 20px #ff304f;opacity:0;pointer-events:none}
#apexContact.show{animation:ar-hit .65s ease-out}
@keyframes ar-hit{0%{opacity:1;transform:translate(-50%,-50%) scale(1.35)}100%{opacity:0;transform:translate(-50%,-70%) scale(.9)}}
@media(orientation:portrait){#apexRaceTop{top:5px;gap:7px;font-size:8px;padding:6px 8px}#apexSideTiming{top:54px;left:5px;width:90px;padding:6px}#apexSideTiming .ar-pos{font-size:19px}#hud .tile{padding:6px 7px!important;min-width:58px}}
</style>
"""
 # Insert styles into document head.
 if "</head>" in s: s=s.replace("</head>",css+"\n</head>",1)
 else: s=css+s
 js = r"""
// APEX_RUSH_V12_MASSIVE: cockpit-style race UI, car aero detailing and contact response.
(()=>{
 const $=id=>document.getElementById(id);
 const root=document.body;
 const top=document.createElement('div');top.id='apexRaceTop';
 top.innerHTML='<span class="ar-dot"></span><b>APEX RUSH</b><span>2026 WORLD SERIES</span><span>RACE CONTROL</span>';
 root.appendChild(top);
 const timing=document.createElement('div');timing.id='apexSideTiming';
 timing.innerHTML='<strong>LIVE CLASSIFICATION</strong><div class="ar-pos" id="arPosition">P1</div><div>GAP <b id="arGap">—</b></div><div>LAP <b id="arLap">1/3</b></div><div class="ar-muted">BEST <b id="arBest">--:--</b></div><div class="ar-muted">LAST <b id="arLast">--:--</b></div>';
 root.appendChild(timing);
 const contact=document.createElement('div');contact.id='apexContact';contact.textContent='CONTACT';root.appendChild(contact);
 // Add a visible, low-cost F1-style aero package to each existing car mesh.
 function aeroKit(mesh,isPlayer){
   if(!mesh||mesh.userData.apexAeroV12)return;
   mesh.userData.apexAeroV12=true;
   const carbonMat=new THREE.MeshStandardMaterial({color:0x111720,metalness:.62,roughness:.34});
   const accentMat=new THREE.MeshStandardMaterial({color:isPlayer?0xff2948:0xe8edf5,metalness:.38,roughness:.4});
   const addBox=(w,h,d,x,y,z,mat)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);m.position.set(x,y,z);mesh.add(m);return m};
   // Universal scale kept deliberately compact so this is an aero-detail pass, not a replacement chassis.
   addBox(1.92,.10,.28,0,.72,1.55,carbonMat); // front wing main plane
   addBox(1.72,.08,.19,0,.82,1.64,accentMat);
   for(const x of [-.72,-.38,.38,.72]) addBox(.045,.19,.38,x,.78,1.54,carbonMat);
   addBox(1.42,.12,.22,0,.84,-1.42,carbonMat); // rear wing
   addBox(1.58,.08,.18,0,.98,-1.42,accentMat);
   addBox(.12,.43,.20,-.68,.68,-1.42,carbonMat);addBox(.12,.43,.20,.68,.68,-1.42,carbonMat);
   addBox(.62,.06,.82,-.69,.47,-.35,carbonMat);addBox(.62,.06,.82,.69,.47,-.35,carbonMat);
   addBox(.12,.06,1.3,-.91,.34,-.25,carbonMat);addBox(.12,.06,1.3,.91,.34,-.25,carbonMat);
   const halo=new THREE.Mesh(new THREE.TorusGeometry(.28,.035,5,12,Math.PI),carbonMat);
   halo.rotation.z=Math.PI;halo.position.set(0,.92,.05);mesh.add(halo);
   const stripe=addBox(.075,.025,1.25,0,.79,-.05,accentMat);
   stripe.material=accentMat;
 }
 if(typeof cars!=='undefined'&&Array.isArray(cars)){
   cars.forEach((c,i)=>aeroKit(c.mesh,!!c.player));
 }
 // Contact response: resolve overlapping car bodies, apply impulse and temporary handling/speed loss.
 let hitCooldown=0,damage=0,contactFlash=0;
 const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
 function contactPhysics(dt){
   if(typeof cars==='undefined'||!Array.isArray(cars)||!running||paused||finished)return;
   hitCooldown=Math.max(0,hitCooldown-dt);contactFlash=Math.max(0,contactFlash-dt);
   for(let i=0;i<cars.length;i++)for(let j=i+1;j<cars.length;j++){
     const a=cars[i],b=cars[j],ma=a.mesh,mb=b.mesh;if(!ma||!mb)continue;
     const dx=mb.position.x-ma.position.x,dz=mb.position.z-ma.position.z;
     const dist=Math.hypot(dx,dz),minDist=1.72;
     if(dist>0.001&&dist<minDist){
       const nx=dx/dist,nz=dz/dist,overlap=minDist-dist;
       const push=overlap*.52;
       ma.position.x-=nx*push;ma.position.z-=nz*push;
       mb.position.x+=nx*push;mb.position.z+=nz*push;
       const relative=Math.abs((a.speed||0)-(b.speed||0));
       if(hitCooldown<=0&&overlap>.12){
         if(a.player||b.player){
           damage=clamp(damage+Math.max(3,relative*12+overlap*15),0,100);
           if(typeof speed!=='undefined'&&a.player)speed=Math.max(0,speed-Math.max(.025,relative*.18+overlap*.04));
           if(typeof speed!=='undefined'&&b.player)speed=Math.max(0,speed-Math.max(.025,relative*.18+overlap*.04));
           contact.textContent=damage>65?'DAMAGE':'CONTACT';contact.classList.remove('show');void contact.offsetWidth;contact.classList.add('show');
           hitCooldown=.48;contactFlash=.3;
         }
         if(!a.player)a.speed=Math.max(.08,(a.speed||0)-.035);
         if(!b.player)b.speed=Math.max(.08,(b.speed||0)-.035);
       }
     }
   }
   // Damage gently reduces acceleration without making the car uncontrollable.
   if(typeof throttle!=='undefined'&&typeof speed!=='undefined'&&damage>0&&throttle){
     speed=Math.max(0,speed-(damage/100)*.0008);
   }
 }
 if(typeof update==='function'){
   const previousUpdate=update;
   update=function(dt){previousUpdate(dt);contactPhysics(dt);};
 }
 // Live race classification overlay reads the existing game state.
 let uiTick=0;
 function refreshOverlay(){
   uiTick++;
   if(uiTick%5===0){
     try{
       const p=$('pos'),l=$('lap'),bt=$('lapTimes');
       if(p)$('arPosition').textContent=p.textContent;
       if(l)$('arLap').textContent=l.textContent;
       if(bt){const t=bt.textContent||'';$('arLast').textContent=(t.match(/LAST\s+([^\s·]+)/)||[])[1]||'--:--';$('arBest').textContent=(t.match(/BEST\s+([^\s]+)/)||[])[1]||'--:--';}
       $('arGap').textContent=damage>0?Math.round(damage)+'% wear':'—';
     }catch(e){}
   }
   requestAnimationFrame(refreshOverlay);
 }
 requestAnimationFrame(refreshOverlay);
})();
"""
 # Place JS at the end of the final existing script so it can access the game scope.
 idx=s.rfind("</script>")
 if idx<0: raise SystemExit("Cannot locate game script closing tag")
 s=s[:idx]+js+"\n"+s[idx:]
 s += "\n<!-- APEX_RUSH_V12_MASSIVE -->\n"
 p.write_text(s,encoding="utf-8")
 print("Applied Apex Rush v1.2 interface, aero package and collision response")

exec(Path(__file__).with_name('apply_v13_patch.py').read_text(encoding='utf-8'))
exec(Path(__file__).with_name('apply_v14_patch.py').read_text(encoding='utf-8'))
exec(Path(__file__).with_name('apply_v15_patch.py').read_text(encoding='utf-8'))
exec(Path(__file__).with_name('apply_v16_patch.py').read_text(encoding='utf-8'))
exec(Path(__file__).with_name('apply_v17_patch.py').read_text(encoding='utf-8'))
exec(Path(__file__).with_name('apply_v18_patch.py').read_text(encoding='utf-8'))
exec(Path(__file__).with_name('apply_v19_patch.py').read_text(encoding='utf-8'))
exec(Path(__file__).with_name('apply_v20_patch.py').read_text(encoding='utf-8'))
exec(Path(__file__).with_name('apply_v21_patch.py').read_text(encoding='utf-8'))
exec(Path(__file__).with_name('apply_v22_patch.py').read_text(encoding='utf-8'))
