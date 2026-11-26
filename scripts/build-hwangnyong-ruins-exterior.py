"""Build an editable interpretation of two visible Hwangnyongsa ruin surfaces."""
import argparse, importlib.util,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector

stem='hwangnyong-ruins-exterior'
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--terrain',required=True,type=Path);p.add_argument('--ground-script',required=True,type=Path)
p.add_argument('--out',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
d=json.loads((Path(__file__).resolve().parents[1]/'data'/f'{stem}.json').read_text());a.out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=importlib.util.spec_from_file_location('base',a.ground_script);b=importlib.util.module_from_spec(s);s.loader.exec_module(b)
surface=b.from_asset(a.terrain,lambda n:'DSM' in n)
def terrain(x,y):
 hit=surface.ray_cast((x,y,1500),(0,0,-1),2000)[0]
 if hit is None:raise ValueError(f'Unmapped ground at {x:.3f}, {y:.3f}')
 return hit.z
def world(lon,lat):return ((lon-129.211)*111194.926644559*math.cos(math.radians(35.832)),(lat-35.832)*111194.926644559)
X,Y=world(*d['focusLonLat']);Z=terrain(X,Y)
root=bpy.data.objects.new('hwangnyong-ruins-focus',None);bpy.context.collection.objects.link(root);root.location=(X*.001,Y*.001,Z*.001)
root['scope']='visible surface only, not reconstruction';root['osm_site']='477218487'
spec={'turf':(.183,.224,.077),'dried_turf':(.217,.238,.084),'shadow_turf':(.154,.183,.064),'olive_turf':(.175,.21,.075),'bare_top':(.253,.235,.137),'worn_turf':(.206,.225,.099),'banks':(.169,.198,.063),'granite':(.34,.329,.287),'dark_granite':(.236,.238,.219),'pale_granite':(.46,.440,.359),'lichen_granite':(.291,.315,.229)}
MAT={}
for n,col in spec.items():
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.93
 MAT[n]=m
rnd=random.Random(11986)
def mesh(name,v,f,materials,idx,group):
 me=bpy.data.meshes.new(name);me.from_pydata([((x-X)*.001,(y-Y)*.001,(z-Z)*.001) for x,y,z in v],[],f);me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root
 for n in materials:me.materials.append(MAT[n])
 for poly,i in zip(me.polygons,idx):poly.material_index=i
 o['public_surface_group']=group;return o
def grid(name,center,W,H,step,profile,names,choose,angle):
 v=[];f=[];mi=[];nx=math.ceil(W/step);ny=math.ceil(H/step);c=math.cos(angle);s=math.sin(angle)
 for j in range(ny+1):
  q=(j/ny-.5)*H
  for i in range(nx+1):
   p=(i/nx-.5)*W
   u=p+rnd.uniform(-.17,.17) if 0<i<nx else p
   t=q+rnd.uniform(-.17,.17) if 0<j<ny else q
   x=center[0]+u*c-t*s;y=center[1]+u*s+t*c
   v.append((x,y,terrain(x,y)+profile(u,t)))
 for j in range(ny):
  for i in range(nx):
   b=j*(nx+1)+i;t=b+nx+1
   f.extend(((b,b+1,t),(t,b+1,t+1)))
   q=(i+.5)/nx*W-W*.5;r=(j+.5)/ny*H-H*.5
   v0=choose(q,r);mi.extend((v0,v0))
 return mesh(name,v,f,names,mi,'visible grades')
def rock(v,f,mi,x,y,z,w,h,high,angle):
 n=len(v);angles=[math.pi*2*i/8 for i in range(8)];s=math.sin(angle);c=math.cos(angle);j=[rnd.uniform(.82,1.13) for _ in angles]
 for lev in range(3):
  for i,b in enumerate(angles):
   p=math.cos(b)*w/2*j[i]*(.80 if lev==2 else 1);q=math.sin(b)*h/2*j[i]*(.82 if lev==2 else 1)
   v.append((x+p*c-q*s,y+p*s+q*c,z+(0.01,high*.61,high)[lev]+rnd.uniform(-.018,.018)))
 for l in range(2):
  for i in range(8):
   j=(i+1)%8;f.append((n+l*8+i,n+l*8+j,n+(l+1)*8+j,n+(l+1)*8+i));mi.append(rnd.choices(range(4),[55,22,12,11])[0])
 f.append(tuple(n+16+i for i in range(8)));mi.append(rnd.choices(range(4),[50,9,31,10])[0])
angle=math.radians(d['axisDegreesCounterClockwise'])
cx,cy=world(*d['focusLonLat'])
metrics=[]
# Normal project terrain retained underneath; local relief patches follow it.
grass=['turf','dried_turf','shadow_turf','olive_turf','worn_turf']
for sect in d['visibleGroups']:
 name=sect['id'];xy=world(*sect['lonLat']);w,h=sect['widthM'],sect['lengthM'];rise=sect['visualModelRiseM'];shoulder=sect['shoulderM']
 def shape(p,q):
  e=min(w/2-abs(p),h/2-abs(q));t=max(0,min(1,e/shoulder))
  return -.081+rise*t*t*(3-2*t)+.10*min(1,max(0,e/.9))
 def grade(p,q):
  e=min(w/2-abs(p),h/2-abs(q))
  dry=math.sin(p*.29+math.cos(q*.19))+math.cos(q*.38+p*.14)
  if e < shoulder: return 3 if dry<.17 else 0
  if dry>.82:return 5 if dry>1.45 else 4
  return 1 if dry>.18 else 0 if dry>-.75 else 3
 # Single continuous graded mesh avoids a detached platform top and seams.
 patch=shape
 turfmesh=grid(f'{name}-ground-and-worn-top',xy,w,h,1.13,shape,grass+['bare_top'],grade,angle)
 for face in turfmesh.data.polygons:face.use_smooth=True
 cs,si=math.cos(angle),math.sin(angle);v=[];f=[];m=[]
 def stone(p,q,w0,h0,z0):
  x=xy[0]+p*cs-q*si;y=xy[1]+p*si+q*cs
  rock(v,f,m,x,y,terrain(x,y)+patch(p,q)-.02,w0,h0,z0,rnd.uniform(-2.4,2.4))
 for row in sect['schematicStoneRows']:
  q,start,end,n=row
  for i in range(n):
   p=start+(end-start)*i/max(1,n-1);j1=rnd.uniform(-.43,.43);j2=rnd.uniform(-.36,.36)
   stone(p+j1,q+j2,rnd.uniform(.69,1.33),rnd.uniform(.57,1.28),rnd.uniform(.18,.36))
 if name=='pagoda-site':stone(.25,-.4,2.35,1.86,.68)
 mesh(f'{name}-visible-irregular-basestones',v,f,['granite','dark_granite','pale_granite','lichen_granite'],m,'stone positions schematic')
 # Irregular discontinuous visible edge streaks, not a continuous ancient wall.
 v=[];f=[];m=[]
 for edge,lo,hi in sect['stoneEdgeFractions']:
  for i in range(max(2,round((hi-lo)*(w if edge in 'NS' else h)/.94))):
   t=lo+(hi-lo)*(i+.4)/max(2,round((hi-lo)*(w if edge in 'NS' else h)/.94))
   p,q=((t-.5)*(w-1), (1 if edge=='N' else -1)*(h/2-1.6)) if edge in 'NS' else ((1 if edge=='E' else -1)*(w/2-1.6),(t-.5)*(h-1))
   x=xy[0]+p*cs-q*si;y=xy[1]+p*si+q*cs
   rock(v,f,m,x,y,terrain(x,y)+shape(p,q)-.02,rnd.uniform(.47,.9),rnd.uniform(.4,.74),rnd.uniform(.14,.31),angle)
 mesh(f'{name}-discontinuous-edge-stones',v,f,['granite','dark_granite','pale_granite','lichen_granite'],m,'visible fragments only')
 metrics.append({'id':name,'xy':xy,'visualBaseM':terrain(*xy),'surfaceCenterM':terrain(*xy)+patch(0,0),'widthM':w,'lengthM':h,'visualRiseM':rise})
# Narrow patches only; no continuous route or buried structure.
for i,item in enumerate(d['lawnPatches']):
 xy=world(*item['lonLat']);w,h=item['widthLengthM']
 def patch(p,q):return -.046+.113*max(0,min(1,(w*.5-abs(p))*.26,(h*.5-abs(q))*.26))
 def pick(p,q):return rnd.choices(range(5),[35,5,9,47,4])[0]
 grid(f'public-lawn-surface-{i+1}',xy,w,h,2,patch,grass,pick,angle)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((a.out/(stem+'.blend')).resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((a.out/(stem+'.glb')).resolve()),export_extras=True)
(a.out/(stem+'-metrics.json')).write_text(json.dumps({'focusNode':root.name,'centerXYM':[X,Y],'visualBaseM': Z,'visibleGroups':metrics,'meshCount':len(root.children)},indent=2)+'\n')
