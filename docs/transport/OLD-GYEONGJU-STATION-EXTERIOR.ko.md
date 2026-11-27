# 경주문화관1918 외관 | 원화로의 옛 경주역

경주시 원화로 266의 옛 도심 경주역을 현재의 공공 문화공간으로 표현했다. 건천읍에 있고 KTX가 서는 현 경주역은 별도의 자산과 장소다. [경주시 기록](https://www.gyeongju.go.kr/webzine/GJstory/vol150/html/sub1-1.html)은 1918년에 철도 영업을 시작한 역이 2021년 12월 폐역 후 건물을 보존한다고 밝힌다. [경주시의 재활용 기록](https://www.gyeongju.go.kr/webzine/GJstory/vol158/html/post/2813.html)에 따르면 기존 역사는 2022년 12월 경주문화관1918로 다시 열렸다. 1918은 노선의 영업 개시를 기리는 숫자이지, 현존 외벽과 지붕의 준공 연도를 나타낸 것이 아니다.

![동쪽의 역사 건물을 서쪽 공공 광장에서 바라본 Blender 이미지](../renders/old-gyeongju-station-exterior.jpg)

## 보존 건물과 문화 공간의 흔적을 구별

- [경주시 2026년 2월 소개와 외관 사진](https://gyeongju.go.kr/tour/page.do?mnu_uid=4237)에서 넓은 잔디 앞의 붉은 벽돌, 중앙의 구부러진 기와, 밝은 돌 포치와 유리면, ‘(구) 경주역’ 현판이 여전히 보인다. 같은 이름을 글자 메시로 넣고, 양옆의 낮은 부속 지붕과 도로 쪽 높은 지붕의 층위를 따로 만들었다. 기존 철도역의 현판과 지금의 문화시설 이름이 함께 남는 관계를 유지한다.
- 시설의 지도 바닥은 [OSM way 560878472](https://www.openstreetmap.org/way/560878472)에서 가져왔다. 역사 본체의 스냅샷 태그에도 폐철도역과 문화시설 용도가 함께 기록되어 있다. 축 방향 모델 바닥 외곽 상자는 96.64 × 23.96m이다. 지붕 물매, 부속동과 창문의 분할, 재료와 벽돌 단위는 사진에 따른 근사이며 정확한 실측·복구 설계가 아니다.
- [경주시 잔디광장 조성 기록](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=79&pageOrder=0&pagePrvNxt=1&parm_bod_uid=255856)과 [한국관광공사 자료, 2026-11-13 수정](https://access.visitkorea.or.kr/ms/detail.do?cotId=3a76aca4-7645-4ed0-8977-9545c1cd01b7)에서 문화 공간으로 이용하는 앞 광장을 확인했다. 광장의 공개 항공영상([Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer))에서 초록 구역의 외곽만 대략 추적했다. 옛 아스팔트 면이나 예전 선로 운영을 현재로 표현하지 않고, 현재 전시 일정과 실내 시설은 복원하지 않았다. 원본 사진·이미지는 GLB 재질에 넣지 않았다.

![OSM 지붕과 앞 잔디광장의 관계를 살핀 조감 Blender 이미지](../renders/old-gyeongju-station-aerial.jpg)

## 접지와 검수

좌표는 `[129.21793182, 35.84440158]`, 기존 경주 모델의 동·북 방향 `[625.605, 1378.212]` m다. 전면 광장과 건축 바닥은 도심 지형 메시에서 높이를 샘플링했고, 지표 표현상 높이는 실제 측량값이 아니다. `old-gyeongju-station-focus`가 외부 장소의 기준 노드이다. Cycles에서 정면과 조감 구도를 렌더링하고, Three.js에서 실제 압축 GLB를 디코딩해 지리 기준점·외관 구성·입체 범위·이미지 의존성 없음을 확인했다. 통합하지 않은 도심 프록시나 운영 사이트는 이 검수에 포함하지 않았다.

공개 지도 좌표·태그에는 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 스냅샷 해시와 참고 링크는 `data/old-gyeongju-station-exterior.json`에 기록한다.

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-old-gyeongju-station-exterior.py -- \
  --repo . --source data/old-gyeongju-station-exterior.json --terrain out/world-editable/city-detail.glb \
  --out out --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
npx --no-install gltfpack -i out/old-gyeongju-station-exterior.glb -o assets/old-gyeongju-station-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/old-gyeongju-station-exterior-metrics.json data/
node --test tests/old-gyeongju-station-exterior.test.mts
blender -b out/old-gyeongju-station-exterior.blend -P scripts/render-old-gyeongju-station-exterior.py -- \
 --terrain out/world-editable/city-detail.glb --metrics data/old-gyeongju-station-exterior-metrics.json --out docs/renders
```

도심 GLB 안에는 예전 OSM 스냅샷에 따라 같은 역사 외곽을 단순 건물로 만든 메시가 있었다. 새 외관이 들어오면 정확히 이 구획에 겹치는 기존 벽·지붕만 제외한다. 스냅샷의 건물 외곽과 설정한 월드 창을 교차해 인접 건물은 해당 창과 겹치지 않음을 확인했다. 같은 도심의 도로와 땅은 그대로이고, 현 KTX 경주역의 모델은 다른 지점이다.
