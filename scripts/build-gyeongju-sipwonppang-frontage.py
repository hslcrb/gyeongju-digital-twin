"""Photo-referenced, road-safe exterior of the Poseok-ro 1083 shop, built entirely from meshes."""
import argparse,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector,Matrix
from mathutils.noise import noise

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--font',type=Path,required=True)
parser.add_argument('--out',type=Path,required=True)
a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
a.out.mkdir(parents=True,exist_ok=True)
spec=json.loads((Path(__file__).resolve().parents[1]/'data/gyeongju-sipwonppang-frontage.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
root=bpy.data.objects.new(spec['replacementNode'],None)
bpy.context.collection.objects.link(root)
E,N,H=spec['originENHMetres']
root.matrix_world=Matrix.Translation(Vector((E,N,H))/1000)@Matrix.Rotation(math.radians(spec['localYawDeg']),4,'Z')@Matrix.Scale(.001,4)
root['address']=spec['address']
root['paired_legacy']=spec['legacyNode']
root['placement_confidence']='reference-matched approximate street bay; not surveyed'
root['scope']='exterior only; no source photos, logo images, original currency art or identifiable people'
root['front_axis']='local -Y; east / Poseok-ro side'
root['reference_date']='2026-07-22'
palette={
 'oak0':(.29,.129,.051),'oak1':(.43,.226,.091),'oak2':(.50,.29,.128),'grain':(.235,.103,.040),'darkoak':(.16,.094,.052),
 'mustard':(.65,.425,.062),'tape':(.85,.64,.16),'yellow':(.86,.59,.088),'yellow-dark':(.44,.276,.045),
 'finish':(.18,.165,.132),'coal':(.033,.037,.037),'case':(.018,.021,.023),'trim':(.084,.087,.077),
 'nickel':(.41,.41,.365),'wall':(.42,.382,.29),'glass':(.11,.137,.14),'slate':(.07,.082,.087),
 'white':(.84,.855,.82),'paper':(.645,.645,.572),'ink':(.12,.119,.104),'coin':(.62,.382,.105),
 'gold':(.77,.58,.18),'rubber':(.041,.046,.036),'lamp':(.94,.69,.185),
}
materials={}
for name,c in palette.items():
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1)
 b.inputs['Roughness'].default_value=.39 if name in ('nickel','glass','white') else .79
 if name in ('nickel','trim','case'):b.inputs['Metallic'].default_value=.34
 if name=='lamp':
  b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=1.18
 materials[name]=m

class Batch:
 def __init__(self):self.v=[];self.f=[];self.mat=[]
 def push(self,vs,fs,m):
  i=len(self.v);self.v.extend(vs)
  for f in fs:self.f.append(tuple(i+k for k in f));self.mat.append(m)
 def box(self,x0,x1,y0,y1,z0,z1,m):
  if min(x1-x0,y1-y0,z1-z0)<.0001:raise ValueError((x0,x1,y0,y1,z0,z1))
  v=[(x,y,z)for y in (y0,y1)for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))]
  self.push(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)
 def prism(self,x0,x1,profile,m):
  c=len(profile);v=[(x,y,z)for x in (x0,x1)for y,z in profile]
  f=[tuple(reversed(range(c))),tuple(range(c,c*2))]+[(i,(i+1)%c,(i+1)%c+c,i+c)for i in range(c)]
  self.push(v,f,m)
 def round(self,x,y,z,r,d,m,n=44,side=False):
  default=lambda i,h:(x+r*math.cos(i*math.tau/n),y+h,z+r*math.sin(i*math.tau/n))
  vertical=lambda i,h:(x+h,y+r*math.cos(i*math.tau/n),z+r*math.sin(i*math.tau/n))
  fn=vertical if side else default
  v=[fn(i,h)for h in (0,d)for i in range(n)]
  f=[tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(i,i+n,(i+1)%n+n,(i+1)%n)for i in range(n)]
  self.push(v,f,m)
 def obj(self,name,**extras):
  assert self.f
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f);mesh.update()
  o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.parent=root
  slots=list(dict.fromkeys(self.mat))
  for m in slots:mesh.materials.append(materials[m])
  for p,m in zip(mesh.polygons,self.mat):p.material_index=slots.index(m)
  for k,v in extras.items():o[k]=v
  return o

