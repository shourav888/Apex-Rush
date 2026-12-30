#!/usr/bin/env python3
from pathlib import Path
import re, subprocess
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
if "APEX_RUSH_V23_F1_VISUAL_REBUILD" in s:
 print("v2.3 already applied"); raise SystemExit(0)
def rep(a,b,label):
 global s
 n=s.count(a)
 if n!=1: raise SystemExit(f"{label}: expected one match, found {n}")
 s=s.replace(a,b,1)

# Fix v2.2's early read of a later const binding (street-circuit TDZ).
s=s.replace("grass.map=apexV22StreetCircuit?apexV22ConcreteTexture:grassTexture;grass.color.set(apexV22StreetCircuit?0xffffff:0x8eb08a);",
            "grass.map=['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id)?apexV22ConcreteTexture:grassTexture;grass.color.set(['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id)?0xffffff:0x8eb08a);")
s=s.replace("apexV18GrassMat.map=apexV22StreetCircuit?apexV22ConcreteTexture:grassTexture;apexV18GrassMat.color.set(apexV22StreetCircuit?0xffffff:0x8eb08a);",
            "apexV18GrassMat.map=['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id)?apexV22ConcreteTexture:grassTexture;apexV18GrassMat.color.set(['mc-1929','sg-2008','az-2016','sa-2021','us-2022','us-2023'].includes(APEX_TRACK.id)?0xffffff:0x8eb08a);")
# More realistic width and smoother, higher-resolution road/kerb meshes.
s,n=re.subn(r"const trackW=5\\.2,roadN=\\d+,kerbN=\\d+;","const trackW=4.8,roadN=APEX_TRACK.id==='it-1922'?2800:2400,kerbN=APEX_TRACK.id==='it-1922'?7600:6800;\\n",s,count=1)
if n!=1: raise SystemExit("track width anchor missing")
if "const apexV22StreetCircuit=['mc-1929'" not in s or any("//" in line and "const apexV22StreetCircuit=" in line and line.index("//") < line.index("const apexV22StreetCircuit=") for line in s.splitlines()):
 raise SystemExit("street-circuit profile declaration missing or swallowed by a line comment")
s,n=re.subn(r"MathUtils\.clamp\(\(player\.userData\.lateral\|\|0\)\+lateral,-[0-9.]+,[0-9.]+\)","MathUtils.clamp((player.userData.lateral||0)+lateral,-1.72,1.72)",s,count=1)
if n!=1: raise SystemExit("player lateral limit anchor missing")
s,n=re.subn(r"lane:\(i%2\?1:-1\)\*2\.7","lane:(i%2?1:-1)*1.08",s)
if n<1: raise SystemExit("AI lane anchor missing")

# AI pace is derived from the player's physical speed and the selected circuit length,
# instead of a fixed value that made the field unnaturally fast.
rep("const target=.48*c.skill+(ahead?-.06:0);",
    "const playerPace=THREE.MathUtils.clamp((Math.max(18,speed||0)*22)/APEX_TRACK.length,.22,.62);const monzaIdx=APEX_TRACK._speedTarget?Math.floor((((c.progress%1)+1)%1)*APEX_TRACK._speedTarget.length):0;const monzaCap=APEX_TRACK.id==='it-1922'&&APEX_TRACK._speedTarget?THREE.MathUtils.clamp(Math.sqrt(APEX_TRACK._speedTarget[monzaIdx]/360),.42,1):1;const target=playerPace*(.975+((c.skill||.95)-.95)*.32)*monzaCap+(ahead?-.025:0);",
    "AI pace calibration")

