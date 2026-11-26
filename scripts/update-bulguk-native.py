"""Apply the audited 9 m shading seam to the real editable source, preserving the scene."""
import bpy,gzip,json,math,sys,hashlib,struct
from mathutils import Vector,Matrix,kdtree
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
source,footprints,decoded,out,report=map(Path,args)
bpy.ops.wm.open_mainfile(filepath=str(source.resolve()))
scene=bpy.context.scene;D=json.loads(decoded.read_text());site=json.loads(footprints.read_text());rect=D['rect']
old,new=D['old'],D['new']
assert old['sourceIDs']==new['sourceIDs'] and old['vertices']==new['vertices']
obj=bpy.data.objects['Terrain_Bulguksa_apron'];g=obj.data
assert len(g.vertices)==len(old['vertices'])==36839 and not g.has_custom_normals
a=math.radians(site['rotationDeg']);cx,cy=site['anchor'];base=scene['display_z_anchor_m'];T=Matrix.Rotation(a,3,'Z')
nmat=obj.matrix_world.to_3x3().inverted_safe()
Color=g.color_attributes['GroundedColor'];assert Color.domain=='POINT' and Color.data_type=='FLOAT_COLOR'
def update_digest(h,m):
 h.update(bytes(m.name,'utf8')+b'\0')
 h.update(struct.pack('<III',len(m.vertices),len(m.polygons),len(m.materials)))
 for v in m.vertices:h.update(struct.pack('<fff',*v.co))
 for p in m.polygons:
  h.update(struct.pack('<II',len(p.vertices),p.material_index))
  h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 for q in m.materials:h.update((q.name+'\0').encode())
def identity():
 h=hashlib.sha256()
 for q in sorted(scene.objects,key=lambda q:q.name):
  h.update((q.name+'\0'+(q.parent.name if q.parent else '')+'\0').encode());h.update(struct.pack('<16f',*[x for row in q.matrix_world for x in row]))
 for m in sorted({x.data for x in scene.objects if x.type=='MESH'},key=lambda m:m.name):update_digest(h,m)
 return h.hexdigest()
def xyz(p):
 q=T@(obj.matrix_world@p)
 return ((q.x+cx)/1000,(q.z+base)/1000,-(q.y+cy)/1000)
def blenderWorldNormal(q):return Vector((q[0],-q[2],q[1]))
K=kdtree.KDTree(len(old['vertices']))
for j,(x,y,z) in enumerate(old['vertices']):K.insert(Vector((x*1000,z*1000,0)),j)
K.balance()
digest=identity(); oldColors=[tuple(c.color) for c in Color.data]
V=[];changed=0;used=set();maxPlanar=0
for v in g.vertices:
 x,y,z=xyz(v.co);_,k,d=K.find(Vector((x*1000,z*1000,0)))
 assert k not in used;used.add(k)
 maxPlanar=max(d,maxPlanar)
 assert d<.023,(v.index,k,d)
 dep=min(x-rect[0],rect[2]-x,z-rect[1],rect[3]-z)*1000
 if dep>=9:
  V.append((0,0,0));continue # Blender zero means original calculated smooth normal
 p=Color.data[v.index].color
 wanted=[max(0,min(1,p[j]+new['color'][k][j]-old['color'][k][j])) for j in range(3)]
 Color.data[v.index].color=(*wanted,p[3])
 vNew=nmat@(T.inverted()@blenderWorldNormal(new['norm'][k]));vNew.normalize()
 V.append(vNew[:]);changed+=1
g.normals_split_custom_set_from_vertices(V)
assert maxPlanar<.023 and len(used)==36839
assert changed==5888
assert identity()==digest
for i in range(len(V)):
 if V[i]==(0,0,0):assert tuple(Color.data[i].color)==oldColors[i]
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
logs={'nativeEditTarget':obj.name,'nativeSceneObjectsPreserved':len(scene.objects),'nativeGeometryAndSceneTransformSHA256':digest,'nativeChangedVertices':changed,'meshGeometryAndTopologyUnchanged':True,'nonBandColorsExactlyUnchanged':True,'unmodifiedNativeVerticesAutoNormalsPreserved':True,'normalInput':g.has_custom_normals,'authoringToPackedXYMaxDisagreementM':maxPlanar}
report.write_text(json.dumps(logs,ensure_ascii=False,indent=2)+'\n');print(logs)
