# 경주타워 · 경주엑스포대공원 공개 외관

황룡사 구층목탑 실루엣이 외피를 관통하도록 구성했다. 청록 유리에 검은 탑 이미지를 칠한 것이 아니다. 양쪽 커튼월 면을 탑의 아홉 처마 윤곽에 맞춰 따로 쪼개고, 실제 깊이를 갖는 절개면을 내보냈다. 실루엣 가운데로 하늘과 바깥 경관이 보인다. 사방의 유리 격자, 외부 기단과 짧은 바깥 포장만 모델링했다. 건물 내부 층, 동선, 작동 장치, 외부인 출입 여부 또는 실시설계는 재현하지 않는다.

## 근거

- [경주시 문화관광](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4865), [매거진 경주, 엑스포대공원](https://www.gyeongju.go.kr/webzine/GJstory/vol151/html/sub1-2.html), [경상북도문화관광공사 공원 공식 리플릿](https://www.gtc.co.kr/resources/templates/front/assets/file/leaflet.pdf): 82m 높이, 황룡사 구층목탑을 음각으로 구현한 외관. 다른 위치의 경주월드 드라켄 또는 황룡원이 아니다.
- [경상북도 건축여행 SEA, 경주타워](https://spaceexperience.kr/project/gyeongju-tower/)는 비움을 중심에 둔 설계 의도와 **이타미 준(유동룡)**을 소개한다. [공개 정면·항공 영상 사진](https://www.nocutnews.co.kr/news/5678314)과 [공개 사선 항공 이미지](https://www.kkday.com/ko/product/116340)에서 절개 면이 바깥에서 보이는 각도와 외피 비례·유리색을 참고했다. 사진을 텍스처로 넣지 않고 독자적인 모델링·재질로 구현했다.
- © [OpenStreetMap 기여자](https://www.openstreetmap.org/copyright), [건물 및 기단 범위 566064609](https://www.openstreetmap.org/way/566064609). 중심 35.8314235°N, 129.289294°E; 네 주요 꼭짓점이 만드는 전체 외부 범위는 약 47m 폭이다. 기단을 제외한 유리 몸체의 38.4m 폭, 31.4m 깊이, 2.30° 근사 방향과 처마의 높이·움직임은 공개 사진의 비례 및 지도에 따른 모델 추정이며 공식 시공 치수가 아니다. 높이 82m만 공식 공개 치수로 적용했다.

## 사용과 지형 이음

- `gyeongju-tower.blend`는 미터 단위 Blender 편집 원본으로 렌더용 별도 공원 배경을 포함한다. `gyeongju-tower-city.blend`와 `gyeongju-tower-city.glb`는 배포용 좌표, 외피·바깥 기단·포장·터 접합만 포함한다. 1월드 단위=1km, x=동·y=높이·−z=북.
- 이 위치는 기존 지역 거친 DSM 중앙에서 약 238m **프로젝트 시각 고도**다. 공식 건물 지표 고도와 혼동하지 않는다. DSM이 중심부에서 수m 기울어 있는 관계로 기단에 닿는 부분만 평평하게 하고 기존 경계 팩의 면과 매끄럽게 접합했다.
- 배포 에셋을 렌더 준비한 경우에만 `gyeongju.glb`의 `경주시_전역_·_Copernicus_DSM`에 `[7.0321307242, .0300675980, 7.1001307242, .0980675980]` 절개 창을 적용한다. 기단 근처 ±34m. 도로, 바다, 다른 시설 또는 임의 프록시는 마스킹하지 않는다. 원래 자산에서 별도의 경주타워 프록시는 확인되지 않았다. 상세 초점과 카메라 예제는 `gyeongju-tower-placement.json`.
- 재현: 프로젝트 Three.js를 이용해 `node extract-tower-dsm.ts assets/gyeongju.glb packed-terrain.json`, 이후 `blender -b --python-exit-code 1 --python build-gyeongju-tower.py -- packed-terrain.json out`과 `gltfpack -i out/gyeongju-tower-city-raw.glb -o out/gyeongju-tower-city.glb -cc -kn -ke -noq`. `TOWER_REPO`로 Three.js가 설치된 프로젝트 디렉토리 지정 가능. Blender의 Cycles 프레임은 증빙용 실제 모델 렌더다.
- 검증: 양방향으로 개구부 높이마다 레이를 쏴 투과하는지 확인하고, 각 처마의 바깥쪽 투과와 그 아래 불투과를 확인한다. 공중에 스킨만 그린 것이 아니라 반대편까지 연결한 실제 절개 모델인지 확인한다. 배포 GLB 두 자산을 Three.js로 다시 열어 지형 이음도 비교한다. 이음 오차는 현장 측량 오차가 아니다.

[편집 원본의 경주타워 장면](../../../models/gyeongju-night-facilities-06.blend)

![경주타워의 아홉 처마 관통 실루엣 실제 Cycles](../../renders/gyeongju-tower-axis.jpg)
![경주타워 옆면과 공개 대지에서 본 측면 실제 Cycles](../../renders/gyeongju-tower-oblique.jpg)
