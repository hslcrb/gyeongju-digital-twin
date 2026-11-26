"""Re-open both Blender files and check original scene geometry plus untouched shading samples."""
import bpy,json,sys,hashlib,struct,math
from mathutils import Vector
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];old,native,source=map(Path,a[:3]);site=json.loads(source.read_text());rect=[10792,4522,11026,4746]
rad=math.radians(site['rotationDeg']);c,s=math.cos(rad),math.sin(rad);cx,cy=site['anchor']
def data(path):
 bpy.ops.wm.open_mainfile(filepath=str(path.resolve()));scene=bpy.context.scene
 h=hashlib.sha256();o=bpy.data.objects['Terrain_Bulguksa_apron'];m=o.data
 protected=set()
 for v in m.vertices:
  x,y,_=v.co;X=c*x-s*y+cx;Z=-(s*x+c*y+cy)
  if min(X-rect[0],rect[2]-X,Z-rect[1],rect[3]-Z)>=9:protected.add(v.index)
 for g in sorted(scene.objects,key=lambda g:g.name):
  h.update((g.name+'\0'+(g.parent.name if g.parent else '')+'\0').encode());h.update(struct.pack('<16f',*[x for k in g.matrix_world for x in k]))
 for mesh in sorted({q.data for q in scene.objects if q.type=='MESH'},key=lambda q:q.name):
  h.update((mesh.name+'\0').encode());h.update(struct.pack('<III',len(mesh.vertices),len(mesh.polygons),len(mesh.materials)))
  vertices=[0.]* (len(mesh.vertices)*3);mesh.vertices.foreach_get('co',vertices);h.update(struct.pack('<'+'f'*len(vertices),*vertices))
  for p in mesh.polygons:
   h.update(struct.pack('<II',len(p.vertices),p.material_index));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
  for p in mesh.materials:h.update((p.name+'\0').encode())
  if mesh!=m:
   for a in sorted(mesh.color_attributes,key=lambda a:a.name):
    h.update((a.name+'\0'+a.domain+'\0'+a.data_type+'\0').encode())
    data=[0.]*(len(a.data)*4);a.data.foreach_get('color',data);h.update(struct.pack('<'+'f'*len(data),*data))
 n=m.corner_normals
 C=m.color_attributes['GroundedColor']
 return dict(hash=h.hexdigest(),objs=len(scene.objects),custom=m.has_custom_normals,protected=protected,
             colors=[tuple(v.color) for v in C.data],normals=[tuple(n[l.index].vector) for l in m.loops if l.vertex_index in protected])
A,B=data(old),data(native)
assert A['hash']==B['hash'] and A['objs']==B['objs']==647 and A['protected']==B['protected']
E=len(A['colors'])-len(A['protected'])
assert E==5888 and B['custom'] and not A['custom']
assert all(A['colors'][i]==B['colors'][i] for i in A['protected'])
dV=max(math.dist(v,w) for v,w in zip(A['normals'],B['normals']));assert dV<1.e-5,dV
print(json.dumps({'originalAndReopenedSceneSHA':A['hash'],'sameObjectCount':A['objs'],'affectedGroundVertices':E,'strictlyUnchangedOutsideColorVertices':len(A['protected']),'outsideCornerNormalsCompared':len(A['normals']),'nativeMaximumUnchangedOutsideNormalVectorError':dV,'otherMeshColorAttributesIdentical':True}))
