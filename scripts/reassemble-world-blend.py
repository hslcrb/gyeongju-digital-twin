"""Reassemble and verify one indexed canonical Blender world file."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('output',type=Path)
args=parser.parse_args()
directory=root/'models/world-source'
m=json.loads((directory/'manifest.json').read_text())
args.output.parent.mkdir(parents=True,exist_ok=True)
digest=hashlib.sha256()
with NamedTemporaryFile(dir=args.output.parent,delete=False) as out:
    tmp=Path(out.name)
    try:
        written=0
        for i,part in enumerate(m['parts']):
            name=f'gyeongju-world.blend.part-{i:02d}'
            if part['name']!=name:raise ValueError(f'Unexpected order or path: {name}')
            b=(directory/name).read_bytes()
            if len(b)!=part['bytes'] or hashlib.sha256(b).hexdigest()!=part['sha256']:
                raise ValueError(f'Invalid world Blender part: {name}')
            digest.update(b); out.write(b); written+=len(b)
        out.flush()
        if written!=m['bytes'] or digest.hexdigest()!=m['sha256']:
            raise ValueError('World Blender SHA-256 mismatch')
        out.close()
        tmp.replace(args.output)
    finally:
        tmp.unlink(missing_ok=True)
print(args.output)
