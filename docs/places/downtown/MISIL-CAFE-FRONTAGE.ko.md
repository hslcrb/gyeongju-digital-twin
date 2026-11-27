# 황리단길 카페 미실의 공개 한옥 입면

경주 사정동 **사정로57번길 19, 카페 미실**의 서쪽 한옥 날개 중 마당을 향한 동쪽 정면만 제작했다. 기존 황남쫀드기와 황금십원빵은 이미 각각의 주소로 등록돼 있어 중복하지 않았다. 료미, 황남샌드, 태종로의 황남빵 본점과도 별개다.

## 어떤 근거로 붙였나

- [경주시 상상황리단길 기사](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6)의 동일 주소와 [공개 외관 사진](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231115.jpg)에서 길게 이어지는 툇마루 프레임, 두 방향 한옥의 접점, 왼쪽 목재 창과 오른쪽 밝은 출입 유리·세로 간판을 확인했다. [같은 주소의 별도 2024 공개 정면 사진](https://www.diningcode.com/profile.php?rid=Bqia5MqJwlYJ)으로 세로 **미실** 두 글자, 창살의 마름모, 금색 문틀, 유리의 **MISIL CAFE**를 확인했다.
- [OSM 카페 점](https://www.openstreetmap.org/node/11513435022)과 [L자형 건물 윤곽](https://www.openstreetmap.org/way/1480372764), [공개 Esri 항공 영상](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)을 대조했다. 북쪽으로 이어지는 다른 날개는 외관 확인 때의 상대 위치 판단에만 사용했다. 서쪽 날개의 동향 모서리와 사진을 대응시켰으며 카페 대표점과 실제 표시점을 구분했다. [OSM 저작자](https://www.openstreetmap.org/copyright).
- 오래된 짙은 목재와 가는 창살, 황동색 유리 문틀, 낮은 화강석 기단, 378장의 겹 기와와 별도의 둥근 수키와·막새만 메시로 옮겼다. 실물 간판이 보인 두 글자와 유리 영문을 직접 입체화했지만 업체 사진·로고 파일이나 실제 필기체를 복제하지 않았다. 외피 폭 약 7.3m와 처마·경사·문 창의 비는 지도와 사진에서 추정한 값이다.
- 유리 표면만 만들고 내부는 불투명 처리했다. 마당·루프탑·가구·사람·영업·운영 문구나 북쪽 날개, 옆 상가와 도로를 모형에 넣지 않았다.

## 월드 배치 및 보존

- 기존 씬 원점 기준 외벽 중앙 동 `-163.84m`, 북 `685.795m`. 표시값 WGS84 `129.2091856737273, 35.83816773775572`, 모델 `misil-cafe-frontage.glb`, 포커스 `misil-cafe-frontage` / `misil-cafe-frontage-focus`. Three.js km 좌표에서 북쪽은 `-Z`, 정면 카메라 방향 `[.99563024,.16,-.09338325]`.
- 원본 도시 DSM의 장면 시각 Y는 `78.69287109375m`, 기존 배율용 장소 고도 입력 `39.346435546875`. 두께가 얕은 기단은 여섯 도시 지표 샘플에 맞았다.
- 원래 L자형 건물·측후면 지붕·다른 날개를 삭제하지 않는다. 새 정면 목재와 문은 기존 외벽 바깥에 두고, 기존 도시 지붕은 보존한 채 공개 사진에서 확인된 앞쪽 기와 경사만 덧댔다. 처마의 튀어나오는 폭은 도로 포장에 겹치지 않도록 원본 도로 메시를 반영해 좁혔다. 지형·교통·상가 GLB에 마스크를 사용하지 않는다.
- 실제 프로젝트의 이전 황리단길 묶음, 료미, 황남빵과 황남샌드의 개별 메시 범위를 비교했다. 기존 상가나 도로의 숨김·교체가 필요 없다.

## 검증과 재생성

Three.js에서 패킹된 GLB의 세로 상호·유리 글자·창살·불투명 표면·기왓수를 검사했다. 실제 패킹 도시에서 정면 앞/뒤 레이, 새 지붕과 원래 지붕 높이 20점, 후면·다른 날개의 원래 지붕, 기존 도로 및 기단 접지 표본을 검사했다. 실제 포장 삼각형과 새 에셋의 전체 삼각형을 수평 투영해 중첩이 없는지도 확인했다. 두 컷은 Blender 편집용 모델을 같은 시가지 DSM의 샘플 위에 올려 Cycles로 그린 결과다. 렌더 광원과 바닥색은 검토용이며 앱의 지면·다른 매장을 변경하지 않는다.

![미실 한옥의 정면](../../renders/misil-cafe-public-front.jpg)

![미실의 기와, 황동색 유리 문틀과 측면에서 본 목재 창살](../../renders/misil-cafe-public-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-misil-cafe-frontage.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/misil-cafe-frontage.glb -o assets/misil-cafe-frontage.glb -c -kn -km -ke -vpf -vp 20
cp out/native/misil-cafe-frontage-metrics.json data/
MISIL_PROJECT_ASSETS=assets node --test tests/misil-cafe-frontage.test.mjs
blender -b out/native/misil-cafe-frontage.blend -t 5 --python-exit-code 1 --python scripts/render-misil-cafe-frontage.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/misil-cafe-frontage-metrics.json --out docs/renders
```
