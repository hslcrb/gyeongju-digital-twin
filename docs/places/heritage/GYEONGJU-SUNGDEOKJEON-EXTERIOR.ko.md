# 경주 오릉 숭덕전 본전 공개 외관

경주시 탑동 77의 **숭덕전 본전(崇德殿)** 한 동만 작업했다. 신라 시조 박혁거세를 기리는 조선시대 제전이며, 오릉의 기존 봉분 다섯 기나 인왕동 숭혜전이 아니다. 현존 공개 외형의 정면 세 칸, 측면 두 칸, 맞배지붕, 붉은 기둥·녹색 문과 작은 화강석 기단을 구현했다. 부속 건물, 홍살문·영숭문·숙경문, 의례·생활, 경내 통행·내부·보관물 등은 재현하지 않았다. 출입 가능한 실내가 없는 폐쇄 외피다.

## 사진에서 본전과 문을 구분한 방법

- [국가유산청 숭덕전 지정 자료](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=3413702540000&pageNo=1_1_1_1) 및 [경상북도 지정유산 설명](https://www.gb.go.kr/Main/open_contents/section/art/page.do?cmd=2&id=001321&mnu_uid=15676)으로 소재지, 정면 3칸·측면 2칸 맞배집 및 기존 부속 문과 본전을 구분했다. 경북 자료는 1429년 창건과 1735년 수리를 기록한다. 이를 지금 목재의 연대나 초기 건물 원형으로 단정하지 않았다.
- 경주시 공개 [숭덕전 사진 1](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=5339&mnu_uid=2421&pageNo=1), [사진 2](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=5340&mnu_uid=2421&pageNo=1)는 홍살문과 무늬가 있는 삼문이므로 본전에 적용하지 않았다. 본전의 목재 녹색 세 문, 붉은 기둥, 국부 단청과 현판은 [경주신문 공개 본전 사진](https://www.gjnews.com/news/view.php?idx=32356)과 [내삼문 구분 사진](https://dapsa.kr/blog/?p=60743)으로 대조했다. 이름이 넓은 행정 또는 사진 제목만으로 건물 모양을 선택하지 않았다. 단청의 부재별 문양과 세부 색·기와· 높이는 시각 근사이며 사진이나 서체 탁본은 번들에 없다.
- [OpenStreetMap 명칭 점 N4393043890](https://www.openstreetmap.org/node/4393043890)이 가리키는 지점은 동쪽 삼문 윤곽 [W1430297524](https://www.openstreetmap.org/way/1430297524)에 걸친다. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) 북향 항공 및 공개 사진의 마당과 건물 관계를 대조해 점에서 약 20.26m 서쪽 [W1430297522 v1](https://www.openstreetmap.org/way/1430297522)을 본전으로 해석했다. 따라서 위치는 항공·OSM·공개 사진에 근거한 식별이며 도면이나 측량이 아니다. 동향 입면과 4점 윤곽 약 12.44×7.62m를 월드에 옮겼다. 항공 타일 및 공개 사진 원본은 배포하지 않는다.
- 기존 배포 지역 `gyeongju.glb` Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd` Copernicus DSM 두 면을 읽어, 지역 표시 지형 중심 81.240824m와 각 꼭짓점을 해석했다. 기단 바닥은 각 지면보다 0.19m 아래 시작하고 앞의 얕은 석재 단은 사진에 나타난 범위로만 제한했다. 현장 표고·단수 측정치가 아니다.
- 로컬 기존 오릉·도로·도시 GLB의 원본 삼각형과 보수적 외곽 `14×9.1m`을 대조해 투영 교차 0. 오릉 나무 인스턴스는 여유 4m를 더한 사각형으로 비교해 최소 37.8m 떨어진다. 도시 상세 OSM 원본에서도 소유자 후보가 없다. 기존 오릉 GLB 바이트, 숲·화단, 월드 지면·도로·충돌 규칙을 수정하지 않았다.

## 원본과 검증

한옥 외장 부재를 20개 편집 가능 오브젝트로 만들었다. 바깥쪽 녹색 문은 판재와 맞댄 줄눈 및 쇠고리를 표현하고 내부면은 생략했다. 별도 텍스처 없이 기와 줄·마감 수막새와 드러난 서까래를 실제 메시로 제작했다. 편액은 외부 사진에 적힌 명칭을 현대 공개 글꼴로 새로 윤곽화했다. 웹의 렌더용 미리보기 지형과 조명은 원본 Blender에만 둔다. Meshopt로 재질별 44→23 드로우를 만들고 동일 32,430삼각형을 유지한다.

```sh
python scripts/derive-sungdeokjeon.py historic-public.osm data/gyeongju-sungdeokjeon-exterior.json
node scripts/inspect-sungdeokjeon-context.ts assets data/gyeongju-sungdeokjeon-context.json
python scripts/prepare-sungdeokjeon-place.py src/gyeongju-sungdeokjeon-exterior-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-sungdeokjeon.py -- build-sungdeokjeon --render
gltfpack -i build-sungdeokjeon/gyeongju-sungdeokjeon-exterior.glb -o assets/gyeongju-sungdeokjeon-exterior.glb -cc -vp 16 -vn 10 -km
node --test tests/gyeongju-sungdeokjeon-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-sungdeokjeon node tests/browser-gyeongju-sungdeokjeon-exterior.ts
```

Blender 생성기에서 필요하면 공개 Noto Serif CJK 폰트를 `--font`로 지정한다. 실제 앱 `?place=sungdeokjeon`과 기존 `?place=oreung-mounds`, 외관 전체와 단청·세 문 정면의 Cycles 두 각도를 검수했다. 범위와 색은 공개 사진 기반이며 현재의 출입을 안내하지 않는다.

[14회차 편집용 원본의 숭덕전 장면](../../../models/gyeongju-night-facilities-14.blend)

| 공개 전경 · Blender Cycles | 본전 정면 · Blender Cycles |
| --- | --- |
| ![숭덕전 정면과 기존 지형](../../renders/gyeongju-sungdeokjeon-exterior-overview.jpg) | ![붉은 기둥 세 칸과 지붕](../../renders/gyeongju-sungdeokjeon-exterior-facade.jpg) |

[오릉과 별도 장소로 선택한 실제 Chromium 화면](../../renders/gyeongju-sungdeokjeon-exterior-browser.jpg).
