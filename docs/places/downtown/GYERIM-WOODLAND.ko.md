# 계림 | 공개 숲길과 수관

[경주문화관광 계림](https://gyeongju.go.kr/tour_bak/page.do?mnu_uid=2490)과 [한국학중앙연구원 계림](https://encykorea.aks.ac.kr/Article/E0002821)의 사적 설명을 참고했다. [공개 OSM 사적 경계 382133881](https://www.openstreetmap.org/way/382133881) 안에서 교차하는 약 692m의 여섯 길을 추렸다. 경계 면적 약 32,454m²는 지도를 투영해 계산한 값이다. © OpenStreetMap contributors / [ODbL](https://www.openstreetmap.org/copyright).

![Blender Cycles에서 본 계림 숲길과 나무 그림자](../../renders/gyerim-woodland.jpg)

- 길은 기존 도심 고도 메시를 1.15m 이하 간격으로 샘플링해 붙였다. 노면에 작은 색 변화가 있는 자갈 메시와 가장자리·밑면을 따로 만들었다. 폭 1.28m·1.65m와 지면 재질은 실측이 아닌 근사다. 길은 통행 가능 시간이나 접근성을 보증하지 않는다.
- CC0 [3DAssets 참나무](https://3dassets.dev/assets/dense-temperate-forest-flora-oak-mature-7bc940c3)의 줄기·가지와 자체 제작 [잎 실루엣 아틀라스/메시](../../engineering/GYEONGJU-FORESTS.ko.md)를 사용했다. 개체의 위치·수종·높이는 현황 조사값이 아니다. 서로 다른 크기와 방향으로 91그루가 공터와 길을 피하도록 배치했다. 녹색 원구를 그대로 겹치지 않고 투명 잎 사이의 빈 공간을 남겼다.
- 웹에서는 같은 Blender 트리를 근거리와 먼 거리에서 유지하며, 줄기·수관을 합쳐 5개의 GPU 인스턴싱 묶음으로 줄였다. 이 레이어가 성공한 뒤에만 계림 경계 안에서 전역 수목 표본을 제외한다. GLB에 기존 도시 지면이나 옆 건물을 한 벌 더 넣지 않는다. 비각 좌표는 확인하지 못했으므로 모형을 임의 배치하지 않았다.

## 다시 만들기

```sh
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.2155,35.8297,129.222,35.8355' -o out/gyerim.osm
python scripts/extract-gyerim-woodland.py out/gyerim.osm data/gyerim-woodland.odbl.json
node scripts/unpack-world-glbs.mts out/world-editable
node scripts/prepare-forest-blender-stock.mts out/blender-stock
blender -b --python-exit-code 1 -P scripts/build-gyerim-woodland.py -- \
  --data data/gyerim-woodland.odbl.json --city out/world-editable/city-detail.glb \
  --oak out/blender-stock/oak.gltf --leaf-atlas assets/forest-leaf-lod.glb \
  --blend out/gyerim-woodland.blend --glb out/gyerim-woodland.raw.glb --render docs/renders/gyerim-woodland.jpg
npx --no-install gltfpack -i out/gyerim-woodland.raw.glb -o out/gyerim-woodland.packed.glb -c -km -ke -vp 20 -vpf -mi
node scripts/pack-gyerim-woodland.mts out/gyerim-woodland.packed.glb assets/gyerim-woodland.glb
node --test tests/gyerim-woodland.test.mts
```