# The 2026 photo shows one low flat-roof bay. Keep a closed wall behind the shallow
# service screen; no guess at a kitchen or building interior. The narrow side
# lane and neighboring walls are left to their own city geometry.
width=spec['facadeWidthMetres']; depth=spec['bodyDepthMetres']; W=width/2
base=Batch()
base.box(-W,W,-.08,depth,-.17,.15,'finish')
base.box(-W,-W+.15,.0,depth,.12,2.83,'wall')
base.box(W-.17,W,.0,depth,.12,2.88,'wall')
base.box(-W,W,depth-.12,depth,.12,2.88,'wall')
base.box(-W+.11,W-.11,.36,.51,.13,2.92,'coal')
base.prism(-W-.025,W+.025,[(-.115,3.05),(depth+.05,2.85),(depth+.05,2.99),(-.115,3.19)],'rubber')
base.obj('Sipwon_Closed_Exterior_Shell',no_interior=True)
body=Batch()
body.box(-W,-W+.22,-.10,.15,.12,2.86,'yellow-dark')
body.box(W-.22,W,-.10,.15,.12,2.86,'mustard')
body.box(-W+.055,-W+.124,-.122,-.099,.16,2.83,'yellow')
body.box(W-.125,W-.05,-.122,-.099,.16,2.81,'yellow')
body.box(-W+.19,W-.19,-.103,.22,.12,.23,'darkoak')
body.box(-W+.20,W-.83,-.102,.16,.23,.94,'coal')
body.box(-W+.24,W-.82,-.145,.21,.89,1.064,'darkoak')
body.box(-W+.20,W-.82,-.171,.24,1.044,1.101,'oak2')
body.box(-W+.24,W-.82,-.174,-.162,1.049,1.068,'trim')
body.box(-W+.22,W-.83,.20,.27,1.10,1.72,'slate')
body.box(-W+.22,W-.83,.25,.33,1.72,2.04,'coal')
body.box(-W+.22,W-.83,-.058,.102,1.92,2.06,'yellow-dark')
body.box(-W+.22,W-.83,-.081,.03,2.06,2.59,'trim')
for i,(lo,hi) in enumerate(zip([-2.16,-1.30,-.43,.44],[-1.35,-.48,.39,1.56])):
 body.box(lo,hi,-.113,-.079,2.08,2.54,'slate')
 body.box(lo+.027,hi-.027,-.130,-.112,2.108,2.514,'glass')
 body.box(lo+.04,hi-.05,-.134,-.129,2.142,2.159,'trim')
 body.box(lo+.06,hi-.04,-.136,-.132,2.469,2.48,'nickel')
body.obj('Sipwon_Service_Front_Joinery',artwork_omitted=True)
rails=Batch()
for lo,hi in zip([-2.15,-1.32,-.49,.34],[-1.33,-.50,.33,1.54]):
 for x in(lo,hi):rails.box(x-.014,x+.014,-.137,-.083,.28,.88,'mustard')
 for z in(.29,.86):rails.box(lo,hi,-.14,-.081,z-.018,z+.018,'yellow')
 rails.box(lo+.03,hi-.03,-.112,-.065,.31,.84,'glass')
for x in(-1.72,-.82,.14,1.08):
 rails.box(x-.115,x+.115,-.092,-.016,2.565,2.583,'coal')
rails.obj('Sipwon_Lower_Store_Glass_Frames')
helpboard=Batch()
helpboard.box(1.59,2.17,-.119,-.072,.22,2.61,'trim')
helpboard.box(1.62,2.14,-.128,-.117,.253,2.58,'paper')
for offsets,y0,y1 in [(.0,2.09,2.416),(.06,1.65,1.968),(.02,.83,1.51),(.095,.474,.646)]:
 for i in range(round((y1-y0)/.047)):
  lo=1.665;hi=2.088-offsets-((i*13)%7)*.014;z=y1-i*.045
  helpboard.box(lo,hi,-.136,-.127,z,z+.010,'ink')
helpboard.obj('Sipwon_Right_Unbranded_Information_Panel',no_source_print=True)
awn=Batch()
awn.prism(-W-.055,W+.055,[(-.012,2.93),(-.56,2.666),(-.56,2.60),(-.51,2.604),(-.51,2.642),(-.012,2.885)],'mustard')
awn.box(-W-.051,W+.051,-.563,-.552,2.608,2.646,'tape')
for i in range(12):
 x=-W+(2*W/11)*i
 awn.prism(x-.009,x+.009,[(-.04,2.919),(-.55,2.671),(-.55,2.668),(-.04,2.916)],'yellow-dark')
