"""Make the five-scene direct Blender download, keeping the full source separate."""
import sys
from pathlib import Path
import bpy
dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
# Alternate autumn is retained unchanged in the two-volume full authoring archive.
for o in list(bpy.data.objects):
    if o.type=='MESH' and (o.name.startswith('Autumn_') or o.name.startswith('PreviewOnly_')):
        bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for s in bpy.data.scenes:
    if '보문정' in s.name:s.name='05 보문정 봄 편집 원본 (가을은 전체 보관본)' 
    s['Archive companions']='Full source, including the alternate autumn foliage, is restored from models/night06-full/manifest.json.'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=False)
print([(s.name,sum(o.type=='MESH' for o in s.objects)) for s in bpy.data.scenes])
