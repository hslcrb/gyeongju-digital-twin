"""Both towers share one asset, with an overview target halfway between."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
ref=json.loads((root/'data/cheongun-pagodas.json').read_text())
grade=json.loads(Path(sys.argv[1]).read_text())
lat,lon=[sum(t['latitudeLongitude'][i] for t in ref['towers'])/2 for i in (0,1)]
h=sum(g['base'] for g in grade.values())/2
place=dict(id='cheongun-pagodas',name='천군동 · 동·서 삼층석탑',group='보문 · 공개 문화유산',lon=lon,lat=lat,xy=ref['projectedCenter'],elevation=(h+3.39)/2,zoom=36,detail='천군동 550-2·550-3 · 두 현존 삼층석탑 외관, 서탑 상륜 잔존 부재만 표현',source='https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1123701680000&pageNo=1_1_1_1',eyeOffsetMetres=[-11,9,55])
Path(sys.argv[2]).write_text(json.dumps([place],indent=2,ensure_ascii=False)+'\n')
