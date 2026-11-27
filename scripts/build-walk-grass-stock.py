"""One Blender grass tuft mesh, with matching compact web geometry (no textures)."""
import bpy,json,math,random,sys
from pathlib import Path
base=Path(sys.argv[sys.argv.index('--')+1])
bpy.ops.wm.read_factory_settings(use_empty=True);rng=random.Random(17309)
P=[];I=[];C=[]
N=9
for index in range(N):
 a=index*math.tau/N+rng.uniform(-.37,.37);fx,fy=math.cos(a), math.sin(a)
 # Mostly upright narrow blades, lean split into younger broad and older thin ones.
 h=rng.uniform(.10,.24);lean=rng.uniform(.043,.132);w=rng.uniform(.009,.021)
 x,y=rng.uniform(-.024,.024),rng.uniform(-.024,.024)
 tint=rng.uniform(.86,1.17);old=index%5==0;start=len(P)
 for row,t in enumerate((0.,.32,.64,.84,1.)):
  span=w*(.61+.88*t if t<.60 else max(0.,1.55*(1-t)))
  for side in ([-1,0,1] if row<4 else [0]):
   q=span*side
   cx=x+fx*(lean*t*t)+fy*q
   cy=y+fy*(lean*t*t)-fx*q
   cz=h*(t-.20*t*t)+(1-abs(side))*span*.62 if row<4 else .80*h
   P.append((cx,cy,cz))
   if old:
    c=(.07+.19*t,.091+.109*t,.019+.018*t)
   else:
    c=(.037+.048*t,.091+.175*t,.015+.028*t)
   C.append(tuple(v*tint*(.90+.10*(1-abs(side))) for v in c))
 for row in range(3):
  l=start+row*3
  for side in range(2):
   j=l+side;I.extend([j,j+1,j+3,j+1,j+4,j+3])
 l=start+9
 I.extend([l,l+1,l+3,l+1,l+2,l+3])
m=bpy.data.meshes.new('WalkGrass_VertexColoredRibbonTuft')
m.from_pydata(P,[],[I[k:k+3] for k in range(0,len(I),3)]);m.update()
col=m.color_attributes.new(name='BladeAgeColor',type='FLOAT_COLOR',domain='POINT')
for entry,c in zip(col.data,C):entry.color=(*c,1.)
for p in m.polygons:p.use_smooth=True
o=bpy.data.objects.new('WalkGrass_LiveTuft',m);bpy.context.collection.objects.link(o)
m0=bpy.data.materials.new('Grass · no image, muted blades');m0.use_nodes=True
nt=m0.node_tree;vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name=col.name
nt.links.new(vc.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
nt.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.86;m.materials.append(m0)
o['purpose']='One authored stock tuft; runtime replicates it with a single GPU instance batch'
bpy.ops.wm.save_as_mainfile(filepath=str(base/'models/walk-grass-stock.blend'),compress=True)
# Match glTF/Three Y-up: world X, vertical Blender Z, negative Blender Y.
# Read actual Blender points so offline and web sources cannot get out of sync.
V=[out for v in m.vertices for out in (v.co.x,v.co.z,-v.co.y)]
A=[out for v in col.data for out in v.color[:3]]
(base/'src/walk-grass-stock.json').write_text(json.dumps(dict(p=list(map(lambda x:round(x,7),V)),i=I,c=list(map(lambda x:round(x,5),A))),separators=(',',':'))+'\n')
