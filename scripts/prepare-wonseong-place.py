"""Public-facing exterior inspection camera from south-east."""
import json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'data/wonseong-tomb.json').read_text())
g=json.loads(Path(sys.argv[1]).read_text());lat,lon=d['latitudeLongitude']
p=dict(id='wonseong-tomb',name='외동 · 원성왕릉(괘릉)',group='동경주 · 공개 문화유산',lon=lon,lat=lat,xy=d['projectedCenter'],elevation=(g['centre']+2.1)/2,zoom=38,detail='외동 괘능리 · 원성왕릉 봉분, 호석의 십이지 부조와 25개 돌난간주, 바로 앞 석상',source='https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700260000&pageNo=1_1_1_1',eyeOffsetMetres=[9,9,43])
Path(sys.argv[2]).write_text(json.dumps([p],indent=2,ensure_ascii=False)+'\n')
