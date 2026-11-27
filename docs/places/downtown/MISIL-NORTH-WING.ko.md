# 카페 미실: 마당 맞은편이 아닌 오른쪽 한옥 날개

기존 상세는 사정로57번길 19의 서쪽 날개 동향 입면이었다. 마당에서 그 입면을 바라봤을 때 오른쪽에 보이는 **북쪽 날개의 남향 목구조·유리창·처마와 지붕 경사**를 보강했다. 미실 글자나 정면 전체를 복제하지 않고, 원래 상세와 일반 도시 프록시를 보존한다. 뒷면, 사진에서 가린 창 문, 실제 동선, 가구·실내·루프탑은 추가하지 않았다.

## 근거

- [경주시 상상황리단길](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6)과 [2025년 4월 공개 마당 사진](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231115.jpg)에서 우측 날개의 황동색 창틀, 짙은 목재·서까래와 낮은 기단을 확인했다. [같은 기사 지붕 사진](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231149.jpg)은 현장의 기와와 색 참고용이며, 숨은 북쪽 경사나 세부의 독립 근거가 아니다. 사진 공개 시점은 촬영일과 같다고 단정하지 않는다.
- [OSM W1480372764](https://www.openstreetmap.org/way/1480372764)의 ㄱ자 윤곽과 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)를 대조했다. 마당을 향한 해당 외벽 방향은 OSM 노드 13577620164 → 13577620163이다. 날개의 노출 폭·깊이, 목부재와 창의 간격·유리 색은 시각 근사다. © OpenStreetMap contributors, ODbL. 공개 사진이나 타일은 배포하지 않는다.

## 모델과 검수

원본 .blend에 다섯 메시를 더하고 원래 장소 좌표·ID를 유지했다. 얕은 기와와 창틀은 Blender 메시이고 유리는 불투명하다. 기존 도시·포장·도로를 바꾸거나 마스킹하지 않는다. 실제 Meshopt 역변환으로 원래 동향 지붕의 일치하는 표본 60곳에서 높이 차이 0m, 북쪽 날개 자체의 35개 수직 광선에서 원 도시 지붕과 분리, 수평 5개 광선에서 앞 외피가 기존 벽을 가림을 확인했다. 타일과 도심 도로 모든 후보의 투영 삼각형 중첩은 없었다. 같은 Cycles 카메라와 71개의 실제 도시 삼각형을 사용한 전후 비교다. 주변 물체는 도시 데이터를 유지한다. 실제 거리의 실측이나 배포 확인이 아니다.

| 이전 | 북쪽 날개 추가 |
|---|---|
| ![같은 쪽에서 본 기존 도시와 미실](../../renders/misil-north-wing-before.jpg) | ![남향 유리창·처마·지붕 경사를 추가한 모습](../../renders/misil-north-wing-after.jpg) |

## 재현

```sh
blender -b /path/to/baseline/misil-cafe-frontage.blend -t 3 --python-exit-code 1 --python scripts/build-misil-north-wing.py -- out/misil-north
gltfpack -i out/misil-north/misil.raw.glb -o assets/misil-cafe-frontage.glb -c -kn -km -ke -vpf -vp 20
node scripts/extract-misil-context.mjs assets/city-detail.glb out/misil-north/context.json
blender -b out/misil-north/misil-cafe-frontage.blend -t 4 --python-exit-code 1 --python scripts/render-misil-north-wing.py -- out/misil-north/context.json
MISIL_OLD_GLB=/path/to/baseline/misil-cafe-frontage.glb node --test tests/misil-cafe-frontage.test.mjs
```
