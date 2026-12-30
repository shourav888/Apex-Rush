#!/usr/bin/env python3
from pathlib import Path
import sys
files=list(Path(".").rglob("index.html"))
if not files: raise SystemExit("index.html missing")
p=max(files,key=lambda x:x.stat().st_size); s=p.read_text(encoding="utf-8")
if "APEX_RUSH_V28_TRUE_LOFTED_CAR_REBUILD" in s: raise SystemExit("v2.8 already applied")
if "APEX_RUSH_V27_MONOPOSTO_STYLE_REBUILD" not in s: raise SystemExit("v2.7 marker missing")
needle="const apxV27Mat=(c,r=.82,m=0)=>"
cleanup="""
// v2.8: filter legacy box scenery before replacement venue meshes are added.
scene.traverse(o=>{
 if(!o.isMesh||!o.geometry||o.geometry.type!=='BoxGeometry')return;
 const q=o.geometry.parameters||{},sx=(o.scale?.x||1)*(q.width||1),sy=(o.scale?.y||1)*(q.height||1),sz=(o.scale?.z||1)*(q.depth||1);
 const thin=sy<.12&&sx<2.5&&sz<2.5;
 if(!thin&&(sy>.38||sx>2.8||sz>2.8)&&o.parent)o.parent.remove(o);
});
"""
if needle not in s: raise SystemExit("v2.7 insertion point missing")
s=s.replace(needle,cleanup+"\n"+needle,1)
start=s.find("function makeCar(color,number,isPlayer=false)")
if start<0: raise SystemExit("makeCar missing")
brace=s.find("{",start); depth=0; quote=None; esc=False; end=None
for i in range(brace,len(s)):
 c=s[i]
 if quote:
  if esc: esc=False
  elif c=="\\": esc=True
  elif c==quote: quote=None
  continue
 if c in ("'",'"',chr(96)): quote=c
 elif c=="{": depth+=1
 elif c=="}":
  depth-=1
  if depth==0: end=i+1; break
