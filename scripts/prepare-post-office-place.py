"""Create camera metadata from verified local regional mesh and geo trace."""
import math,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'data/gyeongju-post-office-exterior.json').read_text())
context=json.loads((R/'data/gyeongju-post-office-context.json').read_text())
X,Y=d['projectedCenter']
def height(x,y,T):
 for A,B,C in T:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1.e-8:continue
  a=((x-A[0])*ey-(y-A[1])*ex)/D;b=(dx*(y-A[1])-dy*(x-A[0]))/D
  if min(a,b,1-a-b)>=-1.e-6:return A[2]+a*(B[2]-A[2])+b*(C[2]-A[2])
 raise ValueError('Not covered by released world mesh')
h=height(X,Y,context['regionalGround']);g=height(X,Y,context['ground'])
assert abs(h-g)<.02
source='https://www.koreapost.go.kr/780/subIndex/3556.do'
meta=[dict(id='gyeongju-post-office',name='경주우체국 · 황오동 청사',group='시가지·교통',lon=129.211+X/(111320*math.cos(math.radians(35.832))),lat=35.832+Y/111132,xy=[X,Y],elevation=(h+6.1)/2,zoom=59,detail='화랑로 136 · 2026년 11월 황오동 청사의 공개 붉은 벽돌 정면',source=source,eyeOffsetMetres=[-20,13,-51])]
Path(sys.argv[1]).write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print('Regional DSM + source-local city detail visual grid:',h,g)
