"""Public-facing east exterior viewpoint only."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
r=json.loads((root/'data/hyangdan-gate.json').read_text());lat,lon=r['latitudeLongitude']
g=json.loads(Path(sys.argv[1]).read_text())
p=dict(id='yangdong-hyangdan-gate',name='양동마을 · 향단 바깥대문 외관',group='양동마을 · 공개 문화유산',lon=lon,lat=lat,xy=r['projectedCenter'],elevation=(g['footing']+1.91)/2,zoom=12,detail='향단 현존 외부 대문채의 높은 한 칸 · 바깥에서 보는 닫힌 입면과 기와지붕',source='https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=12%2C04120000%2C37&pageNo=1_1_1_1',eyeOffsetMetres=[12,3.0,3.9])
Path(sys.argv[2]).write_text(json.dumps([p],indent=2,ensure_ascii=False)+'\n')
