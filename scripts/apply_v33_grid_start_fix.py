from pathlib import Path
p=next(iter(Path(".").rglob("index.html")),None)
if p is None: raise SystemExit("index.html missing")
s=p.read_text(encoding="utf-8")
old="cars.push({mesh:c,isPlayer,progress:t,completed:0,lane,speed:0,skill:.82+(i%5)*.035,team:i%11})"
new="cars.push({mesh:c,isPlayer,progress:t,completed:isPlayer?0:(t>.9?-1:0),lane,speed:0,skill:.82+(i%5)*.035,team:i%11})"
if s.count(old)!=1: raise SystemExit("grid start anchor mismatch")
p.write_text(s.replace(old,new,1),encoding="utf-8")
print("v3.3 grid start/lap offset fixed")
