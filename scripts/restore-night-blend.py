"""Reassemble checked GitHub parts into a single Blender file without overwriting an existing file."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path

cli=argparse.ArgumentParser()
cli.add_argument('manifest',type=Path)
cli.add_argument('output',type=Path,nargs='?')
args=cli.parse_args()
m=json.loads(args.manifest.read_text(encoding='utf-8'))
base=args.manifest.resolve().parent
def basename(name):
    if name in ('.','..') or Path(name).name!=name or not name:
        raise ValueError('Expected a basename, got '+name)
    return name
destination=(args.output or Path('out')/basename(m['output'])).resolve()
destination.parent.mkdir(parents=True,exist_ok=True)
if destination.exists():
    raise FileExistsError(destination)
digest=hashlib.sha256()
size=0
with tempfile.NamedTemporaryFile(mode='w+b',dir=destination.parent) as tmp:
    for part in m['parts']:
        p=base/basename(part['file'])
        with p.open('rb') as f:
            sub=hashlib.sha256()
            n=0
            while contents:=f.read(1<<20):
                tmp.write(contents);digest.update(contents);sub.update(contents)
                n+=len(contents);size+=len(contents)
        if n!=part['size'] or sub.hexdigest()!=part['sha256']:
            raise ValueError(f'Part check failed: {p.name}')
    if size!=m['size'] or digest.hexdigest()!=m['sha256']:
        raise ValueError('Combined file check failed')
    # Publish only verified data, with exclusive creation.
    tmp.seek(0)
    with destination.open('xb') as stream:
        while contents:=tmp.read(1<<20):
            stream.write(contents)
print(destination)
