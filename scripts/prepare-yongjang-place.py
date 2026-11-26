"""Register the marked public landmark and its usable exterior camera view."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
r=json.loads((root/'data/yongjang-pagoda.json').read_text());lat,lon=r['latitudeLongitude']
d=json.loads(Path(sys.argv[1]).read_text())
p=dict(id='yongjang-pagoda',name='용장사곡 · 삼층석탑',group='남산 · 공개 문화유산',lon=lon,lat=lat,xy=r['projectedCenter'],elevation=(d['towerBase']+2.21)/2,zoom=16,detail='남산 용장리 산1-1 · 자연암반을 하층 기단으로 삼은 높이 4.42m의 현존 삼층석탑',source='https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=12%2C01860000%2C37&pageNo=1_1_1_0',eyeOffsetMetres=[-12,6.2,14])
Path(sys.argv[2]).write_text(json.dumps([p],indent=2,ensure_ascii=False)+'\n')
