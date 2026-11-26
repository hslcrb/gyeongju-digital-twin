"""Tourism-source seasonal preview; old terrain supplies host elevation."""
import math,json,sys
from pathlib import Path
m=json.loads(Path(sys.argv[1]).read_text());P=Path(sys.argv[2]);F=111320*math.cos(math.radians(35.832))
def p(id,name,xyz,h,eye,fov,detail,near=.047):
 x,y,z=xyz
 return dict(id=id,name=name,group='하천 · 북천',xy=[x,y],lat=35.832+y/111132,lon=129.211+x/F,elevation=(z+h)/2,zoom=math.hypot(*eye),
             frameDirection=eye,eyeOffsetMetres=eye,frameFovDegrees=fov,frameNearMetres=near,detail=detail,source='https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4700')
places=[p('bukcheon-flower-verge','북천 알천북로 · 초여름 큰금계국 비탈',m['center'],.39,[3.6,6.4,13.2],54,'알천2축구장 맞은편 북안 비탈 · 2025년 6월 사진 참고, 현재 개화 아님 · 물과 길은 기존대로'),
        p('bukcheon-flower-petals','북천 · 큰금계국 꽃잎 가까이',m['detail'],m['macroHeight'],[.34,.36,.41],57,'2025년 6월 참고 장면 · 접힌 꽃잎, 가는 줄기와 낱잎을 3차원 메시로 표현',.018)]
P.joinpath('bukcheon-flower-places.json').write_text(json.dumps(places,ensure_ascii=False,indent=2)+'\n')
