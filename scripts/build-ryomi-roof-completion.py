"""Append a conservative charcoal roof shell to the existing Ryomi Blender source."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]); out.mkdir(parents=True,exist_ok=True)
root=bpy.data.objects['ryomi-hanok-front-focus']
assert not any(o.name.startswith("Ryomi_Inferred_") for o in root.children), "Use the immutable pre-completion Blender source."
base=bpy.data.objects['Ryomi_Visible_Front_Roof_Shell']
# Existing mesh local axes already carry the original ENU rotation.
bpy.context.view_layer.update()
coords=[root.matrix_world.inverted() @ (base.matrix_world@v.co) for v in base.data.vertices]
low,high=min(v.z for v in coords),max(v.z for v in coords)
assert .003<low<.0033 and .0052<high<.00545,(low,high)
# Same authored front edge and ridge positions; both hip creases share them exactly.
u=Vector((.98609908,-.16615837,0))
v=Vector((.16615837,.98609908,0))
mats=[bpy.data.materials.get(x) for x in ('tile0','tile1','tile2','tile3','tile4','tile5','tileSeam')]
assert all(mats), list(bpy.data.materials.keys())
def point(x,y,z):
 return (u*x+v*y+Vector((0,0,z)))*.001
def front(s,t):
 return s*(7.89-2.57*t),-.855+3.999*t,3.145+1.915*t+.115*t*t+.164*abs(s)**6*(1-.33*t)
def rear(s,t):
 x,_,z=front(s,t)
 return x,6.38+(3.144-6.38)*t,z-.07*(1-t)
def hip(side,s,t):
 a=front(side,t);b=rear(side,t)
 # The two hip sides are deliberately smooth, not invented architectural detail.
 return a[0]+side*.08*math.sin(math.pi*s)*(1-t),a[1]*(1-s)+b[1]*s,a[2]*(1-s)+b[2]*s+.04*math.sin(math.pi*s)*(1-t)
def sheet(name, func, n, q, reverse=False, tip=False):
 vertices=[];faces=[];codes=[]
 for j in range(q+(not tip)):
  for i in range(n+1): vertices.append(point(*func(i/n,j/q)))
 if tip: vertices.append(point(*func(0,1)))
 for j in range(q):
  for i in range(n):
   a=j*(n+1)+i; b=a+n+1; f=(a,a+1,len(vertices)-1) if tip and j==q-1 else (a,a+1,b+1,b)
   faces.append(tuple(reversed(f)) if reverse else f)
   codes.append(3 if (i*19+j*13)%29==0 else (1 if (i*19+j*13)%11==0 else 0))
 me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],faces);me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.parent=root
 for mat in mats: me.materials.append(mat)
 for p,c in zip(me.polygons,codes):
  p.material_index=c
  p.use_smooth=True
 ob['evidence']='OSM way 1481128754 + Esri World Imagery z19 roof silhouette; roof pitch, tile modulation inferred from authored south slope'
 return ob
def rearskin(s,t):
 x,y,z=rear(s*2-1,t)
 # Low amplitude continuous roof channels; zero on each common boundary.
 return x,y,z+.038*(math.sin(s*math.pi*36)**2)*math.sin(math.pi*t)
sheet('Ryomi_Inferred_North_Roof',rearskin,96,12,True)
sheet('Ryomi_Inferred_West_Hip',lambda s,t:hip(-1,s,t),24,12,True,True)
sheet('Ryomi_Inferred_East_Hip',lambda s,t:hip(1,s,t),24,12,tip=True)
root['completion_scope']='Rear and lateral roof surfaces only; rear and side wall openings unverified. Existing context proxy not removed.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((out/'ryomi-hanok-front.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'ryomi.raw.glb').resolve()),export_extras=True)
