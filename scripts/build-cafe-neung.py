"""Editable carved alley frontage of Cafe Neung, geometry only."""
import bpy,sys,json,math,random
from pathlib import Path
from mathutils import Matrix,Vector
from math import sin,cos,pi
src,out,font=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(parents=True,exist_ok=True)
d=json.loads(src.read_text());E,N,Z=d['originENZMetres'];yaw=d['localYawRadians'];width=d['widthM'];W=width/2
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
root=bpy.data.objects.new('cafe-neung-frontage-anchor',None);scene.collection.objects.link(root)
root['public_frontage_only']=True;root['host_osm']=d['hostOsmWay'];root['street_osm']=d['streetOsmWay'];root['address']=d['address'];root['original_host_preserved']=True
P={'mortar':(.188,.141,.113),'sand':(.55,.458,.303),'sandLight':(.66,.556,.380),'trim':(.886,.895,.872),'shadow':(.049,.052,.047),'glazing':(.082,.211,.187),'glazingAlt':(.122,.253,.256),'light':(.62,.66,.63),'oak0':(.214,.100,.049),'oak1':(.32,.151,.073),'oak2':(.426,.199,.083),'tile0':(.095,.103,.110),'tile1':(.136,.139,.139),'tile2':(.185,.186,.184),'step':(.22,.216,.203),'stepTop':(.337,.325,.288),'legacyBlue':(.037,.254,.292),'legacyFace':(.66,.720,.693),'glyphDark':(.062,.075,.069),'oldPaper':(.79,.83,.77),'warmBlack':(.094,.074,.061)}
P.update({f'b{i}':v for i,v in enumerate([(.234,.105,.062),(.277,.129,.083),(.329,.152,.094),(.386,.168,.111),(.27,.157,.126),(.202,.120,.099),(.353,.174,.123),(.304,.117,.077)])})
M={};G={};rng=random.Random(1303)
for k,rgb in P.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.265 if 'glazing' in k else .79
 M[k]=m
F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def add(k,m,v,f):
 v0,f0=G.setdefault((k,m),([],[]));o=len(v0);v0.extend(v);f0.extend(tuple(o+i for i in Q) for Q in f)
def box(k,m,x,X,y,Y,z,Z):
 add(k,m,[(i,j,h) for h in (z,Z) for i,j in ((x,y),(X,y),(X,Y),(x,Y))],F)
def tube(k,m,A,B,r,n=8):
 A,B=Vector(A),Vector(B);D=(B-A).normalized();U=D.cross(Vector((0,0,1)) if abs(D.z)<.89 else Vector((0,1,0))).normalized();V=D.cross(U)
 add(k,m,[tuple(p+r*(cos(2*pi*i/n)*U+sin(2*pi*i/n)*V)) for p in (A,B) for i in range(n)], [tuple(reversed(range(n))),tuple(range(n,2*n)),*((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))])
