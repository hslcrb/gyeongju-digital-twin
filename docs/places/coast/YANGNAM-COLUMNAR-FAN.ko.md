# 경주 양남 부채꼴 주상절리 · 공개 노출암

읍천 국가지질공원의 부채꼴 노출부를 재현한 경관 모형이다. 바다 쪽으로 여러 방향을 향하는 기둥을 평판 표면의 선이나 같은 각도의 육각봉으로 대체하지 않았다. 각기 다른 기울기의 실체로 만들고, 오각형·육각형이 많되 사각~팔각의 불규칙한 양 끝 단면, 작은 파단과 낮은 하단대를 만들었다. 회갈색 풍화대와 파도에 젖은 더 어두운 부분이 분리되어 있다. 수심, 조석, 이동 경로, 접근 조건, 전망대 또는 관련 시설의 내부·운영 요소는 모델링하지 않는다.

## 근거와 한계

- [국가유산청, 천연기념물 제536호 경주 양남 주상절리군](https://heritage.go.kr/heri/cul/culSelectDetail.do?ccbaAsno=0005360000000&ccbaCpno=1363705360000&ccbaCtcd=37&ccbaKdcd=16&pageNo=1_1_1_0), [경주시 지정유산 설명](https://www.gyeongju.go.kr/tour/page.do?chaNo=3889&cmd=2&mnu_uid=4799). 전반적으로 수평에 가까운 주상절리와 부채꼴 노출이 함께 발달한다. 1.7km 전체 목록이 아니라 사진 속 대표 노출 구역만 모델링했다.
- [경주시 문화관광 전망대 페이지](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=265&mnu_uid=4715), [한국관광공사 공개 항공 이미지](https://tong.visitkorea.or.kr/cms/resource/05/3083105_image2_1.png)와 [국가지질공원 공개 현장 영상](https://www.youtube.com/watch?v=4sDuWBGi0xY)을 바깥 부채 곡선, 노출암의 어두운 수면 가장자리 및 절리 방향 참고에만 사용했다. 업로드 파일이나 Blender 재질에 사진·화면 캡처를 포함하지 않는다.
- [최종문 외, 2011 추계지질과학연합학술발표회 235쪽, 한국지질자원연구원 공개 문서](https://data.kigam.re.kr/ieg/cmmn/downloadFile.do?fileName=Z1113230.PDF)는 EC-2의 화형 절리 배열, 오각형과 육각형 우세를 보고한다. 발표회의 EC-2 기준 좌표는 35.686088889, 129.475302778이다. 이것은 연구 지점이며, OSM 노출암 폴리곤의 꼭짓점이나 모형 가장자리·배치 중심과 동일하다고 보지 않았다.
- © [OpenStreetMap 기여자](https://www.openstreetmap.org/copyright), [주요 노출암 1210815300](https://www.openstreetmap.org/way/1210815300), [북측 인접 노출암 1210831785](https://www.openstreetmap.org/way/1210831785), [공개 해안선 1322778692](https://www.openstreetmap.org/way/1322778692), [인근 공개 전망대 노드 2478562998](https://www.openstreetmap.org/node/2478562998). 모형의 기준점은 노출암 폴리곤 안쪽이며, 촬영 각도·기둥 폭·길이·표고·범위는 관찰을 바탕으로 한 시각 근사다. 인접 북측 노출암은 OSM 윤곽으로 낮게만 나타냈다. 특정 열마다 현장 조사치를 적용한 것은 아니다.

## 배치

- 지리 배치: `yangnam-columnar-fan-city.blend` / `yangnam-columnar-fan-city.glb`. 월드 거리 1=1km, x=동·y=높이·−z=북. 기준점 `[23.8182403429,.001,16.2302603792]`, 상세 숫자는 `yangnam-columnar-fan-placement.json`. 로컬 편집 원본 `yangnam-columnar-fan.blend`에는 내보내지 않은 Cycles 용 정지 포말·시각용 물·조명이 별도 컬렉션으로 있다.
- 기존 `gyeongju.glb`의 거친 DSM은 공개 사진상 물과 노출암이 있는 곳을 높이 약 8.5m의 매끈한 사면으로 덮는다. 새 GLB가 로딩된 경우에만 해당 노출 구역에 한해 `경주시_전역_·_Copernicus_DSM`에 `[23.6812403429,16.0665603792,24.0452403429,16.3585603792]`를 적용한다. 바깥 경계는 배포된 기존 지역 GLB의 삼각형들을 읽어 그대로 맞췄고, 육지 깊숙한 지형은 그대로 유지한다. 기존 바다·도로에 대한 컷은 없다. 조형 아래에서 기존 수면이 보이는 것은 시각적 절개일 뿐, 수심 데이터가 아니다.
- 재생성: `python extract-yangnam-yard.py public-osm.xml outcrop.json`, `node extract-yangnam-regional-dsm.ts assets/gyeongju.glb packed-terrain.json`, `blender -b --python-exit-code 1 --python build-yangnam-fan.py -- outcrop.json packed-terrain.json out`, `gltfpack -i out/yangnam-columnar-fan-city-raw.glb -o out/yangnam-columnar-fan-city.glb -cc -kn -ke -noq`. 필요하면 Node 스크립트에서 `YANGNAM_REPO`로 Three.js가 설치된 프로젝트 디렉토리를 지정한다.
- QA는 Blender 네이티브의 닫힌 단면, 실제 방사 방향·기울기, 육지 보존과 해면 아래 시각적 절개를 검사한다. Three.js GLTFLoader + MeshoptDecoder로 최종 에셋 및 기존 베이스를 열어 이음 높이와 수면·지형의 관계를 다시 검사한다. 메시 이음 오차는 현장 형상 오차가 아니다.

[편집용 Blender 묶음의 양남 장면](../../../models/gyeongju-night-facilities-05.blend)

![양남 해안에서 본 부채꼴 바위 Cycles 렌더](../../renders/yangnam-columnar-fan-oblique.jpg)
![다각형 단면과 방사형 기둥이 맞닿은 실제 Blender 렌더](../../renders/yangnam-columnar-fan-cross-sections.jpg)

입력 형상·시각 지형 자료는 [공개 OSM에서 추린 암반](../../../data/yangnam-outcrop.odbl.json), [지역 DSM 접합용 추출](../../../data/yangnam-reference-dsm.json), [축·단면 수 검수 데이터](../../../data/yangnam-columnar-fan-axes.json.gz)에 남겼다. 실제 암석 전수 실측·수중 모델은 아니다.
