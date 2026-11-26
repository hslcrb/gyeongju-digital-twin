"""Append one verified authoring pack to an existing single-file Gyeongju master."""
import argparse
import re
import sys
from pathlib import Path
import bpy

parser=argparse.ArgumentParser()
parser.add_argument('master',type=Path)
parser.add_argument('phase',type=Path)
parser.add_argument('output',type=Path)
a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
master,pack,output=(p.resolve() for p in (a.master,a.phase,a.output))
if any(p.suffix.lower()!='.blend' for p in (master,pack,output)):
    raise ValueError('Expected three .blend files')
if output.exists():
    raise FileExistsError(output)
p=re.fullmatch(r'gyeongju-night-facilities-(\d{2})',pack.stem)
if p is None or p[1]=='00':
    raise ValueError('Use a named on-repo authoring pack')
phase=p[1]
bpy.ops.wm.open_mainfile(filepath=str(master))
before=len(bpy.data.scenes)
phase_labels={s.name.split(' · ',1)[0] for s in bpy.data.scenes if re.match(r'^\d{2} · ',s.name)}
required={f'{i:02}' for i in range(1,int(phase))}
if phase_labels-{'00'}!=required:
    raise ValueError('Master needs all earlier phases and no later or duplicated phase')
active=bpy.context.scene
with bpy.data.libraries.load(str(pack),link=False) as (source,imported):
    if not source.scenes:
        raise ValueError('The phase pack has no scenes')
    imported.scenes=list(source.scenes)
for s in imported.scenes:
    if s is None or not any(o.type=='MESH' for o in s.objects):
        raise ValueError('Empty or unreadable authoring scene')
    original=s.name
    s.name=f'{phase} · '+original.split(' (',1)[0]
    s['Original package scene']=original
    s['Night package number']=phase
if bpy.context.window:
    bpy.context.window.scene=active
bpy.ops.file.pack_all()
for kind in ('scenes','collections','objects','meshes','materials','images','worlds'):
    if any(d.library for d in getattr(bpy.data,kind)):raise ValueError('Linked data: '+kind)
if any(i.source=='FILE' and i.filepath and not i.packed_file for i in bpy.data.images):
    raise ValueError('External image remains')
assert len(bpy.data.scenes)==before+len(imported.scenes)
output.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
print('Appended',phase,len(imported.scenes),'scenes to',before,'existing scenes.')
