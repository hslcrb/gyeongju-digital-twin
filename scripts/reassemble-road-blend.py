"""Restore the checked-in Blender binary parts; refuse a bad checksum."""
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

root=Path(__file__).resolve().parent.parent
output=Path(sys.argv[1]) if len(sys.argv)>1 else root/'out/road-detail.blend'
parts=root/'models/road-detail-source'
expected='9941874110fe104da33265067aa07cc06d7ecddffe02c050c8bd214fd0484e5c'
output.parent.mkdir(parents=True,exist_ok=True)
digest=sha256()
with NamedTemporaryFile(dir=output.parent,delete=False) as result:
    temporary=Path(result.name)
    try:
        for i in range(6):
            data=(parts/f'road-detail.blend.part-{i:02d}').read_bytes()
            digest.update(data)
            result.write(data)
        result.flush()
        if digest.hexdigest()!=expected:
            raise ValueError('Road Blender SHA-256 mismatch')
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
print(output)
