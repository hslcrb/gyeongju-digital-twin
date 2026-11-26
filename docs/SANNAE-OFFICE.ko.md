# 산내면행정복지센터: 문복로 1822 현 행정동의 공개 정면

경주시 산내면 의곡리 182-5(도로명 문복로 1822)의 현 행정복지센터 중 공개 정면이 확인되는 **2층 행정동**만 만든 것이다. 옛 의곡2길의 시설, 같은 단지의 3층 복지동, 맞은편 아하센터는 별개다. 민원창구·실내·뒷면 시설·사유지·운영·출입 경로·주차장·보안 장치·옥외기기는 모델링하지 않았다. 시 제공 사진 속 인물, 임시 전광판 준공식 문구, 시의 원본 로고도 배포하지 않는다.

## 근거와 지오리퍼런스

- 경주시 [산내면 일반현황](https://www.gyeongju.go.kr/village/sannae/page.do?mnu_uid=525)과 [공식 위치 페이지](https://www.gyeongju.go.kr/village/sannae/page.do?mnu_uid=527)는 문복로 1822와 의곡리 182-5를 표시한다. 공개 위치 페이지의 지도 점(35.7557870, 129.044070)은 단지 위치를 나타내고, 본 건물의 중심은 아니다.
- [경주시의 공식 준공 기록](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&pageNo=262&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=174344&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=&srchEnable=1&srchKeyword=&srchSDate=&srchVoteType=-1&step=258), [경주시 공개 준공 정면 사진](https://www.gyeongju.go.kr/upload/board/board_1334/bod_174344/7F7E2334956341C08D5CAC6FF7359127.jpg), [준공식의 공개 참고 사진](https://www.newsis.com/view/NISX20191024_0000809160), [2019 청사 이전 공지](https://gyeongju.go.kr/village/angang/page.do?mnu_uid=378&pageNo=5&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=167961&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258)을 근거로 삼았다. 정면 석재 격자, 중앙 캐노피와 위쪽 창, 좌측 넓은 창군과 우측 좁은 세로창, 어두운 사면 지붕을 구분해 제작했다. 준공 사진 밖의 세부 창 치수·간격·색은 비례 근사, 지붕의 높이는 전문 실측이 아니다. 양 옆·뒷면은 윤곽을 닫기만 하고 미확인 창이나 출입구는 넣지 않았다.
- [OSM way 175377159](https://www.openstreetmap.org/way/175377159)는 의곡2길 5로 되어 있어 현 위치에 사용하지 않았다. 현 건물에 맞는 별도 OSM 건물 폴리곤을 확인하지 못했다. [북향 Esri 항공 z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103159/225039)에서 공식 지도 점 동쪽의 가로로 긴 어두운 지붕을 판독했다. 연결된 동쪽 복지동과 별개로 판독한 픽셀 네 점은 (20.7,152.7), (104.2,162.1), (98.9,198.9), (15.1,189.4)이고 행정동 중심 35.75577761°N, 129.04435726°E이다. 41.38×17.98m는 처마 기준 모델 폭·길이 근사, 외벽 약 38.95×15.82m는 안쪽으로 조정한 모델값이다. 지번·건물 분리는 확인했으나 측량이나 준공 도면과 동일한 데이터는 아니다.
- 현재 배포의 지역 DSM assets/gyeongju.glb Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd와 동일한 파일에서 삼각형을 디코드했다. 건물 중심 385.360, 외벽 네 모서리 384.800–385.921, 기단 상면의 건물 기준 385.991은 도시 뷰어 표시 높이이지 현장 표고가 아니다. 외벽 바로 아래에서만 모서리별 높이와 자연스럽게 이어지도록 맞췄으며 DSM·주변 도로·숲·광장의 수정·덮기·삭제는 없다. 건물 대상 투영 삼각형 겹침과 도시 소스 소유권 후보는 0, 로컬 도시 비교와 달리 지역 DSM은 배포와 동일한 바이트다.

## 편집·검수

- models/sannae-office.blend: 전면 돌 외장, 어두운 불투명 창, 창틀, 캐노피, 지붕과 공개 현판 글자를 편집할 수 있는 모델. 표기는 일반 글자로 다시 그렸고 로고·사진은 넣지 않았다. 이름판은 Noto Serif CJK를 이용해 원본 사진과 별개로 문자 메시를 생성했다. 구동하지 않는 닫힌 표면이며 GLB에는 조명·사람·외부 URI·독립 지면이 없다.
- assets/sannae-office.glb: world-space Meshopt, 175976B, 24,478개 삼각형, 18개 재료이며 draw call은 51 → 18이다. 실제 Cycles 2컷과 WebGL 캡처는 docs/renders/sannae-office-{front,portico,browser}.jpg. Chromium의 ?place=sannae-office는 전용 모델 요청 1건·선택·로드 레이어를 검증한다. Node는 현재 위치가 아닌 이전 OSM 건물 방지, 항공 좌표·DSM 기단·삭제 없는 범위, 두 층의 창·중앙 유리·좌우 입면의 불투명 표면을 실제 버퍼와 레이로 검증한다.

```sh
python scripts/derive-sannae-office.py /path/osm.xml /path/official-map.html data/sannae-office.json
node scripts/inspect-sannae-context.mjs assets data/sannae-context.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-sannae-office.py -- out/sannae --render
python scripts/prepare-sannae-place.py out/sannae/grade.json src/sannae-office-place.json
node_modules/.bin/gltfpack -i out/sannae/sannae-office.glb -o assets/sannae-office.glb -cc -vp 16 -vn 10 -km
node --test tests/sannae-office.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-sannae-office.mjs
```
