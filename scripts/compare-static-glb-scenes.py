"""Verify original GLB bytes and screenshot pixels from the paired browser run."""
import argparse
from pathlib import Path
from PIL import Image, ImageChops
p=argparse.ArgumentParser()
p.add_argument('--baseline',default=Path('out/baseline'),type=Path)
p.add_argument('--optimized',default=Path('out/optimized'),type=Path)
p.add_argument('--shots',default=Path('out/evidence'),type=Path)
args=p.parse_args()
def models(d):
    return {p.relative_to(d):p for p in d.rglob('*.glb')}
base,opt=models(args.baseline),models(args.optimized)
assert base.keys()==opt.keys() and base
assert all(p.read_bytes()==opt[n].read_bytes() for n,p in base.items())
print(len(base), 'GLB byte-identical;',sum(p.stat().st_size for p in base.values()),'bytes')
for name in ('overview','토함산','첨성대'):
    a=Image.open(args.shots/('baseline-'+name+'.png')).convert('RGB')
    b=Image.open(args.shots/('optimized-'+name+'.png')).convert('RGB')
    assert a.size==b.size
    delta=ImageChops.difference(a,b)
    count=sum(any(rgb) for rgb in delta.getdata())
    print(name, a.size, 'changed pixels:',count, flush=True)
    assert count==0
