"""App locators and exact-small woody crown overlap masks; no lawn clearing."""
import json,math,sys
from pathlib import Path
M=json.loads(Path(sys.argv[1]).read_text());O=Path(sys.argv[2])
F=111320*math.cos(math.radians(35.832))
def p(id,name,xyz,h,eye,fov,detail,near=.09):
 x,y,z=xyz
 return dict(id=id,name=name,group='산 · 숲',xy=[x,y],lat=35.832+y/111132,lon=129.211+x/F,elevation=(z+h)/2,zoom=math.hypot(*eye),
             frameDirection=eye,eyeOffsetMetres=eye,frameFovDegrees=fov,frameNearMetres=near,detail=detail,
             source='https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=3755')
A=[p('toham-woody-slope','토함산 수목경관숲 · 조항산 위쪽 식재대',M['center'],.58,[11,13,22],52,'토함산과 이어진 조항산 관목 구역 일부 · 2023년 사진의 초여름 참고, 길과 원 지형은 그대로'),
   p('toham-woody-leaves','토함산 수목경관숲 · 관목과 어린 수관',M['detail'],.67,[2.6,1.69,4.1],55,'낱잎, 줄기, 밑의 풀잎과 관목 높이 차이 · 항공에 찍힌 수관 중심 가까이 대표 배치',.068)]
O.joinpath('toham-woody-places.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
poly=[]
for x,y,k,r,clear in M['roots']:
 R=min(r+.09,clear-.055)
 assert R>0
 poly.append({'outer':[[round(x+R*math.cos(a*math.tau/12),6),round(y+R*math.sin(a*math.tau/12),6)] for a in range(12)],'holes':[]})
O.joinpath('toham-woody-forest-footprints.json').write_text(json.dumps(poly,separators=(',',':'))+'\n')
