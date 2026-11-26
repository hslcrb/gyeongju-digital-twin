"""Acquire image tiles for geometry checking only; never included in the authoring or web asset."""
import math,subprocess
from PIL import Image,ImageDraw
from pathlib import Path
p=Path('raw');base='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile'
z=18;lon=129.2106488;lat=35.8412894
ell=lambda x,y:((x+180)/360*2**z,(1-math.asinh(math.tan(math.radians(y)))/math.pi)/2*2**z)
a,b=ell(lon,lat);X,Y=int(a)-1,int(b)-1
o=Image.new('RGB',(768,768))
for dx in range(3):
 for dy in range(3):
  x,y=X+dx,Y+dy;path=p/f'img-{z}-{x}-{y}.jpg'
  subprocess.run(['curl','-fsSL','--retry','2','--max-time','17',f'{base}/{z}/{y}/{x}','-o',str(path)],check=True)
  o.paste(Image.open(path),(dx*256,dy*256))
o.save(p/'esri-18.jpg',quality=95);print(z,X,Y,round((a-X)*256,2),round((b-Y)*256,2))
