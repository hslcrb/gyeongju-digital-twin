"""Pack independently editable overnight station, heritage and civic scenes."""
import sys
from pathlib import Path
import bpy

files = list(map(Path,sys.argv[sys.argv.index('--')+1:]))
if len(files)<2:raise ValueError("Expected one or more scene .blend files, then output")
labels={'hwangseong-elementary-exterior':'황성초등학교 본관',
        'bulguk-kindergarten-exterior':'불국유치원 전체 공개 외관',
        'premium-dance-building':'프리미엄댄스학원 주소와 2층',
        'gampo-nature-coast':'감포 해안 지형·물 표면 메시',
        'gyeongju-station-exterior':'경주역 외관','donggung-wolji':'동궁과 월지','bunhwangsa':'분황사 모전석탑',
        'gyeongju-central-market-city':'중앙시장 북편','gyerim-woodland':'계림 숲길',
        'daereungwon-exterior':'대릉원 봉분·탐방로','seokguram-exterior':'석굴암 목조 보호각',
        'yangdong-gwangajeong':'양동마을 관가정','gampo-south-breakwater-lighthouse':'감포항 남방파제등대',
        'munmu-daewangam':'문무대왕릉 대왕암','gyeongju-arts-center-exterior':'경주예술의전당',
        'gameunsa-pagodas':'감은사지 동·서 삼층석탑','gyeongju-cityhall-exterior':'경주시청 본관',
        'hwarang-village-hall':'화랑마을 화랑전시관','gampo-yonggul-exterior':'전촌 용굴 외부 암반',
        'old-gyeongju-station-exterior':'경주문화관1918 옛 도심역','gyeongju-civic-stadium-exterior':'경주시민운동장',
        'bonghwangdae-exterior':'노동리 봉황대','yangnam-columnar-fan':'양남 부채꼴 주상절리',
        'bomun-mulneoul':'보문호 물너울교','bomun-donggungwon-exterior':'경주동궁원 식물원 외관',
        'bomun-stage-exterior':'보문호수상공연장','gyeongju-tower':'경주타워',
        'bomun-pavilion-exterior':'보문정 봄·가을 편집 원본',
        'solgeo-museum-exterior':'솔거미술관과 아평지 외관',
        'hwangnyong-history-center':'황룡사 역사문화관 외관',
        'east-historic-garden':'첨성대 동편 꽃정원',
        'wolseong-seokbinggo-exterior':'월성 석빙고 외부 석축·봉토',
        'songdaemal-lighthouse-exterior':'송대말 구·신등대와 암반',
        'oryu-pine-strips':'오류고아라해변의 해송 두 숲',
        'gyochon-choi-exterior':'교촌 경주 최부자댁 외관',
        'oreung-exterior':'경주 오릉 다섯 봉분과 송림',
        'hwangnyong-ruins-exterior':'황룡사지의 목탑지·중금당지 초석',
        'najeong-sand-fringe':'나정고운모래 모래와 잔풀 경계',
        'hwangseong-park-woodland':'황성공원 솔숲과 공개 갈림길',
        'gyeongju-bus-terminals-exterior':'경주 고속·시외버스터미널 외부',
        'tongiljeon-exterior':'경주 통일전 본전·석축 앞마당',
        'gyeongju-hico-exterior':'경주화백컨벤션센터 공개 외관',
        'gampo-public-market-exterior':'감포공설시장 공개 현판과 외관',
        'seocheon-left-bank':'서천 흥무공원 앞 좌안 둔치',
        'seocheon-south-extension':'서천 좌안과 연결된 남쪽 수면',
        'gyeongju-eupseong-exterior':'경주읍성 향일문·동성벽',
        'gyeongju-city-library-exterior':'경주시립도서관 현존 본관 외관',
        'jeonchon-pine-grove':'전촌해변 접지한 해송 두 숲',
        'nawon-five-story-pagoda':'경주 나원리 오층석탑',
        'gyeongju-post-office-exterior':'경주우체국 현존 황오동 청사 외관',
        'samneung-exterior':'경주 배동 삼릉 현존 봉분과 솔숲',
        'igyeondae-pavilion-exterior':'이견정 외관과 대왕암 고정 조망',
        'muyeol-royal-tomb-exterior':'태종무열왕릉 봉분·태종무열왕릉비',
        'bomun-woodland':'보문호 서쪽 호반길과 숲',
        'gyeongju-jungdo-tower-exterior':'황룡원 중도타워',
        'geumjangdae-pavilion-exterior':'금장대 복원 외관과 형산강 방향 조망',
        'bonggil-landward-sandscape':'봉길대왕암해변 모래·잔풀',
        'gyeongju-sungdeokjeon-exterior':'경주 숭덕전 본전 외관',
        'silla-science-museum-exterior':'신라역사과학관 공개 석조 정면',
        'sorabol-cultural-hall-exterior':'서라벌문화회관 현 외관',
        'hyanggyo-daeseongjeon-exterior':'경주향교 대성전 두 외부 조망',
        'gwanseong-pine-edge':'관성솔밭해변 모래와 해송',
        'gyeongju-oksan-seowon-exterior':'옥산서원 역락문·무변루',
        'hwangnam-civic-exterior':'황남동행정복지센터 현재 청사',
        'haseo-jinri-shingle':'하서 진리해변 모래와 몽돌',
        'gyeongju-lifelong-family-exterior':'경주시평생학습가족관 북성로 본관',
        'janghang-west-pagoda':'장항리사지 서 오층석탑',
        'kim-yusin-tomb-exterior':'김유신묘 외부 봉분·호석',
        'cheongun-pagodas':'천군동 동·서 삼층석탑',
        'seongdong-market-entrance':'성동시장 서편 입구',
        'gyeongju-birdpark-exterior':'경주 버드파크 외부 조형과 정면',
        'jeonchon-outer-rock-exposure':'전촌항 바깥 자연 노출 암반',
        'yongjang-pagoda':'남산 용장사곡 삼층석탑과 노출 암반',
        'hwangnam-bread-main-exterior':'황남빵 본점 현존 두 공개 앞동',
        'wise-centennial-exterior':'동국대학교 WISE캠퍼스 100주년기념관',
        'bomun-north-verge':'보문호 북안 수관과 잔풀 경계',
        'hyangdan-gate':'양동 향단의 공개 외측 대문',
        'hwangnam-sand-storefront':'황리단길 황남샌드 앞면',
        'gyeongju-sports-center-exterior':'경주국민체육센터 현재 공개 외관',
        'bomun-north-shore':'보문호 북안 원 수면의 지형 접합',
        'wonseong-tomb':'외동 원성왕릉 봉분과 난간',
        'ryomi-hanok-front':'포석로 료미 한옥 공개 외관',
        'songhwa-library-exterior-city':'충효동 송화도서관 현존 분관',
        'cheoksa-north-rock':'척사마을 북쪽의 노출 층리 암반',
        'sannae-office':'산내면 현 청사의 공개 행정동',
        'oedong-market-exterior-city':'외동공설시장 장옥의 공개 외장',
        'misil-cafe-frontage':'사정로57번길 카페 미실 공개 앞면',
        'gampo-yongoreum-plaza':'감포항 용오름광장 물결색 지표',
        'angang-office':'안강 북경주행정복지센터 현 본동',
        'yangnam-residents-hall-exterior-city':'하서리 양남면주민회관',
        'munhwa-stationery-frontage':'대릉원 옆 문화문구 공개 골목',
        'danseok-hill-wood-edge':'화랑의 언덕 남쪽 초지 수관',
        'gampo-office':'감포읍 현 행정복지센터 외관',
        'najeong-camp-info-exterior-city':'나정 캠핑장 공개 안내실',
        'gampo-barada-frontage':'감포로 바라다 공개 끝벽',
        'bukcheon-flower-verge':'북천 초여름 알천북로 큰금계국 비탈',
        'geunhwa-public-chevron':'근화여중 공개 외피의 흰 V자 부재',
        'bulguksa-terrain-seam-editable':'불국사 경내 이음 색·법선 편집 원본',
        'hwangnam-jjondeugi-sign':'포석로 황남쫀드기 흰 입체 현판',
        'terminal-crossing-paint':'시외터미널 남쪽 강변로의 확인된 흰 도색',
        'bulguk-kindergarten-southwest':'불국유치원 서남쪽 곡면 창',
        'cheonbuk-community-exterior':'천북면 주민자치센터 도로 대조 외관',
        'wooyang-museum-exterior':'우양미술관 보문 공개 정면',
        'toham-woody-slope':'조항산 수목경관숲 관목과 초지'}
bpy.ops.wm.read_factory_settings(use_empty=True)
empty=bpy.context.scene
all_scenes=[]
for i,file in enumerate(files[:-1],1):
    label=f"{i:02d} {labels.get(file.stem,file.stem)}"
    with bpy.data.libraries.load(str(file.resolve()),link=False) as (src,dst):
        if len(src.scenes)!=1:raise ValueError((file,src.scenes))
        dst.scenes=src.scenes
    scene=dst.scenes[0]
    scene.name=label
    assert any(o.type=='MESH' for o in scene.objects),label
    scene['Scope']='Editable visual reconstruction; consult night progress and each scene source notes.'
    all_scenes.append(scene)
bpy.context.window.scene=all_scenes[min(1,len(all_scenes)-1)]
bpy.data.scenes.remove(empty)
bpy.ops.file.pack_all()
for name in ('scenes','collections','objects','meshes','materials','images','worlds'):
    assert not any(o.library for o in getattr(bpy.data,name)),name
outfile=files[-1].resolve()
outfile.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(outfile),compress=True)
print('Packed',[(scene.name,sum(o.type=='MESH' for o in scene.objects)) for scene in all_scenes])