awn.box(-W+.04,W-.04,-.417,-.391,2.700,2.720,'coal')
awn.box(-W+.05,W-.05,-.415,-.393,2.695,2.702,'lamp')
awn.obj('Sipwon_Sloped_Yellow_Awning_With_Warm_Underlight')
fascia=Batch();striation=Batch();R=random.Random(1083); x0=-W+.017;x1=W-.017
fascia.box(-W-.027,W+.027,-.164,.055,2.914,3.668,'darkoak')
for j in range(7):
 z0=2.926+j*.103
 for m,n in [(x0,x0+R.uniform(1.26,1.65)),(x0+1.66,x1)]:
  fascia.box(m,n,-.184,-.158,z0,z0+.095,R.choice(['oak0','oak1','oak2']))
 for i in range(54):
  x=R.uniform(x0,x1-.085);u=min(x1,x+R.uniform(.027,.37));z=z0+R.uniform(.004,.09);d=R.uniform(.001,.0034)
  striation.push([(x,-.186,z),(u,-.186,z+d),(u*.7+x*.3,-.186,z+1.51*d),(x,-.186,z+d)],[(0,1,2,3)],R.choice(['grain','oak0','oak2']))
for x in(-2.14,-1.44,-.59,.45,1.24,2.12):
 fascia.round(x,-.19,3.624,.011,.006,'nickel',13)
 fascia.round(x,-.19,2.963,.010,.006,'nickel',13)
fascia.obj('Sipwon_Seven_Weathered_Timber_Fascia_Boards',boards=7)
striation.obj('Sipwon_Fascia_Timber_Grain')
sign=Batch()
sign.box(-2.27,2.27,-.241,-.183,3.176,3.406,'case')
for x in(-1.65,1.72):
 sign.round(x,-.282,3.296,.289,.055,'case')
 sign.round(x,-.297,3.296,.278,.020,'gold')
 sign.round(x,-.309,3.296,.254,.013,'coin')
 for j in range(34):
  t=math.tau*j/34
  sign.round(x+.243*math.cos(t),-.317,3.296+.243*math.sin(t),.009,.006,'gold',8)
sign.obj('Sipwon_Black_Channel_And_Abstract_Circular_Markers',no_currency_art=True)
flag=Batch()
flag.box(.18,.25,.44,.55,3.08,5.22,'trim')
flag.box(.127,.295,.405,.577,3.72,5.12,'yellow-dark')
flag.box(.121,.131,.416,.567,3.74,5.10,'mustard')
flag.round(.134,.48,5.15,.247,.15,'case',side=True)
flag.round(.281,.48,5.15,.23,.009,'coin',side=True)
flag.round(.128,.48,5.15,.23,.009,'gold',side=True)
flag.obj('Sipwon_Roof_Blade_With_Abstract_Disc')
ft=bpy.data.fonts.load(str(a.font.resolve()))
def glyph(ch,x,z,h,b,m,name):
 c=bpy.data.curves.new(name,'FONT');c.font=ft;c.body=ch;c.align_x='CENTER';c.align_y='CENTER'
 c.resolution_u=5;c.extrude=.013;c.bevel_depth=.007 if m=='case' else .002;c.bevel_resolution=1
 c.materials.append(materials[m])
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT')
 o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o.select_set(False)
 vs=[v.co for v in o.data.vertices];lo=min(v.x for v in vs);hi=max(v.x for v in vs);bot=min(v.y for v in vs);top=max(v.y for v in vs)
 xmid=(lo+hi)/2;zmid=(top+bot)/2;s=h/(top-bot)
 for v in vs:v.x=(v.x-xmid)*s;v.y=(v.y-zmid)*s;v.z*=.62
 o.parent=root;o.rotation_euler.x=math.pi/2;o.location=(x,b,z);o['plain_text']=ch;o['part']=m
for i,(ch,x,h) in enumerate([('경',-1.142,.253),('주',-.848,.253),('십',-.458,.413),('원',.006,.413),('빵',.473,.413)]):
 glyph(ch,x,3.296,h+.035,-.245,'case',f'Sipwon_Letter_{i:02}_Housing')
 glyph(ch,x,3.296,h,-.270,'white',f'Sipwon_Letter_{i:02}_Face')
glyph('10',-1.65,3.30,.308,-.327,'white','Sipwon_Plain_Number_10')
bpy.data.fonts.remove(ft)
for c in list(bpy.data.curves):
 if c.users==0:bpy.data.curves.remove(c)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(a.out/'gyeongju-sipwonppang-frontage.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(a.out/'gyeongju-sipwonppang-frontage-raw.glb'),export_extras=True)
