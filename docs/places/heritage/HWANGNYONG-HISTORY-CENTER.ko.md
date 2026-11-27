# 황룡사 역사문화관: 현존 전시관 공개 외관

경주시 **임해로 64-19**에 있는 현대의 황룡사 역사문화관이다. 이름이 비슷한 사적 황룡사지와 혼동하지 않도록 웹에 ‘현 황룡사 역사문화관’으로 설명했다. 황룡사 전체, 사라진 구층목탑, 실내 전시 모형을 실제 건축물로 재현하지 않았다.

## 외관 근거와 범위

- [경주시 조례, 제2조의2](https://www.law.go.kr/LSW/ordinInfoP.do?ordinSeq=1925499)는 임해로 64-19로 위치를 명시한다. [경주시 문화관광 안내](https://search.gyeongju.go.kr/tour/page.do?area_uid=55&cmd=2&code_uid=1012&listType=&mnu_uid=4716&pageNo=5&sortKwd=&srchKwd=)는 이 현대 전시관이 지상 2층으로 2016년 11월 개관한 별도 시설이라고 확인한다.
- [한국관광공사 공개 모습](https://access.visitkorea.or.kr/ms/detail.do?cotId=dac403db-de69-48b2-a74a-39fff84cf543)의 정면·외부 전경 사진으로 낮은 목조 출입 처마, 현판, 석재 기단, 목재 상층, 옆의 청록 유리 외벽, 여러 기와지붕의 높이 관계를 파악했다. 실내 사진을 모델에 사용하지 않았다. 유리는 실내가 보이지 않는 외장 셸이다.
- [OpenStreetMap Way 1421035189 v1](https://www.openstreetmap.org/way/1421035189/history)의 6개 좌표를 변환해 L자 외곽을 모델에 보존했다. x/y 투영 방향 범위로 43.29 × 65.93m이고 지도 폴리곤 면적 약 2,281.23m²이다. 이는 관람관의 공인 건축면적이나 연면적이 아니다. [공개 Esri 지도 영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206170/450350)으로 큰 남서쪽 지붕, 낮은 연결 지붕 및 북쪽 상부 모습, 정면 포장 위치를 교차 확인했다. 세부 높이·처마 각도·수목의 가지 등은 사진 비례로 추정했다.
- 사적의 원래 건축과 소실에 대해서는 [국가유산청 황룡사지](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700060000)와 [국립문화유산연구원 황룡사 해설](https://portal.nrich.go.kr/kor/page.do?menuIdx=1217)을 참조했다. 이 건물에 천년 전 사찰이나 목탑의 가상 모델을 합치지 않았다.
- 마당은 사진으로 확인되는 외부 현판 앞 약 17×19m의 포장과 짧은 유도색 띠만 표현한다. 실제 경로, 개방 상태, 조망시설 운영, 내부·관리 동선과 뒷마당은 제공하지 않는다. 건물 및 정면은 기존 Copernicus DSM에 맞춘 시각용 배치다. 지형 격자, 기존 취급 높이, 비행 충돌체, 다른 장소는 바꾸지 않았다.
- 지도와 사진은 외관 판독에만 사용했다. 원본 사진/지도 타일은 저장소나 텍스처에 포함하지 않았다. OSM 기여자, ODbL 1.0: [크레디트](https://www.openstreetmap.org/copyright).

## 모델 및 검증

- [편집 가능한 Blender 파일](../../../models/gyeongju-night-facilities-07.blend)을 미터 단위 로컬 원점과 편집 컬렉션으로 제공한다. `coordinate_origin_world_metres`에 월드 오프셋을 남겼다. 월드 GLB는 이 오프셋과 킬로미터 단위를 이미 쓴다. Noto Serif CJK 가독성을 사용해 현판을 실제 문자 메쉬로 바꿔 저장했으므로 런타임 폰트 다운로드가 없다. Blender 단독 렌더의 배경 DSM과 광원은 웹에 포함하지 않는다.
- [실제 Cycles 전체](../../renders/hwangnyong-history-center-overview.jpg), [실제 Cycles 정면](../../renders/hwangnyong-history-center-front.jpg), [실제 Chromium WebGL 캡처](../../renders/hwangnyong-history-center-browser.jpg).
- Vite는 장소 JSON 및 GLB가 모두 있으면 `hwangnyong-history-center`를 등록한다. 도시 첫 화면 다음 백그라운드에서 읽으며, 외관용 그림자 설정 외 다른 장소의 설정은 바꾸지 않는다. 단위 테스트는 OSM의 6개 좌표와 GLB 좌표를 비교하고, 압축 이후 현판·처마·정면 포장과 건물 외관이 남아 있는지 검사한다. HTTP와 실제 Chromium에서 마운트도 확인했다. 원격 배포 확인은 아니다.

```sh
blender -b --python-exit-code 1 --python scripts/build-hwangnyong-history-center.py -- /tmp/hwangnyong --render
npx --no-install gltfpack -i /tmp/hwangnyong/hwangnyong-history-center.glb \
  -o assets/hwangnyong-history-center.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/hwangnyong-history-center.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=/tmp/hwangnyong-web node tests/browser-hwangnyong-history-center.ts
```
