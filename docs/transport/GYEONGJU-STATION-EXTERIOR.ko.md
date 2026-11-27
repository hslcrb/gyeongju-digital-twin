# 경주역 외관: 건천읍 KTX 역사

경주 전체 모델에서 쓰던 사각 역사 개념 메시를 바꿨다. 대상은 건천읍의 고속철도 역사이며 성동동의 옛 도심 경주역 건물이 아니다. [철도산업정보센터가 전한 코레일 안내](https://www.kric.go.kr/jsp/board/portal/sub01/railNewsDetail.jsp?p_id1=M01060101&p_id2=544597&p_id3=2023.12.28)에 따르면 신경주역은 2023년 12월 28일 경주역으로 이름을 바꿨다. 외관에서도 지금 이름인 ‘경주역 / Gyeongju Station’을 사용했다.

![경주역 광장 쪽 외관의 Blender 검수](../renders/gyeongju-station-exterior.jpg)

## 사진과 지도에서 읽은 것

- [코레일 철도소식 2025년 공개 사진](https://korailstory.com/page/vol10/15.html)으로 이름판과 유리 격자면, 넓은 계단, 얕은 기와형 출입 캐노피를 확인했다. 행사를 위해 일시 배치한 조형물은 영구 외관처럼 넣지 않았다.
- [포스코A&C 설계 소개](https://www.poscoanc.com/common/pdf/POSCO_BROCHURE_COMPLEX.pdf) 및 [2023년 역명 변경 당시 외관 사진](https://www.fnnews.com/news/202312270740166808)을 기준으로, 윗지붕에 반복되는 파형·능선과 아래로 드러난 삼각 강재, 은회색 철골과 청록 유리를 구분했다. 지붕 면, 트러스, 수직·사선 지지대와 창 틀은 사진 텍스처 대신 각각 입체 메시다.
- [OpenStreetMap 역사 외곽 way 175745978](https://www.openstreetmap.org/way/175745978)을 사용했다. 장축 기준 약 347 × 83 m의 전체 역사 외곽으로, 유리 현관만의 범위가 아니다. 북동쪽 광장 전면 방향과 중앙 파형 지붕·외부 날개 두 덮개의 상관 위치를 [World Imagery 공개 항공영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)으로 교차 확인했다. OSM 좌표는 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 원본 사진·영상은 결괏값에 재게시하지 않았다.

사진은 모양을 판단하는 근거이지 설계도나 현재 실측이 아니다. 기하학적 높이, 패널 간격, 반복 지붕 수, 측·후면의 재질과 외부 날개 세부는 근사다. 층별 실내, 운영 구역, 승강장 내부는 이 작업의 범위가 아니다.

## 통합·검수

역사 중심 좌표는 기존 ‘station’ 위치와 일치하고, 웹 상세 에셋에는 독립 기준 노드 `gyeongju-station-exterior-focus`를 두었다. 모델을 불러왔을 때만 기존 ‘경주역 역동 개념’과 ‘경주역 지붕 개념’을 숨기므로 로드가 실패할 때 역사가 사라지지 않는다. Blender 작업 파일에서 편집한 도시 배치와 Three.js 로더에서 확인한 GLB 좌표·메시를 비교했다.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-gyeongju-station-exterior.py -- \
  --repo . --source data/gyeongju-station-exterior.json \
  --terrain out/world-editable/gyeongju.glb --out out \
  --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
npx --no-install gltfpack -i out/gyeongju-station-exterior.glb -o assets/gyeongju-station-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/gyeongju-station-exterior-metrics.json data/
node --test tests/gyeongju-station-exterior.test.mts
blender -b out/gyeongju-station-exterior.blend -P scripts/render-gyeongju-station-exterior.py -- \
  --metrics data/gyeongju-station-exterior-metrics.json --terrain out/world-editable/gyeongju.glb \
  --out docs/renders/gyeongju-station-exterior.jpg
```