if end is None: raise SystemExit("unbalanced makeCar")
fn=r'''function makeCar(color,number,isPlayer=false){
 const g=new THREE.Group(),wheels=[];
 const body=new THREE.MeshStandardMaterial({color,metalness:.42,roughness:.34});
 const dark=new THREE.MeshStandardMaterial({color:0x111820,metalness:.55,roughness:.42});
 const carbon=new THREE.MeshStandardMaterial({color:0x171d25,metalness:.48,roughness:.5});
 const rim=new THREE.MeshStandardMaterial({color:0xb8c2cc,metalness:.82,roughness:.24});
 const glassMat=new THREE.MeshStandardMaterial({color:0x91b8ca,metalness:.18,roughness:.16,transparent:true,opacity:.62});
 const accent=new THREE.MeshStandardMaterial({color:isPlayer?0xffffff:0xe9edf3,metalness:.25,roughness:.38});
 function loft(stations,material,radial=18,offsetX=0){
  const v=[],ix=[];
  for(const [z,w,cy,h] of stations)for(let k=0;k<radial;k++){const a=k/radial*Math.PI*2;v.push(offsetX+Math.cos(a)*w,cy+Math.sin(a)*h,z)}
  for(let r=0;r<stations.length-1;r++)for(let k=0;k<radial;k++){const a=r*radial+k,b=r*radial+(k+1)%radial,c=(r+1)*radial+k,d=(r+1)*radial+(k+1)%radial;ix.push(a,b,c,b,d,c)}
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(v,3));geo.setIndex(ix);geo.computeVertexNormals();
  const m=new THREE.Mesh(geo,material);m.material.side=THREE.DoubleSide;g.add(m);return m;
 }
 function planform(span,z,chord,y,material){
  const sh=new THREE.Shape();sh.moveTo(-span/2,z+chord*.12);sh.quadraticCurveTo(-span*.34,z-chord*.15,-span*.18,z-chord*.22);sh.lineTo(span*.18,z-chord*.22);sh.quadraticCurveTo(span*.34,z-chord*.15,span/2,z+chord*.12);sh.lineTo(span/2,z+chord*.42);sh.quadraticCurveTo(0,z+chord*.30,-span/2,z+chord*.42);sh.closePath();
  const m=new THREE.Mesh(new THREE.ShapeGeometry(sh,10),material);m.rotation.x=Math.PI/2;m.position.y=y;g.add(m);return m;
 }
 function link(a,b,r=.025,material=carbon){const A=new THREE.Vector3(...a),B=new THREE.Vector3(...b),d=B.clone().sub(A),m=new THREE.Mesh(new THREE.CylinderGeometry(r*.7,r,d.length(),7),material);m.position.copy(A.add(B).multiplyScalar(.5));m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());g.add(m)}
 // Monocoque and nose are one smooth lofted body, not stacked cuboids.
 loft([[2.72,.035,.48,.035],[2.35,.12,.49,.08],[1.72,.25,.52,.13],[1.05,.43,.57,.19],[.35,.54,.62,.25],[-.55,.58,.66,.28],[-1.25,.48,.65,.25],[-1.9,.30,.58,.17],[-2.12,.12,.54,.09]],body,20);
 loft([[1.25,.16,.77,.08],[.72,.28,.88,.22],[.08,.31,.91,.24],[-.62,.25,.86,.22],[-1.28,.15,.78,.13]],body,18);
 for(const side of [-1,1]){
  loft([[1,.06,.48,.06],[.68,.17,.54,.16],[.2,.27,.57,.20],[-.55,.28,.56,.19],[-1.05,.20,.51,.13],[-1.35,.06,.47,.06]],body,14,side*.48);
  loft([[.75,.055,.32,.035],[.25,.10,.31,.04],[-.85,.10,.30,.04],[-1.35,.04,.30,.025]],carbon,10,side*.5);
 }
 planform(2.55,2.12,.58,.34,carbon);planform(2.32,2.02,.22,.43,dark);
 planform(2.35,-1.72,.58,.56,carbon);planform(2.12,-1.60,.22,.68,dark);
 for(const side of [-1,1]){
  const ep=new THREE.Shape();ep.moveTo(0,0);ep.lineTo(.48,0);ep.lineTo(.40,.62);ep.lineTo(.08,.72);ep.closePath();
  const em=new THREE.Mesh(new THREE.ShapeGeometry(ep,5),carbon);em.position.set(side*1.12,.34,1.92);em.rotation.y=side*Math.PI/2;g.add(em);
  for(const z of [-1.28,1.34]){link([side*.42,.63,z],[side*.91,.43,z+.16]);link([side*.42,.55,z+.12],[side*.91,.43,z-.13],.022,dark)}
  const mirror=new THREE.Mesh(new THREE.SphereGeometry(.095,10,8),body);mirror.scale.set(1,.55,.8);mirror.position.set(side*.72,1,.35);g.add(mirror);
 }
 for(const x of [-.91,.91])for(const z of [-1.28,1.38]){
  const w=new THREE.Mesh(new THREE.CylinderGeometry(.43,.43,.30,24),rubber);w.rotation.z=Math.PI/2;w.position.set(x,.43,z);g.add(w);wheels.push(w);
  for(const [rad,material] of [[.205,rim],[.145,dark]]){const h=new THREE.Mesh(new THREE.CylinderGeometry(rad,rad,.315,18),material);h.rotation.z=Math.PI/2;h.position.copy(w.position);g.add(h)}
 }
 const cockpit=new THREE.Mesh(new THREE.SphereGeometry(.40,20,14),glassMat);cockpit.scale.set(.78,.47,1.12);cockpit.position.set(0,1.02,.28);g.add(cockpit);
 const helmet=new THREE.Mesh(new THREE.SphereGeometry(.22,18,14),new THREE.MeshStandardMaterial({color:isPlayer?0xf4f4ee:0xd9e0e7,metalness:.25,roughness:.24}));helmet.scale.set(1,.92,1.1);helmet.position.set(0,1.27,.10);g.add(helmet);
 const visor=new THREE.Mesh(new THREE.SphereGeometry(.225,18,10,0,Math.PI*2,0,Math.PI*.42),glassMat);visor.scale.set(1,.52,1.08);visor.position.set(0,1.30,.19);g.add(visor);
 const halo=new THREE.Mesh(new THREE.TorusGeometry(.47,.045,9,28,Math.PI),rim);halo.rotation.z=Math.PI;halo.position.set(0,1.17,.24);g.add(halo);link([0,.96,.43],[0,1.19,.57],.045,rim);
 const intake=new THREE.Mesh(new THREE.TorusGeometry(.17,.045,8,18),carbon);intake.rotation.x=Math.PI/2;intake.position.set(0,1.39,-.53);g.add(intake);
 const finShape=new THREE.Shape();finShape.moveTo(0,0);finShape.lineTo(0,.55);finShape.quadraticCurveTo(.22,.42,.16,0);finShape.closePath();const fin=new THREE.Mesh(new THREE.ShapeGeometry(finShape),body);fin.position.set(-.025,.88,-1.13);fin.rotation.y=Math.PI/2;g.add(fin);
 const light=new THREE.Mesh(new THREE.SphereGeometry(.075,10,8),new THREE.MeshStandardMaterial({color:0xff1428,emissive:0xe60020,emissiveIntensity:.8}));light.position.set(0,.60,-1.98);g.add(light);
 const stripe=new THREE.Mesh(new THREE.SphereGeometry(1,14,8),accent);stripe.scale.set(.055,.018,1.02);stripe.position.set(0,.80,.45);g.add(stripe);
 const c=document.createElement('canvas');c.width=128;c.height=128;const x=c.getContext('2d');x.fillStyle='#101820';x.fillRect(8,8,112,112);x.fillStyle='#fff';x.font='900 78px Arial';x.textAlign='center';x.textBaseline='middle';x.fillText(String(number),64,66);
 const tex=new THREE.CanvasTexture(c),plate=new THREE.Mesh(new THREE.PlaneGeometry(.42,.42),new THREE.MeshBasicMaterial({map:tex,transparent:true,side:THREE.DoubleSide}));plate.position.set(0,1.17,-.48);plate.rotation.x=-.18;g.add(plate);
 g.userData={wheels,number,color};g.scale.set(.44,.85,.48);g.traverse(o=>{if(o.isMesh){o.castShadow=false;o.receiveShadow=true}});scene.add(g);return g;
}'''
s=s[:start]+fn+s[end:]
css=r"""
<style id="apex-v28-ui-correction">
#menu>.panel{display:grid!important;grid-template-columns:minmax(0,1.08fr) minmax(250px,.92fr)!important;column-gap:clamp(16px,3vw,30px)!important;align-content:center!important}
#menu .logo,#menu .sub,#menu #start,#menu .note{grid-column:1/-1!important}
#menu #modes{grid-column:1!important;grid-template-columns:1fr!important}
#menu #apexOpenGP,#menu #trackSelect,#menu #laps{grid-column:2!important}
#menu #laps{grid-template-columns:1fr!important}
#menu .pick{transition:background .15s,border-color .15s,transform .15s!important}
#menu .pick:active,#menu button:active{transform:scale(.985)!important}
#hud .tile{backdrop-filter:none!important}
#apexMiniTiming{max-height:112px!important}
#bottom .control,#bottom .pedal{touch-action:none!important;user-select:none!important;-webkit-user-select:none!important}
@media(max-width:560px){#menu>.panel{display:block!important;width:min(96vw,520px)!important;padding:17px!important;max-height:96dvh!important}#menu #modes{grid-template-columns:repeat(2,minmax(0,1fr))!important}#menu #laps{grid-template-columns:repeat(2,minmax(0,1fr))!important}#menu #start{width:100%!important;min-height:56px!important}}
</style>
"""
s=s.replace("</head>",css+"\n</head>",1) if "</head>" in s else s.replace("</body>",css+"\n</body>",1)
s += "\n<!-- APEX_RUSH_V28_TRUE_LOFTED_CAR_REBUILD: runtime makeCar replaced; legacy block scenery filtered; mobile menu hierarchy corrected -->\n"
p.write_text(s,encoding="utf-8")
print("v2.8 applied:",p,"bytes",p.stat().st_size)
