"""Editorial contact sheets from real offscreen output, with no photo generation."""
import argparse,json,math,os,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from collections import defaultdict

p=argparse.ArgumentParser()
p.add_argument('frames',type=Path)
p.add_argument('out',type=Path)
p.add_argument('--manifest',type=Path,default=Path('data/facility-gallery.json'))
p.add_argument('--index',type=Path,default=Path('docs/photo-gallery/FACILITY-DAY-NIGHT-GALLERY.ko.md'))
p.add_argument('--provenance',type=Path,default=Path('data/facility-gallery-report.json'))
p.add_argument('--date',default='2026.11.27')
A=p.parse_args()
A.out.mkdir(parents=True,exist_ok=True)
png=json.loads((A.frames/'gallery-render-report.json').read_text())
specs=json.loads(A.manifest.read_text())
by_id={r['id']:r for r in png['rows']}
family={
    'education':('학교와 배움','EDUCATION'),
    'civic':('도시와 생활 시설','CIVIC & TRANSIT'),
    'heritage':('문화유산과 유적','HERITAGE'),
    'street':('시장과 골목','MARKETS & STREETS'),
    'coast':('동해안과 항구','COAST'),
    'landscape':('숲·호반·하천','LANDSCAPE'),
    'rides':('놀이공원과 차량 모델','RIDES & VEHICLES')}
groups=defaultdict(list)
fixed_number={s['id']:s['atlasNumber'] for s in specs if 'atlasNumber' in s}
for s in specs:
    row=by_id.get(s['id'],dict(id=s['id'],title=s['title'],asset=s['asset'],family=s['family'],status='not-rendered',error='No render run'))
    if row['status']=='rendered' and all((A.frames/row['views'][k]['file']).is_file() for k in ('day','night')):
        groups[row['family']].append(row)
