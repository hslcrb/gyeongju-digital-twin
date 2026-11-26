"""Exterior-facing camera for the verified main block, never targeting internal rooms."""
import json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
ref=json.loads((R/'data/angang-office.json').read_text());lat,lon=ref['latitudeLongitude']
d=json.loads(Path(sys.argv[1]).read_text());x,y=ref['projectedCenter'];a,b=d['front']
p=dict(id='angang-office',name='안강읍 · 북경주행정복지센터',group='북경주 · 공공시설',lon=lon,lat=lat,xy=[x+a,y+b],elevation=(d['base']+6.8)/2,zoom=57,detail='비화원로 47 · 본동의 오목한 정면, 밝은 석재와 청색 세로창',source='https://www.gyeongju.go.kr/village/angang/page.do?mnu_uid=372',eyeOffsetMetres=[-46,17,54])
Path(sys.argv[2]).write_text(json.dumps([p],indent=2,ensure_ascii=False)+'\n')
