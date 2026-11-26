"""Create camera metadata from verified local regional mesh and geo trace."""
import math,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'data/janghang-west-pagoda.json').read_text())
context=json.loads((R/'data/janghang-west-context.json').read_text())
X,Y=d['projectedCenter']
def height(x,y,T):
 for A,B,C in T:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1.e-8:continue
  a=((x-A[0])*ey-(y-A[1])*ex)/D;b=(dx*(y-A[1])-dy*(x-A[0]))/D
  if min(a,b,1-a-b)>=-1.e-6:return A[2]+a*(B[2]-A[2])+b*(C[2]-A[2])
 raise ValueError('Not covered by released world mesh')
h=height(X,Y,context['regionalGround'])
source='https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1113702360000&ctptUid=13898859666601200077'
meta=[dict(id='janghang-west-pagoda',name='장항리사지 · 서 오층석탑',group='동경주 · 공개 문화유산',lon=129.211+X/(111320*math.cos(math.radians(35.832))),lat=35.832+Y/111132,xy=[X,Y],elevation=(h+4.81)/2,zoom=20,detail='장항리 1083 · 현존 서탑 한 기의 이중기단·다섯 옥개석·초층 외부 부조',source=source,eyeOffsetMetres=[5,5,19])]
Path(sys.argv[1]).write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print('Regional DSM:',h)
