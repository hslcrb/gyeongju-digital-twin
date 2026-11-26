"""Two truthful Cycles reviews of the same exterior; no original photo textures."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
S=Path(__file__).resolve().parents[1]; O=S/'out'
d=json.loads((S/'data/wooyang-museum-exterior.odbl.json').read_text())
g=json.loads((S/'data/wooyang-museum-ground.json').read_text())
DATUM=208.64
studio=bpy.data.collections.new('Review only - existing terrain, neutral context');bpy.context.scene.collection.children.link(studio)
def mat(name,color,rough=1):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;return m
def mesh(name, verts, faces, m):
 p=bpy.data.meshes.new(name);p.from_pydata(verts,[],faces);p.update()
 k=bpy.data.objects.new(name,p);studio.objects.link(k);p.materials.append(m)
base=mat('Muted existing land in model review',(.145,.187,.112)); asphalt=mat('Road depiction for context only',(.156,.158,.144))
E,N=d['centre'];u,v=d['u'],d['v'];vertices=[]; faces=[]
for tri in g['triangles']:
 face=[]
 for x,y,z in tri:
  face.append(len(vertices));vertices.append(((x-E)*u[0]+(y-N)*u[1],(x-E)*v[0]+(y-N)*v[1],z-DATUM))
 faces.append(face)
mesh('DSM triangulation extracted from the exact base - review only',vertices,faces,base)
# A non-exported tonally subdued hint of the OSM road, without inventing lane or marking.
def H(x,y):
 for o in g['triangles']:
  X,Y=E+x*u[0]+y*v[0],N+x*u[1]+y*v[1]
  A,B,C=o;l=B[0]-A[0];m=B[1]-A[1];n=C[0]-A[0];p=C[1]-A[1];det=l*p-m*n
  i=((X-A[0])*p-(Y-A[1])*n)/det;j=(l*(Y-A[1])-m*(X-A[0]))/det
  if min(i,j,1-i-j)>-1e-5:return A[2]+i*(B[2]-A[2])+j*(C[2]-A[2])-DATUM
 return -.52
rr=[r['local'] for r in d['roads'] if r['id'] in {'711296797','712300402'}]
for line in rr:
 pts=[]
 for A,B in zip(line,line[1:]):
  dist=max(1,int(math.ceil(math.dist(A,B)/2)))
  pts.extend([(A[0]+(B[0]-A[0])*i/dist,A[1]+(B[1]-A[1])*i/dist) for i in range(dist)])
 pts.append(line[-1]);vs=[]
 for i,(x,y) in enumerate(pts):
  a=pts[max(0,i-1)];b=pts[min(len(pts)-1,i+1)]
  dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
  for offset in (-2.2,2.2):
   xx=x-offset*dy/length;yy=y+offset*dx/length
   vs.append((xx,yy,H(xx,yy)+.04))
 mesh('OSM street hint (review only)',vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pts)-1)],asphalt)
s=bpy.context.scene
world=bpy.data.worlds.new('Neutral daytime HDR-like gradient');world.use_nodes=True;s.world=world
ns=world.node_tree.nodes; ls=world.node_tree.links
bg=ns.get('Background');sky=ns.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=math.radians(44);sky.sun_rotation=math.radians(227);ls.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.19
def light(name,typ,loc,energy,target):
 l=bpy.data.lights.new(name,typ);l.energy=energy;o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return l
l=light('Late-morning directional','SUN',(9,-27,45),2.1,(50,12,0));l.angle=.17;l.color=(1,.88,.73)
cam=bpy.data.objects.new('Public eye',bpy.data.cameras.new('Public eye'));studio.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=36;s.cycles.use_denoising=False;s.render.resolution_x=1440;s.render.resolution_y=810;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
views={'front':((59,-25.5,3.10),(61.5,12,3.15),37),'roof':((111,-68,38),(42,20,4.2),40)}
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for name in args or views:
 eye,look,lens=views[name];cam.location=eye;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str(O/f'wooyang-museum-{name}-cycles.jpg');s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
 bpy.ops.render.render(write_still=True)
