"""Create camera metadata from verified local regional mesh and geo trace."""
import math,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'data/gyeongju-jungdo-tower-exterior.json').read_text())
context=json.loads((R/'data/gyeongju-jungdo-tower-context.json').read_text())
X,Y=d['projectedCenter']
def height(x,y,T):
 for A,B,C in T:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1.e-8:continue
  a=((x-A[0])*ey-(y-A[1])*ex)/D;b=(dx*(y-A[1])-dy*(x-A[0]))/D
  if min(a,b,1-a-b)>=-1.e-6:return A[2]+a*(B[2]-A[2])+b*(C[2]-A[2])
 raise ValueError('Not covered by released world mesh')
h=height(X,Y,context['ground'])
source='https://k-mice.visitkorea.or.kr/uniquevenue/main/sub.kto?lang=ko&uvid=36'
meta=[dict(id='jungdo-tower',name='황룡원 · 중도타워',group='보문·토함산',lon=129.211+X/(111320*math.cos(math.radians(35.832))),lat=35.832+Y/111132,xy=[X,Y],elevation=(h+41.5)/2,zoom=142,detail='엑스포로 40 · 현존 황룡원 중도타워의 구층 처마·황금 난간·상륜부',source=source,eyeOffsetMetres=[-122,19,64])]
Path(sys.argv[1]).write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
print('Regional DSM:',h)
