"""Create camera metadata from verified local regional mesh and geo trace."""
import math,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'data/gyeongju-sungdeokjeon-exterior.json').read_text())
context=json.loads((R/'data/gyeongju-sungdeokjeon-context.json').read_text())
X,Y=d['projectedCenter']
def height(x,y,T):
 for A,B,C in T:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1.e-8:continue
  a=((x-A[0])*ey-(y-A[1])*ex)/D;b=(dx*(y-A[1])-dy*(x-A[0]))/D
  if min(a,b,1-a-b)>=-1.e-6:return A[2]+a*(B[2]-A[2])+b*(C[2]-A[2])
 raise ValueError('Not covered by released world mesh')
h=height(X,Y,context['regionalGround'])
source='https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=3413702540000&pageNo=1_1_1_1'
meta=[dict(id='sungdeokjeon',name='경주 오릉 · 숭덕전 본전',group='탑동 · 공개 문화유산',lon=129.211+X/(111320*math.cos(math.radians(35.832))),lat=35.832+Y/111132,xy=[X,Y],elevation=(h+3.1)/2,zoom=23,detail='탑동 77 · 박혁거세를 기리는 숭덕전 본전의 세 칸과 맞배지붕',source=source,eyeOffsetMetres=[20,5,7.5])]
Path(sys.argv[1]).write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print('Regional DSM:',h)
