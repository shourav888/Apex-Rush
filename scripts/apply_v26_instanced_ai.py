#!/usr/bin/env python3
"""Apex Rush v2.6: render the 21 AI rivals with shared instanced geometry."""
from pathlib import Path
import re, subprocess

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
marker = "APEX_RUSH_V26_INSTANCED_AI"
if marker in s:
    print("v2.6 already applied")
    raise SystemExit(0)

old_factory = "function makeCar(color,number,isPlayer){return makeAICar(isPlayer?0xb4a77e:color,number)}"
if s.count(old_factory) != 1:
    raise SystemExit(f"player/rival factory anchor: expected 1 match, found {s.count(old_factory)}")

replacement = r"""
// v2.6: one shared instanced chassis, wing and wheel batch for all AI rivals.
// The player's sculpted car remains unchanged; AI race physics still use proxy Groups.
const apexV26AI = { body:null, wings:null, wheels:null, next:0, count:21 };
function apexV26EnsureAI(){
 if(apexV26AI.body) return;
 if(!THREE.InstancedMesh) throw new Error('InstancedMesh is required for the v2.6 AI renderer');
 const bodyGeo=new THREE.BoxGeometry(1.12,.30,3.05);
 const wingGeo=new THREE.BoxGeometry(1,1,1);
 const wheelGeo=new THREE.CylinderGeometry(.34,.34,.24,10);
 wheelGeo.rotateZ(Math.PI/2);
 const bodyMat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.48,metalness:.16});
 const carbonMat=new THREE.MeshStandardMaterial({color:0x10151c,roughness:.78,metalness:.18});
 apexV26AI.body=new THREE.InstancedMesh(bodyGeo,bodyMat,apexV26AI.count);
 apexV26AI.wings=new THREE.InstancedMesh(wingGeo,carbonMat,apexV26AI.count*2);
 apexV26AI.wheels=new THREE.InstancedMesh(wheelGeo,carbonMat,apexV26AI.count*4);
 for(const batch of [apexV26AI.body,apexV26AI.wings,apexV26AI.wheels]){
  batch.frustumCulled=false;batch.castShadow=false;batch.receiveShadow=false;
  batch.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(batch);
 }
}
function apexV26MakeAIProxy(color,number){
 apexV26EnsureAI();
 if(apexV26AI.next>=apexV26AI.count) throw new Error('v2.6 AI grid exceeds 21 rivals');
 const index=apexV26AI.next++;
 apexV26AI.body.setColorAt(index,new THREE.Color(color));
 const proxy=new THREE.Group();
 proxy.userData={wheels:[],number,color,apexV26AIIndex:index};
 return proxy;
}
function apexV26SyncAI(){
 if(!apexV26AI.body||typeof cars==='undefined') return;
 const base=new THREE.Matrix4(),local=new THREE.Matrix4(),out=new THREE.Matrix4();
 const dummy=new THREE.Object3D();
 for(const c of cars){
  if(!c||c.player||!c.mesh||c.mesh.userData.apexV26AIIndex===undefined) continue;
  const idx=c.mesh.userData.apexV26AIIndex;
  c.mesh.updateMatrix();base.copy(c.mesh.matrix);
  dummy.position.set(0,.51,0);dummy.rotation.set(0,0,0);dummy.scale.set(1,1,1);dummy.updateMatrix();
  out.multiplyMatrices(base,dummy.matrix);apexV26AI.body.setMatrixAt(idx,out);
  for(let wing=0;wing<2;wing++){
   dummy.position.set(0,wing===0?.34:.34,wing===0?1.48:-1.43);
   dummy.rotation.set(0,0,0);dummy.scale.set(wing===0?1.82:1.48,.075,.25);dummy.updateMatrix();
   out.multiplyMatrices(base,dummy.matrix);apexV26AI.wings.setMatrixAt(idx*2+wing,out);
  }
  const positions=[[-.76,.36,-1.03],[.76,.36,-1.03],[-.76,.36,1.03],[.76,.36,1.03]];
  for(let w=0;w<4;w++){
   const q=positions[w];dummy.position.set(q[0],q[1],q[2]);
   dummy.rotation.set(((typeof elapsed==='number'?elapsed:0)*(c.speed||0)*7)%(Math.PI*2),0,Math.PI/2);dummy.scale.set(1,1,1);dummy.updateMatrix();
   out.multiplyMatrices(base,dummy.matrix);apexV26AI.wheels.setMatrixAt(idx*4+w,out);
  }
 }
 apexV26AI.body.instanceMatrix.needsUpdate=true;
 apexV26AI.wings.instanceMatrix.needsUpdate=true;
 apexV26AI.wheels.instanceMatrix.needsUpdate=true;
}
function makeCar(color,number,isPlayer){
 return isPlayer?makeAICar(0xb4a77e,number):apexV26MakeAIProxy(color,number);
}
"""
s = s.replace(old_factory, replacement, 1)

# Sync the shared AI batches after all normal movement and collision updates.
scripts = list(re.finditer(r"<script(?:\s[^>]*)?>(.*?)</script>", s, re.S))
game = next((m for m in reversed(scripts) if "function update(" in m.group(1) or "update=function" in m.group(1)), None)
if not game:
    raise SystemExit("Could not locate the main game script/update function")
body = game.group(1)
if "apexV26SyncAI();" not in body:
    body += r"""
// Keep instanced rival visuals in lockstep with the existing race simulation.
const apexV26PreviousUpdate=update;
update=function(dt){apexV26PreviousUpdate(dt);apexV26SyncAI();};
"""
    whole = s[game.start():game.end()]
    s = s[:game.start()] + whole.replace(game.group(1), body, 1) + s[game.end():]

s += "\n<!-- APEX_RUSH_V26_INSTANCED_AI: 21 AI cars use 3 shared GPU batches; player car and race simulation preserved -->\n"
p.write_text(s, encoding="utf-8")

scripts = list(re.finditer(r"<script(?:\s[^>]*)?>(.*?)</script>", s, re.S))
game_body = next((m.group(1) for m in reversed(scripts) if "function apexV26EnsureAI()" in m.group(1) and "function apexV26SyncAI()" in m.group(1)), None)
if game_body is None:
    raise SystemExit("v2.6 AI functions missing from main game script")
check = p.parent / "apexrush_v26_syntax_check.js"
check.write_text(game_body, encoding="utf-8")
try:
    subprocess.run(["node", "--check", str(check)], check=True)
finally:
    check.unlink(missing_ok=True)
print("v2.6 applied: 21 AI rivals use shared InstancedMesh batches; player car and race logic preserved; JavaScript syntax passed")
