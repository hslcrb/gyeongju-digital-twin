"""Public frontage camera with the original world scale."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
r=json.loads((root/'data/sannae-office.json').read_text());lat,lon=r['latitudeLongitude']
g=json.loads(Path(sys.argv[1]).read_text())
p=dict(id='sannae-office',name='산내면 · 행정복지센터',group='서경주 · 공공시설',lon=lon,lat=lat,xy=r['projectedCenter'],elevation=(g['base']+4.0)/2,zoom=52,detail='문복로 1822 · 현 산내면행정복지센터 행정동 공개 정면과 돌 외피, 어두운 지붕',source='https://www.gyeongju.go.kr/village/sannae/page.do?mnu_uid=527',eyeOffsetMetres=[-14,12,62])
Path(sys.argv[2]).write_text(json.dumps([p],indent=2,ensure_ascii=False)+'\n')
