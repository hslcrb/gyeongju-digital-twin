"""App POIs and conservative small vegetation-only overlaps, based on paired geometry metrics."""
import math,json,sys
from pathlib import Path
m=json.loads(Path(sys.argv[1]).read_text());P=Path(sys.argv[2]);F=111320*math.cos(math.radians(35.832))
def place(id,name,xyz,e,zoom,eye,fov,detail):
 x,y,z=xyz
 return dict(id=id,name=name,group='산 · 숲',xy=[x,y],lat=35.832+y/111132,lon=129.211+x/F,elevation=e,zoom=zoom,
             frameDirection=eye,eyeOffsetMetres=eye,frameFovDegrees=fov,frameNearMetres=.07,detail=detail,source='https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4870')
x,y,z=m['root'];x1,y1,z1=m['view']
places=[place('danseok-hill-wood-edge','화랑의 언덕 · 단석산 남쪽 초지 수관',[x,y,z],(z+4)/2,110,[68,92,105],53,'경주시 사진과 항공에서 확인한 단석산 남쪽 초지의 흩어진 수관 · 개별 수종과 높이는 근사'),
        place('danseok-hill-wood-needle','화랑의 언덕 · 솔잎과 나무껍질',[x1,y1,z1],(z1+5.6)/2,14,[11,6,-15],54,'오래된 소나무의 굴곡 줄기·솔잎과 낮은 관목 · 기존 DSM/탐방로 불변')]
P.joinpath('danseok-hill-places.json').write_text(json.dumps(places,ensure_ascii=False,indent=2)+'\n')
poly=[]
for p in m['figures']:
 R=min(p['radius']+.3,p['wayDistance']-.55)
 if p['archetype']==2:continue   # Don't remove global mature roots because of these small shrubs.
 center=(p['x'],p['y'])
 poly.append(dict(outer=[[round(center[0]+R*math.cos(a*math.tau/16),6),round(center[1]+R*math.sin(a*math.tau/16),6)] for a in range(16)],holes=[]))
P.joinpath('danseok-hill-forest-footprints.json').write_text(json.dumps(poly,separators=(',',':'))+'\n')
