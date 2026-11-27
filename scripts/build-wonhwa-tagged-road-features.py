"""Physically drape explicitly tagged zebra stripes and a public path bollard."""
from argparse import ArgumentParser
import json,sys
from math import cos,sin,pi
from pathlib import Path
import bpy
p=ArgumentParser(description=__doc__)
p.add_argument('fit',type=Path)
p.add_argument('out',type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
a.out.mkdir(parents=True,exist_ok=True)
d=json.loads(a.fit.read_text())
lo,hi=d['model']['offsetM']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
c=bpy.data.collections.new('Verified tagging · 원화로 횡단보도와 보행로 볼라드')
scene.collection.children.link(c)
def mat(n,rgb,rough,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*rgb,1)
 node=m.node_tree.nodes.get('Principled BSDF')
 node.inputs['Base Color'].default_value=m.diffuse_color;node.inputs['Roughness'].default_value=rough;node.inputs['Metallic'].default_value=metal
 return m
white=mat('Ivory white road paint',(.81,.825,.783),.84)
body=mat('Neutral dark pedestrian bollard',(.088,.102,.107),.67,.38)
ring=mat('Muted reflective amber rendering',(.78,.469,.080),.47,.28)
foot=mat('Bollard collar',(.195,.196,.179),.78,.21)
root=bpy.data.objects.new('TaggedRoadFeatures_RoadAnchor',None);c.objects.link(root)
root['authoritative_road_sha256']=d['provenance']['roadSHA256']
root['source_snapshot_sha256']=d['provenance']['publicSnapshotSHA256']
root['visual_only']=True
root['recorded_osm_way_count']=len(d['crossings'])
def mesh(n,vs,fs,m,parent=root):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update()
 if me.validate(verbose=False):raise ValueError(f'{n} invalid topology')
 o=bpy.data.objects.new(n,me);c.objects.link(o);o.parent=parent;me.materials.append(m);return o
for f in d['crossings']:
 verts=[];faces=[]
 nr,nc=f['gridShape'];N=nr*nc
 for strip in f['strips']:
  V=[r['xyz'] for r in strip];s=len(verts)
  verts.extend((X*.001,Y*.001,(Z+h)*.001) for h in (lo,hi) for X,Y,Z in V)
  ax=(V[nc][0]-V[0][0],V[nc][1]-V[0][1]);bx=(V[1][0]-V[0][0],V[1][1]-V[0][1])
  ccw=ax[0]*bx[1]-ax[1]*bx[0]>0
  def F(q,normal):
   if ccw!=normal:q=q[::-1]
   faces.append(tuple(s+i for i in q))
  for i in range(nr-1):
   for j in range(nc-1):
    J=i*nc+j
    Q=(J,J+nc,J+nc+1,J+1)
    F(Q,False);F(tuple(i+N for i in Q),True)
  bounds=[*range(nc-1,-1,-1),*(i*nc for i in range(1,nr)),
          *((nr-1)*nc+i for i in range(1,nc)),*(i*nc+nc-1 for i in range(nr-2,0,-1))]
  for u,v in zip(bounds,bounds[1:]+bounds[:1]):F((u,v,v+N,u+N),True)
 o=mesh('Tagged_Zebra_'+str(f['id']),verts,faces,white)
 o['osm_way']=str(f['id']);o['crossing_markings']='zebra';o['stripe_count']=len(f['strips'])
 o['width_and_pitch']='visual estimate, not measured paint'
assert len(d['bollards'])<=3
def circular(n,anchor,dimensions,m,segments=16):
 X,Y,Z=anchor
 V=[((X+R*cos(2*pi*i/segments))*.001,(Y+R*sin(2*pi*i/segments))*.001,(Z+H)*.001)
   for R,H in dimensions for i in range(segments)]
 k=len(dimensions)
 F=[tuple(reversed(range(segments))),tuple((k-1)*segments+i for i in range(segments))]
 for j in range(k-1):
  F.extend((j*segments+i,j*segments+(i+1)%segments,(j+1)*segments+(i+1)%segments,(j+1)*segments+i) for i in range(segments))
 return mesh(n,V,F,m)
for q in d['bollards']:
 n=str(q['id']);anchor=q['xyz']
 a0=circular('Tagged_Bollard_'+n+'_Post',anchor,[(.09,-.035),(.09,.68),(.084,.735),(.057,.770)],body)
 a0['osm_node']=n;a0['kind']='fixed bollard';a0['model_dimensions_only']=True
 circular('Tagged_Bollard_'+n+'_Collar',anchor,[(.13,-.025),(.13,.028),(.102,.044)],foot)
 circular('Tagged_Bollard_'+n+'_Reflector',anchor,[(.0905,.53),(.0905,.604)],ring)
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(a.out/'tagged-road-features.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(a.out/'tagged-road-features-raw.glb'),export_extras=True)
