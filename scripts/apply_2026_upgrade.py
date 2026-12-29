#!/usr/bin/env python3
from pathlib import Path
import re
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
print("APEX_HTML_INSPECT_BEGIN")
print(s)
print("APEX_HTML_INSPECT_END")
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
