"""Deterministically generate the common Blender / browser weather style catalogue."""
import json
import random
from pathlib import Path

root=Path(__file__).resolve().parent.parent
families={
    "clear":     dict(alt=(16,55),cloud=(.03,.20),haze=(.04,.19),warm=(.0,.11),photo="clear"),
    "scattered": dict(alt=(12,53),cloud=(.30,.66),haze=(.08,.24),warm=(.0,.16),photo="scattered"),
    "overcast":  dict(alt=(10,50),cloud=(.74,.99),haze=(.21,.45),warm=(.0,.10),photo="overcast"),
    "fog":       dict(alt=(5,34),cloud=(.40,.94),haze=(.67,.93),warm=(.0,.23),photo="overcast"),
    "rain":      dict(alt=(9,44),cloud=(.83,1.0),haze=(.39,.66),warm=(.0,.11),photo="overcast"),
    "snow":      dict(alt=(7,33),cloud=(.77,.99),haze=(.42,.72),warm=(.0,.10),photo="overcast"),
    "golden":    dict(alt=(-5.8,8),cloud=(.13,.61),haze=(.16,.36),warm=(.62,1.0),photo="scattered"),
    "night":     dict(alt=(-37,-12),cloud=(.02,.81),haze=(.06,.37),warm=(.0,.11),photo="night"),
}
rows={}
def pick(lo,hi,r,i):
    return round(lo+(hi-lo)*((i+r.random())/12),4)
for key,f in families.items():
    variants=[]
    rng=random.Random("gyeongju-skies-v1-"+key)
    for i in range(12):
        v={k:pick(*p,rng,i) for k,p in f.items() if isinstance(p,tuple)}
        v.update(id=f"{key}-{i+1:02}", bearing=round(rng.random(),4),photo=f["photo"])
        variants.append(v)
    rows[key]=variants
(root/"src/gyeongju-sky-presets.json").write_text(json.dumps(rows,ensure_ascii=False,separators=(",",":"))+"\n")
