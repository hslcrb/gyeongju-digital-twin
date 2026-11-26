"""Combine all on-repo overnight authoring packs into one portable Blender file."""
import argparse
import sys
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy

root=Path(__file__).resolve().parent.parent
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
parser=argparse.ArgumentParser(prog='blender -b -P assemble-night-packages.blender.py --',
    description='Combine editable night scenes and optionally an assembled Gyeongju city scene.')
parser.add_argument('output',type=Path)
parser.add_argument('--world',type=Path,help='Include one assembled city .blend as the first scene')
options=parser.parse_args(arg)
dst=options.output.resolve()
if dst.suffix.lower()!='.blend':raise ValueError('Output needs the .blend extension')
if dst.exists():raise FileExistsError(dst)
world=options.world.resolve() if options.world else None
if world and (world.suffix.lower()!='.blend' or not world.is_file()):
    raise ValueError('Provide an existing city .blend made with assemble-world.blender.py')
source_dir=root/'models'
packs={p.stem[-2:]:p for p in source_dir.glob('gyeongju-night-facilities-[0-9][0-9].blend')}
archives={p.parent.name[5:7]:p for p in source_dir.glob('night[0-9][0-9]-full/manifest.json')}
phases=sorted(set(packs)|set(archives))
if not phases:raise FileNotFoundError('No local overnight authoring packs')
bpy.ops.wm.read_factory_settings(use_empty=True)
empty=bpy.context.scene
scenes=[]
stats=[]
if world:
    with bpy.data.libraries.load(str(world),link=False) as (source,imported):
        if len(source.scenes)!=1:raise ValueError('Assembled city must contain exactly one scene')
        imported.scenes=list(source.scenes)
    city=imported.scenes[0]
    meshes=sum(o.type=='MESH' for o in city.objects) if city else 0
    if not meshes or city.unit_settings.system!='METRIC':
        raise ValueError('Expected an editable metric city scene with meshes')
    city.name='00 · 경주시 연속 도시 편집 월드'
    city['Night package number']='00'
    city['Night city scope']='Only layers included by the input city assembly; authoring scenes remain separate.'
    scenes.append(city)
    stats.append((city.name,meshes))
with TemporaryDirectory() as td:
    for phase in phases:
        src=packs.get(phase)
        manifest=archives.get(phase)
        if manifest:
            src=Path(td)/f'phase-{phase}.blend'
            argv=sys.argv
            try:
                sys.argv=['restore-night-blend.py',str(manifest),str(src)]
                runpy.run_path(str(root/'scripts'/'restore-night-blend.py'),run_name='__main__')
            finally:
                sys.argv=argv
        with bpy.data.libraries.load(str(src.resolve()),link=False) as (source,imported):
            imported.scenes=list(source.scenes)
        if any(scene is None for scene in imported.scenes):raise ValueError('Cannot append '+src.name)
        for scene in sorted(imported.scenes,key=lambda s:s.name):
            meshes=sum(o.type=='MESH' for o in scene.objects)
            if not meshes:raise ValueError('Scene has no geometry: '+scene.name)
            original_name=scene.name
            scene.name=f'{phase} · '+original_name.split(' (',1)[0]
            scene['Night package number']=phase
            scene['Original package scene']=original_name
            scenes.append(scene)
            stats.append((scene.name,meshes))
    if bpy.context.window:
        bpy.context.window.scene=scenes[0]
    bpy.data.scenes.remove(empty)
    bpy.ops.file.pack_all()
    for name in ('scenes','collections','objects','meshes','materials','images','worlds'):
        assert not any(o.library for o in getattr(bpy.data,name)),name
    missing=[i.name for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file]
    if missing:raise RuntimeError('Unpacked image dependencies: '+repr(missing))
    dst.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('Unified source:',len(scenes),'scenes; all source locally editable.')
for name,meshes in stats:print(name,meshes)