def sheet(k,m,x,X,y,z,Z):
 add(k,m,[(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],[(0,1,2,3)])
main=-.9;old=6.67
bays=[(-W,-2.24),(0.44,5.43),(7.94,W)]
for L,R in bays:
 box('CafeNeung_ExistingWallVeneerBacking','mortar',L,R,-.16,-.086,-.09,2.54)
 for j in range(38):
  z=.125+j*.0618
  for i in range(-1,120):
   x=L+i*.220+(.109 if j%2 else 0.)
   if x>R:break
   xx=min(x+.211,R);x=max(x,L)
   if xx-x<.018:continue
   y=-.174-rng.uniform(.000,.015)
   sheet('CafeNeung_IndividualFiredBricks',f'b{rng.randrange(8)}',x,xx,y,z,z+.056)
for cx in [main,old]:
 box('CafeNeung_SolidNoInteriorBacking','shadow',cx-1.34,cx+1.34,-.166,-.082,-.08,2.52)
box('CafeNeung_StoneThresholdSkirt','sand',-W,W,-.25,-.08,-.125,.14)
box('CafeNeung_HorizontalLimestoneFascia','sand',-W,W,-.24,-.073,2.43,2.89)
for i in range(67):
 x=-W+.13+i*.277
 box('CafeNeung_CarvedSmallFasciaBlocks','sandLight',x,x+.118,-.271,-.213,2.465,2.554)
for x in [-8.89,-6.12,-3.56,-2.18,.65,3.40,5.93,8.22]:
 box('CafeNeung_StonePilastersBetweenBays','sandLight',x-.125,x+.125,-.289,-.094,.079,2.86)
 box('CafeNeung_PilasterTopBlock','sand',x-.16,x+.16,-.300,-.088,2.728,2.895)
 tube('CafeNeung_StoneKeyholeHead','sandLight',(x,-.343,2.861),(x,-.291,2.861),.112,12)
 box('CafeNeung_StoneKeyholeHead','sandLight',x-.044,x+.044,-.343,-.283,2.726,2.88)
for x,z in [(-7.58,1.68),(-4.63,1.68),(1.96,1.68),(4.37,1.68)]:
 box('CafeNeung_PaleRecessedFacadePanel','oldPaper',x-.56,x+.56,-.239,-.174,z-.49,z+.49)
 box('CafeNeung_PaleRecessedFacadePanelLedge','trim',x-.59,x+.59,-.284,-.194,z+.48,z+.545)
# Public door has a deep white picture frame; the dark glass is deliberately not transparent.
x,X=main-1.36,main+1.36
for s in (x,X-.154):
 box('CafeNeung_WhiteEntrancePortal','trim',s,s+.154,-.462,-.139,.13,2.434)
box('CafeNeung_WhiteEntrancePortal','trim',x,X,-.463,-.139,2.283,2.44)
box('CafeNeung_WhiteEntrancePortal','trim',x,X,-.429,-.136,.118,.196)
for i in (0,1):
 lo=x+.172+i*1.202;hi=lo+1.18
 box('CafeNeung_ClosedNontransparentGlass','glazing' if i else 'glazingAlt',lo,hi,-.265,-.225,.208,2.273)
 box('CafeNeung_DoorSillLine','shadow',lo,hi,-.284,-.258,.205,.235)
 box('CafeNeung_StainlessVerticalDoorPull','light',main+(-.102,.079)[i],main+(-.062,.119)[i],-.311,-.268,.81,1.164)
box('CafeNeung_ClosedTransomShadow','shadow',x+.16,X-.17,-.284,-.26,2.125,2.153)
box('CafeNeung_DoorStepLower','step',x-.07,X+.07,-.753,-.35,-.098,.062)
box('CafeNeung_DoorStepUpper','stepTop',x+.009,X-.009,-.626,-.327,.056,.138)
box('CafeNeung_UpperTransomDark','shadow',main-.49,main+.49,-.207,-.176,2.539,2.823)
for x1 in (main-.50,main-.02,main+.475):box('CafeNeung_UpperTransomStoneEdge','sandLight',x1,x1+.029,-.225,-.176,2.525,2.834)
# City tourism shows the preserved old board on the far right of the KTO wide view.
box('CafeNeung_OldBathhouseClosedDoor','oldPaper',old-1.23,old+1.23,-.245,-.167,.155,2.197)
for x in [old-1.27,old+1.19]:box('CafeNeung_OldPinkGraniteJambs','sand',x,x+.11,-.286,-.175,.134,2.666)
box('CafeNeung_OldBathhouseGraniteThreshold','stepTop',old-1.34,old+1.34,-.563,-.245,-.095,.163)
box('CafeNeung_OldBathhouseTurquoiseFrame','legacyBlue',old-1.33,old+1.33,-.320,-.186,2.066,2.687)
box('CafeNeung_OldBathhousePaleInsert','legacyFace',old-1.284,old+1.284,-.346,-.304,2.110,2.639)
def word(k,txt,x,y,h,s,m,load=None,maxw=None):
 c=bpy.data.curves.new(k,'FONT');c.body=txt;c.size=s;c.extrude=.008;c.align_x='CENTER';c.align_y='CENTER'
 if load:c.font=load
 o=bpy.data.objects.new(k,c);scene.collection.objects.link(o);bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
 v=[q.co.copy() for q in me.vertices];faces=[tuple(p.vertices) for p in me.polygons]
 xx=[q.x for q in v];coef=min(1,maxw/max(max(xx)-min(xx),1e-6)) if maxw else 1
 add(k,m,[(x+q.x*coef,y-q.z,h+q.y) for q in v],faces)
 ev.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(c)
k=bpy.data.fonts.load(str(font))
word('CafeNeung_OldBathhouseRaisedHangul','황남탕',old+.32,-.366,2.366,1.22,'glyphDark',k,1.875)
bpy.data.fonts.remove(k,do_unlink=True)
word('CafeNeung_ModernRaisedLettering','café n e u n g',main,-.414,2.529,.303,'trim',maxw=2.19)
# Original abstractions of public hill and bath icons, not copied logos/rasters.
for i in range(22):
  x=i/22;u=(i+1)/22
  curve=lambda t:.251*sin(pi*t)**1.1+.066*sin(4*pi*t-.6)*sin(pi*t)
  tube('CafeNeung_RaisedTwinHillOutline','trim',(main-1.0+x*2,-.407,2.64+curve(x)),(main-1.0+u*2,-.407,2.64+curve(u)),.022,8)
for i in range(12):
 t,u=i/12,(i+1)/12
 tube('CafeNeung_BathSteamRelief','glyphDark',(old-1.12+.46*t,-.365,2.31-.114*sin(pi*t)),(old-1.12+.46*u,-.365,2.31-.114*sin(pi*u)),.024)
for j in range(3):
 for i in range(5):
  t,u=i/5,(i+1)/5
  tube('CafeNeung_BathSteamRelief','glyphDark',(old-1.05+j*.152+.027*sin(2*pi*t),-.365,2.31+.234*t),(old-1.05+j*.152+.027*sin(2*pi*u),-.365,2.31+.234*u),.016)
# Fore edge is independent of the generic city roof; rest of mapped host remains.
def heel(x,y):
 u=abs(x)/(W+.01);t=(y+.78)/1.17
 return 2.973+.089*t+.267*t*t+.151*u**7
for i in range(94):
 x=-W+width*i/94;X=x+width/94
 for j in range(6):
  a=-.78+1.17*j/6;b=a+1.17/6
  add('CafeNeung_CurvedFrontEaveSkin','tile0',[(x,a,heel(x,a)),(X,a,heel(X,a)),(X,b,heel(X,b)),(x,b,heel(x,b))],[(0,1,2,3)])
for i in range(90):
 x=-W+.062+width*i/90
 for j in range(5):
  a=-.775+1.145*j/5;b=a+1.145/5
  tube('CafeNeung_CeramicTileChannels',f'tile{i%3}',(x,a,heel(x,a)+.016),(x,b,heel(x,b)+.016),.063,8)
 tube('CafeNeung_RoundTileNose',f'tile{i%3}',(x,-.827,heel(x,-.775)+.012),(x,-.756,heel(x,-.775)+.012),.068,10)
for i in range(59):
 x=-W+.055+width*i/59
 tube('CafeNeung_ExposedRoundedWoodRafters',f'oak{i%3}',(x,-.735,heel(x,-.735)-.113),(x,.01,heel(x,.01)-.219),.069,8)
for i in range(4):
 x=-W+width*i/4;xx=x+width/4
 box('CafeNeung_ContinuousWoodPurlin','oak0',x,xx,-.271,.04,2.79,2.91)
for (label,mat),(v,f) in G.items():
 me=bpy.data.meshes.new(label);me.from_pydata(v,[],f);me.update();me.materials.append(M[mat]);o=bpy.data.objects.new(label+' · '+mat,me);scene.collection.objects.link(o);o.parent=root
root.matrix_world=Matrix.Translation(Vector((E/1000,N/1000,Z/1000)))@Matrix.Rotation(yaw,4,'Z')@Matrix.Scale(.001,4)
bpy.context.view_layer.update()
stem='cafe-neung-frontage'
bpy.ops.wm.save_as_mainfile(filepath=str((out/(stem+'.blend')).resolve()),compress=True)
bpy.ops.export_scene.gltf(filepath=str((out/(stem+'.glb')).resolve()),export_format='GLB',export_extras=True,export_cameras=False,export_lights=False)