face=os.getenv('GALLERY_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
bold=os.getenv('GALLERY_BOLD_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
font=lambda size,weight=False:ImageFont.truetype(bold if weight else face,size)
f_title=font(50,True);f_latin=font(16,True);f_foot=font(16);f_sub=font(24,True);f_small=font(14,True)
warm=(248,247,241);ink=(24,42,40);muted=(87,104,99);line=(214,219,210)
day=(252,234,192);dayInk=(76,55,23);night=(45,61,84);nightInk=(234,242,251)
def label(d,pos,text,f,c):
    d.text(pos,text,font=f,fill=c)
def badge(d,xy,text,bg,fg):
    x,y=xy; w=d.textlength(text,font=f_small)+20
    d.rounded_rectangle((x,y,x+w,y+29),radius=13,fill=bg)
    label(d,(x+10,y+4),text,f_small,fg)
def photo(picture,w,h):
    with Image.open(picture) as im:
        im=im.convert('RGB');im.thumbnail((w,h),Image.Resampling.LANCZOS)
        return im.copy()

W,H_MARGIN,GAP,CAPTION=1380,56,22,51
TILE_W=(W-2*H_MARGIN-GAP)//2
TILE_H=round(TILE_W*540/896)
page_rows=3
sheets=[]
num=0
for group,(kor,english) in family.items():
    items=groups[group]
    for idx in range(0,len(items),page_rows):
        chunk=items[idx:idx+page_rows];part=idx//page_rows+1;total=math.ceil(len(items)/page_rows)
        ystart=151; margin_bot=66
        H=ystart+len(chunk)*(TILE_H+CAPTION+14)+margin_bot
        canvas=Image.new('RGB',(W,H),warm)
        d=ImageDraw.Draw(canvas)
        label(d,(H_MARGIN,32),'GYEONGJU DIGITAL TWIN  /  MODEL ATLAS',f_latin,muted)
        label(d,(H_MARGIN,62),kor,f_title,ink)
        label(d,(W-357,37),f'{english}   {part:02d} / {total:02d}',f_latin,muted)
        label(d,(W-357,77),'같은 모델 · 낮과 밤의 조명',f_sub,ink)
        d.line((H_MARGIN,131,W-H_MARGIN,131),fill=line,width=2)
        for j,r in enumerate(chunk):
            y=ystart+j*(TILE_H+CAPTION+14)
            label(d,(H_MARGIN,y+2),r['title'],f_sub,ink)
            if r['id'] not in fixed_number:num+=1
            serial=fixed_number.get(r['id'],num)
            label(d,(W-H_MARGIN-108,y+10),f'GJ #{serial:03d}',f_small,muted)
            for side,mode in enumerate(('day','night')):
                x=H_MARGIN+side*(TILE_W+GAP);ty=y+CAPTION
                im=photo(A.frames/r['views'][mode]['file'],TILE_W,TILE_H)
                canvas.paste(im,(x+(TILE_W-im.width)//2,ty+(TILE_H-im.height)//2))
                badge(d,(x+14,ty+13),'01  주간' if mode=='day' else '02  야간',day if mode=='day' else night,dayInk if mode=='day' else nightInk)
                d.rectangle((x,ty,x+TILE_W-1,ty+TILE_H-1),outline=(217,224,218),width=1)

        d.line((H_MARGIN,H-61,W-H_MARGIN,H-61),fill=line,width=2)
        label(d,(H_MARGIN,H-49),'작업용 모델 렌더 · 고정 스튜디오 조명 · 실제 사진과 운영 화면 아님',f_foot,muted)
        label(d,(W-H_MARGIN-118,H-49),A.date,f_latin,muted)
        sheet=A.out/f'{group}-{part:02d}.webp'
        canvas.save(sheet,format='WEBP',quality=77,method=5)
        sheets.append((group,sheet,chunk))

def local(path):
    return os.path.relpath(path.resolve(),A.index.parent.resolve()).replace(os.sep,'/')

completed={r['id'] for group,p,part in sheets for r in part}
missing=[x for x in specs if x['id'] not in completed]
text=[
 '# 경주 디지털 트윈 | 시설 낮·밤 장면집',
 '',
 f'{A.date} 촬영분. **{len(completed)}개 모델·구간의 낮/밤 {2*len(completed)}컷**, 분야별 판 {len(sheets)}장을 묶었다.',
 '',
 '저장소의 GLB를 실제 Chromium·Three.js에서 열어 같은 카메라로 밝은 환경과 야간 환경을 각각 그렸다. 배경과 조명은 형태 비교를 위한 고정 스튜디오다. 실제 사진, 현장 측량, 운영 페이지의 실제 날씨·광원·개장 시간은 아니다. 시설에서 모아 보여주는 별동은 한 판에 포함될 수 있다.',
 '',
 '## 두 시간대의 대표 장면',
 '']
for g,p,part in sheets:
 if g=='education' or (g=='heritage' and p.stem.endswith('-01')):
    title=family[g][0]
    text.extend([f'[![{title}: 낮·밤 모델 렌더 편집판]({local(p)})]({local(p)})',''])
text.extend(['## 전체 판과 시설 찾아보기','','| 분야 | 판 | 포함 시설 |','| --- | --- | --- |'])
for g,p,part in sheets:
    title=family[g][0]; entries=' · '.join(r['title'] for r in part)
    text.append(f'| {title} | [{p.stem}]({local(p)}) | {entries} |')
text.extend(['','## 촬영 제한',''])
if missing:
  for x in missing:
      reason=by_id.get(x['id'],{}).get('error','')
      why='현재 촬영본 입력에 GLB가 없음' if 'ENOENT' in reason else ('로컬 파일로 브라우저에 표시하지 못해 제외' if reason else '이번 촬영에서는 제외')
      text.append(f"- **{x['title']}**: {why}.")
else:text.append('선정한 입력 GLB는 모두 실제로 열었다. 모든 시내 시설의 현황을 담은 전수 조사는 아니다.')
text.extend(['',
 '- 장애물·도로·해안·시장 내부 같은 런타임 합성은 장소별 실제 뷰어 검수 문서를 따로 참조한다. 단독 렌더에서 보인다는 사실만으로 사이트에 등록되었다거나 특정 운영 게이트를 통과했다고 판단하지 않는다.',
 '- 식생, 수면, 해안선은 각 GLB의 정적 상태다. 보기 용도의 앞뒷면과 범위는 실제 측량과 다를 수 있다.',
 '',
 '## 재현과 검증',
 '',
 f'- [촬영 목록]({local(A.manifest)}) · [자산 SHA-256, 컷별 해시 및 WebGL 메트릭]({local(A.provenance)})',
 '- 기본 앱이 아니라 로컬 촬영 엔트리에서 GLTFLoader + MeshoptDecoder로 실제 메시를 불러왔다. 무응답, 빈 화면, GLSL 오류, 낮·밤 동일 바이트는 실패로 처리한다. 보고서의 삼각형·드로 호출은 이 오프라인 도구 범위이며 운영 FPS는 아니다.',
 '- [기존 모델·공개 범위 색인](NIGHT-LOCATION-INDEX-20261127.ko.md) · [상세 개발기](DEVLOG.ko.md)',
 ''])
A.index.parent.mkdir(parents=True,exist_ok=True);A.index.write_text('\n'.join(text))
for r in png['rows']:
    if r['status']!='rendered':
        r['error']='asset missing' if 'ENOENT' in r.get('error','') else 'renderer failed or empty'
A.provenance.parent.mkdir(parents=True,exist_ok=True)
A.provenance.write_text(json.dumps(dict(browser=png['browser'],work='studio setup; same camera per day/night pair',confirmed=len(completed),rows=png['rows']),ensure_ascii=False,indent=2)+'\n')
print(len(completed),'items',len(sheets),'sheets',len(missing),'excluded')
