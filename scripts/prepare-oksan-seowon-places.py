"""Create camera metadata from verified local regional mesh and geo trace."""
import math,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'data/gyeongju-oksan-seowon-exterior.json').read_text())
context=json.loads((R/'data/gyeongju-oksan-seowon-context.json').read_text())
X,Y=d['projectedCenter']
def height(x,y,T):
 for A,B,C in T:
  dx,dy=B[0]-A[0],B[1]-A[1];ex,ey=C[0]-A[0],C[1]-A[1];D=dx*ey-dy*ex
  if abs(D)<1.e-8:continue
  a=((x-A[0])*ey-(y-A[1])*ex)/D;b=(dx*(y-A[1])-dy*(x-A[0]))/D
  if min(a,b,1-a-b)>=-1.e-6:return A[2]+a*(B[2]-A[2])+b*(C[2]-A[2])
 raise ValueError('Not covered by released world mesh')
A=d['rotationDegrees']*math.pi/180; C,S=math.cos(A),math.sin(A)
source='https://whc.unesco.org/document/168614'
meta=[]
for spec in [
 ('gate','oksan-gate','옥산서원 · 역락문',2.42,20,[-18,5,-11],'서원 입구 역락문의 세 닫힌 목판과 태극 원형 장식'),
 ('pavilion','oksan-mubyeonru','옥산서원 · 무변루',3.82,29,[-22,5,-13],'두 층 무변루와 양옆 부섭지붕 · 공개 외피와 석단만')]:
 key,id,name,dz,zoom,eye,detail=spec
 x,y=d['buildings'][key]['center'];x,y=X+C*x-S*y,Y+S*x+C*y
 h=height(x,y,context['regionalGround'])
 meta.append(dict(id=id,name=name,group='안강 · 공개 문화유산',lon=129.211+x/(111320*math.cos(math.radians(35.832))),lat=35.832+y/111132,xy=[x,y],elevation=(h+dz)/2,zoom=zoom,detail=detail,source=source,eyeOffsetMetres=eye))
 print(id,'ground',h)
Path(sys.argv[1]).write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
