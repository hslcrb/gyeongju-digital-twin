"""World projection from a manually read public aerial, not a land survey."""
import json,math,sys
from pathlib import Path
p=Path(sys.argv[1]);n=2**19;fx=111320*math.cos(math.radians(35.832))
def mapxy(px,py):
 lon=(450320+px/256)/n*360-180
 lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*(206171+py/256)/n))))
 return ((lon-129.211)*fx,(lat-35.832)*111132)
ends=[mapxy(81.5,15.9),mapxy(102.5,22.2)]
dx,dy=(ends[1][i]-ends[0][i] for i in range(2));W=math.hypot(dx,dy)
out=dict(center=[sum(v[i] for v in ends)/2 for i in range(2)],yaw=math.atan2(dy,dx),visibleWidthEstimateM=W,osmMound=382249601,
 aerial={'source':'Esri World Imagery','tile':[19,206171,450320],'readPixels':[[81.5,15.9],[102.5,22.2]]},
 references=['https://access.visitkorea.or.kr/ms/detail.do?cotId=4d4046c2-28ea-4b82-b110-0ca59fd327a9','https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=703&mnu_uid=2839','https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&pageNo=295&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=136831&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258'],
 scope='Visible modern public stone frontage only, no interior, no visitor routing, no measured dimensions.')
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
