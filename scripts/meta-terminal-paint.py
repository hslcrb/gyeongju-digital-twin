"""Published asset locators for the photographed crossing, not a navigation direction."""
import json,math,sys
from pathlib import Path
M=json.loads(Path(sys.argv[1]).read_text());O=Path(sys.argv[2]);x,y,z=M['origin']
F=111320*math.cos(math.radians(35.832))
def place(id,name,dx,dy,eye,fov,detail):
 return dict(id=id,name=name,group='교통·생활',lon=129.211+(x+dx)/F,lat=35.832+(y+dy)/111132,xy=[x+dx,y+dy],elevation=(z+.01)/2,
     zoom=math.hypot(*eye),eyeOffsetMetres=eye,frameDirection=eye,frameFovDegrees=fov,frameNearMetres=.12,detail=detail,source='https://www.openstreetmap.org/way/1164614198')
A=[place('intercity-gangbyeon-crossing','시외터미널 남쪽 · 강변로 횡단 도색',2.7,0,[-8,16,12],54,'2024년 항공으로 확인되고 원 노면에 실제 접지하는 일부 흰색 표시 · 도로·동선·차로 불변'),
   place('intercity-gangbyeon-paint-close','강변로 · 노면 페인트 접지',3.8,.8,[3,3.2,9.3],54,'확인된 흰 줄만 기존 아스팔트 표면에 부착 · 정지선 및 가려진 도색은 추정하지 않음')]
O.joinpath('terminal-crossing-places.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
