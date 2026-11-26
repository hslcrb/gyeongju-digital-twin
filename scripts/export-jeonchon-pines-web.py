from pathlib import Path
import bpy,sys
st,out=map(Path,sys.argv[sys.argv.index('--')+1:][:2])
bpy.ops.wm.open_mainfile(filepath=str(st.resolve()))
for ob in bpy.context.scene.objects:
 if not (ob.type=='MESH' and ob.name.endswith('_Needles')):continue
 old=ob.data;vs=old.vertices;ca=old.color_attributes['ShorePineTint'].data
 assert len(vs)%4==0
 # Every branch, seat, crown centre and axial cluster stays. Select one in three individual
 # ribbons within each tuft; render source retains all needles. Retain stems untouched.
 count=13 if '_Canopy_' in ob.name else 11
 v=[];f=[];c=[]
 for i in range(len(vs)//4):
  # Exact same native ribbon tips and centers; only a restrained broadening of each side.
  if (i%count+(i//count)%3)%3!=0:continue
  a=i*4;u=[vs[a+n].co.copy() for n in range(4)];m=(u[1]+u[3])*.5
  u[1]=m+(u[1]-m)*1.46;u[3]=m+(u[3]-m)*1.46
  off=len(v);v.extend(u);f.extend([(off,off+1,off+2),(off,off+2,off+3)]);c.extend(q for k in range(4) for q in ca[a+k].color); 
 mesh=bpy.data.meshes.new(old.name+'_single_web_detail');mesh.from_pydata(v,[],f);mesh.update()
 col=mesh.color_attributes.new(name='ShorePineTint',type='FLOAT_COLOR',domain='POINT');col.data.foreach_set('color',c)
 mesh.materials.append(old.materials[0]);ob.data=mesh
bpy.ops.export_scene.gltf(filepath=str(out.resolve()),export_format='GLB',export_cameras=False,export_lights=False,export_extras=True,export_vertex_color='MATERIAL')
