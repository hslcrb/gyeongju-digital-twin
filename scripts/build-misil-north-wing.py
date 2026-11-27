"""Extend Misil's photo-visible courtyard wing, not the hidden exterior or interior."""
import sys, math
from pathlib import Path
import bpy
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
root=bpy.data.objects['misil-cafe-frontage-focus']
assert root.get('osm_host_way')=='1480372764' and not any(o.name.startswith('MisilNorth_') for o in root.children)
assert abs(root.location.z*1000-78.69287109375)<.005
O=Vector((-163.9915742866,689.8088469321,78.69287109375))
U=Vector((.995827257,.091258301,0));V=Vector((-.091258301,.995827257,0))
def vec(x,y,z):return (O+U*x+V*y+Vector((0,0,z)))*.001-root.location
def material(name,rgba,roughness):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgba,1);m.use_nodes=True
 n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*rgba,1);n.inputs['Roughness'].default_value=roughness;return m
cs={'charcoal':((.065,.075,.082),.79),'gray':((.086,.095,.106),.78),'wood':((.102,.049,.025),.79),'woodedge':((.182,.093,.050),.73),'glass':((.066,.096,.092),.33),'golds':((.297,.203,.092),.67),'eaves':((.073,.041,.028),.85),'floor':((.227,.215,.199),.88)}
mats={k:material('MISIL NORTH | '+k,*vals) for k,vals in cs.items()}
class Mesh:
 def __init__(self):self.v=[];self.f=[];self.k=[]
 def emitface(self,points,k):
  i=len(self.v);p=list(points);self.v.extend(vec(*q) for q in p);self.f.append(tuple(range(i,i+len(p))));self.k.append(k)
 def block(self,x0,x1,y0,y1,z0,z1,k):
  p=[(a,b,c) for c in (z0,z1) for b in (y0,y1) for a in (x0,x1)]
  for ids in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(2,6,7,3),(0,4,6,2)):self.emitface([p[i] for i in ids],k)
 def export(self,name,**meta):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f);mesh.update()
  ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);ob.parent=root
  keys=list(dict.fromkeys(self.k))
  for k in keys: ob.data.materials.append(mats[k])
  for p,k in zip(mesh.polygons,self.k):p.material_index=keys.index(k)
  for k,v in meta.items():ob[k]=v
  return ob
# Right-hand wing in the published courtyard photo: timber skin and opaque glazing, no interior.
p=Mesh();g=Mesh();f=Mesh()
a,b=.43,6.87
# Approximate widths, not a surveyed count of doors. Existing proxy behind remains unchanged.
for i,x in enumerate([a,1.24,2.64,4.00,5.35,b]):
 p.block(x-.059,x+.059,-.76,-.535,.17,3.16,'wood')
 p.block(x-.091,x+.091,-.773,-.523,.16,.261,'woodedge')
p.block(a,b,-.728,-.519,2.76,2.956,'wood')
p.block(a,b,-.755,-.545,.236,.433,'wood')
for i,(left,right) in enumerate([(a,1.24),(1.24,2.64),(2.64,4),(4,5.35),(5.35,b)]):
 for r in (0,.5,1):
  x=left+.10+(right-left-.2)*r
  p.block(x-.024,x+.024,-.738,-.678,.43,2.57,'woodedge' if i<2 else 'golds')
 # Recessed opaque panels stand still well in front of the ordinary city wall.
 g.block(left+.10,right-.10,-.695,-.681,.43,2.56,'glass')
 p.block(left+.1,right-.1,-.743,-.681,1.04,1.079,'woodedge')
 p.block(left+.1,right-.1,-.737,-.681,2.53,2.588,'woodedge')
 p.block(left+.12,right-.12,-.72,-.545,2.61,2.723,'woodedge')
f.block(a-.05,b+.05,-.92,-.44,.018,.205,'floor')
p.export('MisilNorth_Visible_Frame',approximate_bays=True)
g.export('MisilNorth_Opaque_Glazing',no_interiors=True)
f.export('MisilNorth_Low_Threshold',courtyard_paving_not_added=True)
# Photo reveals only south-facing roof and eave; shallow channels taper into ridge.
shell=Mesh();ends=Mesh();front=-.985;far=2.58;ncol=60;nrow=22
def roof(s,t):
 x=(a-.12)+(b-a+.24)*s
 y=front+(far-front)*t
 z=3.22+1.19*t+.13*t*t+.105*abs(2*s-1)**12*(1-.24*t)
 # Coved pans and low horizontal course joints, based on the original south slope.
 z+=.058*math.cos(s*math.pi*20)**8
 z+=.027*(1-(t*11)%1)*math.sin(math.pi*s)**.15 if t<1 else 0
 return (x,y,z)
for j in range(nrow):
 for i in range(ncol):
  x,y=i/ncol,j/nrow;X,Y=(i+1)/ncol,(j+1)/nrow
  shell.emitface([roof(x,y),roof(X,y),roof(X,Y),roof(x,Y)], 'gray' if (i//3*19+j//2*13)%19==0 else 'charcoal')
for i in range(30):
 x,y,z=roof(i/29,0)
 ends.block(x-.030,x+.030,y-.021,y+.39,z-.148,z-.083,'woodedge')
ends.block(a-.10,b+.10,front+.032,front+.14,3.094,3.165,'eaves')
# A continuous low ridge cap follows the modeled edge, not detached bars.
for k in range(0,ncol,2):
 x0,y0,z0=roof(k/ncol,1);x1,y1,z1=roof((k+2)/ncol,1)
 ends.emitface([(x0,y0-.102,z0-.045),(x1,y1-.102,z1-.045),(x1,y1-.038,z1+.042),(x0,y0-.038,z0+.042)],'charcoal')
 ends.emitface([(x0,y0-.038,z0+.042),(x1,y1-.038,z1+.042),(x1,y1+.034,z1-.026),(x0,y0+.034,z0-.026)],'charcoal')
shell.export('MisilNorth_Courtyard_Roof_Slope',photo_side_only=True)
ends.export('MisilNorth_Exposed_Eaves',photo_side_only=True)
root['north_extension_scope']='Documented courtyard-facing north wing exterior only; behind, furniture and access excluded; no source faces removed'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((out/'misil-cafe-frontage.blend').resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/'misil.raw.glb').resolve()),export_extras=True)
