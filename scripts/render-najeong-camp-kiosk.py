import bpy,sys
from pathlib import Path
s=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]);s.cycles.samples=32
s.render.resolution_x=1280;s.render.resolution_y=850
for n in ('facade','corner'):
 s.camera=bpy.data.objects[n]
 s.render.filepath=str(out/f'najeong-camp-info-{n}.jpg')
 bpy.ops.render.render(write_still=True)
