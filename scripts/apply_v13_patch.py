# Apex Rush v1.3: replace the oval with 24 real F1 circuit centreline layouts.
if "APEX_RUSH_V13_TRACKS" not in s:
 import json
 track_file=Path(__file__).with_name("f1_tracks_data.json")
 if not track_file.exists():
  raise SystemExit("Missing scripts/f1_tracks_data.json")
 tracks=json.loads(track_file.read_text(encoding="utf-8"))["tracks"]
 track_js="const APEX_TRACKS="+json.dumps(tracks,separators=(",",":"))+";\n"
 track_js += r'''const APEX_TRACK_KEY=(location.hash||'').replace('#','')||'it-1922';
const APEX_TRACK=APEX_TRACKS.find(t=>t.id===APEX_TRACK_KEY)||APEX_TRACKS.find(t=>t.id==='it-1922')||APEX_TRACKS[0];
const APEX_TRACK_CURVE=new THREE.CatmullRomCurve3(APEX_TRACK.points.map(p=>new THREE.Vector3(p[0],0,p[1])),true,'centripetal',.5);
APEX_TRACK_CURVE.arcLengthDivisions=2400;APEX_TRACK_CURVE.updateArcLengths();
'''
 old=''' <div class="section">RACE DISTANCE</div><div class="choices" id="laps">'''
 new=''' <div class="section">SELECT GRAND PRIX CIRCUIT</div><select id="trackSelect" class="pick" style="width:100%;margin:0 0 12px;padding:12px;background:#111c2a;color:#fff;border:1px solid #536174;border-radius:9px;font-weight:800"></select>
 <div class="section">RACE DISTANCE</div><div class="choices" id="laps">'''
 if s.count(old)!=1: raise SystemExit("v1.3 menu insertion point mismatch")
 s=s.replace(old,new,1)
 marker="const mat=(c,r=.7,m=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m});\n"
 if s.count(marker)!=1: raise SystemExit("v1.3 material insertion point mismatch")
 s=s.replace(marker,marker+track_js,1)
 start=s.index('const R=78, trackW=15, N=320;')
 end=s.index('for(let i=0;i<64;i++){const t=i/64;',start)
 replacement=r'''const R=78, trackW=15, N=480;
function roadPoint(t,offset=0){const tt=((t%1)+1)%1;const p=APEX_TRACK_CURVE.getPointAt(tt);const tangent=APEX_TRACK_CURVE.getTangentAt(tt).normalize();const normal=new THREE.Vector3(tangent.z,0,-tangent.x);return p.addScaledVector(normal,offset)}
// A continuous asphalt ribbon follows the selected real circuit centreline.
function ring(inner,outer,y,material){const verts=[],uvs=[],inds=[];for(let i=0;i<=N;i++){const t=i/N;for(const off of [inner-R,outer-R]){const p=roadPoint(t,off);verts.push(p.x,y,p.z);uvs.push(t*32,(off+R)/trackW)}}for(let i=0;i<N;i++){const k=i*2;inds.push(k,k+1,k+2,k+1,k+3,k+2)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uvs,2));g.setIndex(inds);g.computeVertexNormals();const mesh=new THREE.Mesh(g,material);mesh.receiveShadow=true;scene.add(mesh);return mesh}
ring(R-trackW/2,R+trackW/2,.015,asphalt);ring(R-trackW/2-2,R-trackW/2,.03,kerbWhite);ring(R+trackW/2,R+trackW/2+2,.03,kerbRed);
'''
 s=s[:start]+replacement+s[end:]
 old="const startP=roadPoint(0,0);for(let i=0;i<10;i++){const sq=new THREE.Mesh(new THREE.BoxGeometry(1.2,.04,1.5),i%2?rubber:white);sq.position.set(R+trackW/2-1,.08,-7+i*1.5);scene.add(sq)}"
 new="const startP=roadPoint(0,0),startTan=APEX_TRACK_CURVE.getTangentAt(0).normalize(),startNormal=new THREE.Vector3(startTan.z,0,-startTan.x),startYaw=Math.atan2(startTan.x,startTan.z);for(let i=0;i<12;i++){const sq=new THREE.Mesh(new THREE.BoxGeometry(trackW/12,.04,1.1),i%2?rubber:white);const q=startP.clone().addScaledVector(startNormal,-trackW/2+(i+.5)*trackW/12);sq.position.set(q.x,.08,q.z);sq.rotation.y=startYaw;scene.add(sq)}"
 if s.count(old)!=1: raise SystemExit("v1.3 start line mismatch")
 s=s.replace(old,new,1)
 tangent="Math.atan2(roadPoint(t+.001,0).x-roadPoint(t,0).x,roadPoint(t+.001,0).z-roadPoint(t,0).z)"
 s=s.replace("box.rotation.y=-t*Math.PI*2;","box.rotation.y="+tangent+";")
 s=s.replace("board.rotation.y=-t*Math.PI*2;","board.rotation.y="+tangent+";")
 s=s.replace("g.rotation.y=-t;","g.rotation.y="+tangent+";")
 s=s.replace("seat.rotation.y=-t;","seat.rotation.y="+tangent+";")
 s=s.replace("van.rotation.y=-t*Math.PI*2;","van.rotation.y="+tangent+";")
 s=s.replace("mark.rotation.y=-i/80*Math.PI*2;","mark.rotation.y=Math.atan2(roadPoint(i/80+.001,0).x-roadPoint(i/80,0).x,roadPoint(i/80+.001,0).z-roadPoint(i/80,0).z);")
 s=s.replace("board.rotation.y=-.94*Math.PI*2;","board.rotation.y=Math.atan2(roadPoint(.941,0).x-roadPoint(.94,0).x,roadPoint(.941,0).z-roadPoint(.94,0).z);")
 a=s.index('// Pit lane building')
 b=s.index('// Particle pool for brake sparks',a)
 pit=r'''// Pit lane, paddock and start gantry aligned to the chosen circuit's start/finish straight.
const pitLine=mat(0xf3f0e8),pitYellow=mat(0xffd22d),pitDark=mat(0x202a35);
const pitCentre=startP.clone().addScaledVector(startNormal,-(trackW/2+12)).addScaledVector(startTan,15),pitYaw=startYaw;
const pitRoad=box(scene,7,.025,52,asphalt,pitCentre.x,.045,pitCentre.z);pitRoad.rotation.y=pitYaw;
const pitBuildingPos=pitCentre.clone().addScaledVector(startTan,-35);
const pit=box(scene,13,5,44,mat(0xb9c3cc),pitBuildingPos.x,2.5,pitBuildingPos.z);pit.rotation.y=pitYaw;
const pitRoof=box(scene,14,.65,45,roofMat,pitBuildingPos.x,5.3,pitBuildingPos.z);pitRoof.rotation.y=pitYaw;
for(let i=0;i<11;i++){const q=pitCentre.clone().addScaledVector(startTan,-19+i*3.8);box(scene,3,.2,1.2,mat(teams[i]),q.x,4.7,q.z)}
for(let i=0;i<16;i++){const q=pitCentre.clone().addScaledVector(startTan,-23+i*2.8);const stripe=box(scene,.22,.035,5,pitLine,q.x,.07,q.z);stripe.rotation.y=pitYaw}
for(let i=0;i<11;i++){const q=pitCentre.clone().addScaledVector(startTan,-19+i*3.8);box(scene,3.1,.06,5,pitYellow,q.x,.08,q.z);box(scene,.18,.12,5,pitDark,q.x-1.5*startTan.z,.13,q.z+1.5*startTan.x)}
const gantryPos=startP.clone().addScaledVector(startTan,-4);const gantry=box(scene,trackW+7,.55,.65,pitDark,gantryPos.x,8,gantryPos.z);gantry.rotation.y=pitYaw;
for(let i=0;i<5;i++){const q=startP.clone().addScaledVector(startNormal,-10+i*5);box(scene,.8,.65,.8,pitDark,q.x,7.5,q.z);const lamp=new THREE.Mesh(new THREE.SphereGeometry(.22,10,8),new THREE.MeshStandardMaterial({color:0x240b0b,emissive:0xff172b,emissiveIntensity:.3}));lamp.position.set(q.x,7.5,q.z);scene.add(lamp)}
for(let row=0;row<5;row++){const q=startP.clone().addScaledVector(startNormal,trackW/2+19+row*1.1).addScaledVector(startTan,3);const seat=box(scene,28,.22,.6,mat(row%2?0x53677c:0x697c90),q.x,1.1+row*.7,q.z);seat.rotation.y=pitYaw}
const apron=new THREE.Mesh(new THREE.PlaneGeometry(58,24),mat(0x747d85));apron.rotation.x=-Math.PI/2;apron.rotation.y=pitYaw;apron.position.copy(pitCentre);apron.position.y=.005;scene.add(apron);
'''
 s=s[:a]+pit+s[b:]
 s=s.replace("camera.position.set(0,15,125);camera.lookAt(0,0,0);","const initialCam=roadPoint(0,-5);camera.position.set(initialCam.x+startNormal.x*18,18,initialCam.z+startNormal.z*18);camera.lookAt(startP.x,0,startP.z);")
 selector=r'''const trackSelect=$('trackSelect');if(trackSelect){trackSelect.innerHTML=APEX_TRACKS.map(t=>'<option value="'+t.id+'">'+t.location+' · '+(t.length/1000).toFixed(3)+' km</option>').join('');trackSelect.value=APEX_TRACK.id;trackSelect.onchange=()=>{location.hash=trackSelect.value;location.reload()};}
'''
 needle="document.querySelectorAll('[data-laps]').forEach(b=>b.onclick=()=>{laps=+b.dataset.laps;document.querySelectorAll('#laps .pick').forEach(x=>x.classList.toggle('selected',x===b))});"
 if s.count(needle)!=1: raise SystemExit("v1.3 selector event insertion point mismatch")
 s=s.replace(needle,needle+"\n"+selector,1)
 s=s.replace("NEXT-GEN MOBILE MOTORSPORT · ANDROID BUILD 1.0","2026 WORLD SERIES · "+'" + APEX_TRACK.location.toUpperCase() + "')
 s += "\n<!-- APEX_RUSH_V13_TRACKS: 24 real F1 centreline layouts, asphalt ribbon, kerbs, pit lane and start line -->\n"
 p.write_text(s,encoding="utf-8")
 print("Applied Apex Rush v1.3 real F1 circuit system")