detail=r"""
// v2.3 F1 chassis micro-detail: 220+ independently placed features in four instanced draw calls.
function apexV23AddCarDetail(g,color){
 const cm=new THREE.MeshStandardMaterial({color:0x10151c,metalness:.42,roughness:.46});
 const bm=new THREE.MeshStandardMaterial({color,metalness:.28,roughness:.38});
 const mm=new THREE.MeshStandardMaterial({color:0xaeb8c2,metalness:.78,roughness:.28});
 const am=new THREE.MeshStandardMaterial({color:0xe9edf2,metalness:.32,roughness:.4});
 const c=[],b=[],m=[],a=[];
 const add=(arr,x,y,z,sx,sy,sz,rx=0,ry=0,rz=0)=>arr.push({x,y,z,sx,sy,sz,rx,ry,rz});
 for(const side of [-1,1]){
  for(let i=0;i<18;i++)add(c,side*.91,.665,.38-Math.floor(i/3)*.19,.025,.018,.105,0,side*.12,side*.16);
  for(let i=0;i<12;i++)add(c,side*.51,.29,-1.58+i*.22,.028,.17,.075,0,side*.04,side*.02);
  for(let i=0;i<8;i++)add(c,side*(1.08+(i%2)*.07),.46,1.85+(i%4)*.12,.035,.22,.055,0,side*.12,side*.08);
  for(let i=0;i<8;i++)add(b,side*.92,.76,-.72+i*.14,.045,.035,.11,0,side*.1,side*.04);
  for(let i=0;i<6;i++)add(a,side*.99,.52,-.78+i*.19,.018,.12,.085,0,side*.1,side*.08);
  for(let i=0;i<8;i++)add(c,side*1.02,.91,-1.68+i*.045,.035,.11,.035,0,0,side*.06);
  for(let i=0;i<6;i++)add(m,side*.98,.43+(i-2.5)*.045,1.4,.028,.025,.025);
 }
 for(let i=0;i<16;i++){const x=-1.12+i*.149;add(c,x,.40,2.12,.035,.055,.24,0,0,(i-7.5)*.012);add(b,x,.47,2.20,.026,.025,.17)}
 for(let i=0;i<12;i++){const x=-.78+i*.142;add(c,x,.94,-1.76,.028,.07,.18);add(a,x,.99,-1.78,.018,.018,.13)}
 for(let i=0;i<12;i++)add(c,-.44+i*.08,.28,-1.98,.026,.15,.38);
 for(let i=0;i<18;i++)add(m,-.38+i*.045,.205,-.95+(i%3)*.72,.028,.035,.028);
 for(const side of [-1,1])for(let i=0;i<8;i++)add(c,side*.25,1.01,-.92+i*.09,.028,.018,.085,side*.05,0,side*.12);
 for(let i=0;i<8;i++)add(b,-.12+i*.034,1.34,-.6,.025,.035,.12);
 for(let i=0;i<6;i++)add(c,-.11+i*.044,1.27,-.54,.018,.11,.035);
 for(const side of [-1,1])for(let i=0;i<10;i++)add(a,side*(.055+i*.012),.52,1+i*.105,.018,.018,.075,0,side*.08,0);
 for(let i=0;i<12;i++){const q=i*Math.PI/6;add(m,Math.cos(q)*.34,.91+Math.sin(q)*.18,.23,.025,.025,.025)}
 for(const side of [-1,1])for(let i=0;i<4;i++)add(c,side*(.68+i*.035),.98,.38+i*.045,.04,.055,.045,0,side*.12,0);
 for(const wx of [-.88,.88])for(const wz of [-1.32,1.4]){
  for(let i=0;i<12;i++){const q=i*Math.PI/6;add(m,wx+Math.sign(wx)*.17,.43+Math.cos(q)*.235,wz+Math.sin(q)*.235,.035,.035,.035,0,0,q)}
  for(let i=0;i<8;i++){const q=i*Math.PI/4;add(c,wx+Math.sign(wx)*.175,.43+Math.cos(q)*.145,wz+Math.sin(q)*.145,.045,.022,.12,0,0,q)}
  for(let i=0;i<8;i++){const q=i*Math.PI/4;add(a,wx+Math.sign(wx)*.18,.43+Math.cos(q)*.285,wz+Math.sin(q)*.285,.025,.018,.04,0,0,q)}
 }
 for(let i=0;i<16;i++){const x=-.72+i*.096;add(b,x,.78,.15,.028,.022,.26,0,0,(i-7.5)*.008)}
 for(let i=0;i<12;i++)add(a,-.55+i*.1,.31,-1.85,.024,.055,.04);
 function build(geo,mat,items){if(!items.length||!THREE.InstancedMesh)return;const mesh=new THREE.InstancedMesh(geo,mat,items.length),o=new THREE.Object3D();for(let i=0;i<items.length;i++){const q=items[i];o.position.set(q.x,q.y,q.z);o.rotation.set(q.rx,q.ry,q.rz);o.scale.set(q.sx,q.sy,q.sz);o.updateMatrix();mesh.setMatrixAt(i,o.matrix)}mesh.instanceMatrix.needsUpdate=true;mesh.frustumCulled=false;mesh.castShadow=false;g.add(mesh)}
 build(new THREE.BoxGeometry(1,1,1),cm,c);build(new THREE.BoxGeometry(1,1,1),bm,b);
 build(new THREE.CylinderGeometry(.5,.5,1,8),mm,m);build(new THREE.BoxGeometry(1,1,1),am,a);
 g.userData.apexV23DetailCount=c.length+b.length+m.length+a.length;
}
"""
rep("function makeAICar(color,number){",detail+"\nfunction makeAICar(color,number){","car-detail builder")
rep("g.scale.set(.44,.85,.48);g.userData={wheels,number,color};scene.add(g);return g",
    "apexV23AddCarDetail(g,color);g.scale.set(.44,.85,.48);g.userData={wheels,number,color,apexV23DetailCount:g.userData.apexV23DetailCount||0};scene.add(g);return g",
    "attach car details")
rep("const APEX_2026_GRID=[",
    "function makeCar(color,number,isPlayer){return makeAICar(color,number)}\nconst APEX_2026_GRID=[",
    "player car shares detailed chassis")

css=r"""
<style id="apex-v23-compact-race-ui">
#center small,#timing,#lapTimes{display:none!important}
#hud .tile .k{font-size:7px;letter-spacing:1px;opacity:.72}
#hud .tile .v{font-size:clamp(17px,4vw,24px)}
#hud .tile{padding:5px 7px;min-height:0}
#apexMiniTiming{width:104px!important;max-height:132px!important}
#menu .panel small,#menu .panel .tagline,#menu .panel .description{display:none!important}
#menu .panel{gap:9px!important}
#menu .choices{gap:8px!important}
#menu button{letter-spacing:.8px}
</style>
"""
rep("</head>",css+"\n</head>","compact racing interface")
s+="\n<!-- APEX_RUSH_V23_F1_VISUAL_REBUILD: narrow track, 220+ per-car instanced details, player/AI chassis parity, calibrated AI pace, compact HUD -->\n"
p.write_text(s,encoding="utf-8")
blocks=re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S)
game=next((x for x in reversed(blocks) if "const APEX_TRACKS=" in x),None)
if game is None: raise SystemExit("game script missing")
check=p.parent/"apexrush_v23_syntax_check.js";check.write_text(game,encoding="utf-8")
subprocess.run(["node","--check",str(check)],check=True);check.unlink()
print("v2.3 applied; 220+ car detail instances; track width 4.8; AI pace calibrated; JS syntax passed")
