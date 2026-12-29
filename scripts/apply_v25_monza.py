#!/usr/bin/env python3
"""Integrate the Monza module into the Android WebView game without replacing existing tracks."""
from pathlib import Path
import os, re, subprocess
root = Path.cwd()
workspace = Path(os.environ.get('GITHUB_WORKSPACE', root))
html = root / "app/src/main/assets/index.html"
module_src = workspace / "circuits/monza_circuit.js"
if not html.is_file() or not module_src.is_file():
    raise SystemExit("Missing Android game index.html or circuits/monza_circuit.js")
s = html.read_text(encoding="utf-8")
module = module_src.read_text(encoding="utf-8")
marker = "APEX_RUSH_MONZA_V25_INTEGRATED"
if marker in s:
    print("Monza v2.5 integration already applied")
    raise SystemExit(0)
scripts = list(re.finditer(r"<script(?:\s[^>]*)?>(.*?)</script>", s, re.S))
game = next((m for m in reversed(scripts) if "const APEX_TRACKS" in m.group(1)), None)
if not game: raise SystemExit("Could not find the game script containing const APEX_TRACKS")
body = game.group(1)
m = re.search(r"\bconst\s+APEX_TRACKS\s*=\s*\[", body)
if not m: raise SystemExit("APEX_TRACKS array declaration not found")
start = m.end() - 1
depth=0; quote=None; escape=False; line_comment=False; block_comment=False; end=None; i=start
while i<len(body):
    c=body[i]; nxt=body[i+1] if i+1<len(body) else ""
    if line_comment:
        if c=="\n": line_comment=False
    elif block_comment:
        if c=="*" and nxt=="/": block_comment=False; i+=1
    elif quote:
        if escape: escape=False
        elif c=="\\": escape=True
        elif c==quote: quote=None
    elif c in ("'",'"',chr(96)): quote=c
    elif c=="/" and nxt=="/": line_comment=True; i+=1
    elif c=="/" and nxt=="*": block_comment=True; i+=1
    elif c=="[": depth+=1
    elif c=="]":
        depth-=1
        if depth==0: end=i; break
    i+=1
if end is None: raise SystemExit("Could not safely parse APEX_TRACKS array")
array_text=body[start:end+1]
first_obj=re.search(r"\{\s*[^{}]*\}",array_text,re.S)
if not first_obj: raise SystemExit("Could not inspect an existing APEX_TRACKS entry")
keys=set(re.findall(r"([A-Za-z_$][\w$]*)\s*:",first_obj.group(0)))
if not {"id","name","length","points"}.issubset(keys):
    raise SystemExit("Existing track schema differs; refusing unsafe Monza integration")
injected="\n/* "+marker+" */\n"+module+"\n"
body=body[:m.start()]+injected+body[m.start():]
m2=re.search(r"\bconst\s+APEX_TRACKS\s*=\s*\[",body)
start2=m2.end()-1
depth=0; quote=None; escape=False; line_comment=False; block_comment=False; end2=None; i=start2
while i<len(body):
    c=body[i]; nxt=body[i+1] if i+1<len(body) else ""
    if line_comment:
        if c=="\n": line_comment=False
    elif block_comment:
        if c=="*" and nxt=="/": block_comment=False; i+=1
    elif quote:
        if escape: escape=False
        elif c=="\\": escape=True
        elif c==quote: quote=None
    elif c in ("'",'"',chr(96)): quote=c
    elif c=="/" and nxt=="/": line_comment=True; i+=1
    elif c=="/" and nxt=="*": block_comment=True; i+=1
    elif c=="[": depth+=1
    elif c=="]":
        depth-=1
        if depth==0: end2=i; break
    i+=1
if end2 is None: raise SystemExit("Could not reparse track catalogue")
register="\n;\nif (window.ApexRushMonza) { window.ApexRushMonza.register(APEX_TRACKS); }\n"
body=body[:end2+1]+register+body[end2+1:]
whole=s[game.start():game.end()]
new_whole=whole.replace(game.group(1),body,1)
s=s[:game.start()]+new_whole+s[game.end():]
html.write_text(s,encoding="utf-8")
scripts=list(re.finditer(r"<script(?:\s[^>]*)?>(.*?)</script>",s,re.S))
game2=next((x.group(1) for x in reversed(scripts) if marker in x.group(1)),None)
if not game2: raise SystemExit("Integrated game script not found after write")
check=root/"app/src/main/assets/.monza_v25_syntax_check.js"
check.write_text(game2,encoding="utf-8")
try: subprocess.run(["node","--check",str(check)],check=True)
finally: check.unlink(missing_ok=True)
if "window.ApexRushMonza.register(APEX_TRACKS)" not in game2: raise SystemExit("Monza registration call missing")
print("Monza v2.5 integrated into APEX_TRACKS; existing entries retained; JavaScript syntax passed")
