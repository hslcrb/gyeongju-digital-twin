# 료미 한옥 지붕: 북쪽과 양쪽 끝을 이어서 보기

기존 상세 파일에서는 사진으로 확인한 마당 쪽 입면과 남쪽 지붕만 모델링했고, 북쪽에서 보면 일반 도시 프록시 지붕이 나타났다. 이번에는 같은 포석로 1058-1 본채의 **뒤 지붕과 양쪽 끝 지붕 면만** 기존 Blender 소스에 덧붙였다. 기존 지붕 마루, 정면 기와·창살·기단·장소 앵커를 유지한다. 뒤 창·문·벽의 재료나 구조, 실내와 다른 건물은 확인하지 않아 만들지 않았다.

## 근거와 검증

- [경주시 공식 료미 소개](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7278&listType=list&mnu_uid=4829&pageNo=13&sortKwd=&srchKwd=)와 [시 공개 정면 사진](https://www.gyeongju.go.kr/upload/content/thumb/20240102/E3EEF5D4AD4048C8B17C30F04CB20F5E.jpg)은 건물과 기존 정면의 근거다. 별개 대문은 추가하지 않았다.
- [OSM W1481128754](https://www.openstreetmap.org/way/1481128754) v1의 네 점을 기존 모델 축에 투영하면 전면 벽선 v≈0.24~0.25m, 북측 벽선 v≈6.50~6.51m다. [Esri z19 북쪽 타일](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206175/450319)과 [남쪽 타일](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206176/450319)에서 길게 이어지는 어두운 지붕과 양끝 윤곽을 대조했다. 원본 사진·타일은 배포하지 않는다. OSM © OpenStreetMap contributors, ODbL.
- 북쪽 처마는 로컬 v=6.38m까지 설정했다. 마루와 남쪽 외곽에 기하를 맞췄으며, 실제 경사·기왓골·색의 실측 모델은 아니다. 양쪽 면의 마루 끝은 겹친 사각형이 아니라 삼각형으로 접는다. 기와 재질은 기존 Blender 재질의 낮은 대비만 사용한다.
- 기존 도시 프록시를 삭제하지 않았다. 실제 Meshopt 도시 파일의 북쪽 35개 표본에서 새 지붕과 프록시의 높이 차는 0.08246–0.38000m, 좌우 끝의 검사 광선 8개가 새 메시를 맞혔다. 기존 정면과 새 파일의 광선 64개는 높이 변화 0m였으며 원점도 같았다. 기존 지면 및 인근 GLB 비중첩 검사를 포함하여 Node 5개 통과. 같은 Blender Cycles 카메라에서 변경 전후로 같은 도시 삼각형 84개를 놓았다. 라이브 배포나 실제 치수의 검증은 아니다.
- GLB 570,380 → 600,056 B (+29,676 B). Blender 998,271 → 1,013,459 B. 후보가 없으면 뒤 지붕은 기존 프록시가 그대로 보인다.

| 기존 상세와 실제 도시 프록시 | 북쪽 면과 양 끝 추가 |
|---|---|
| ![북측 기존 도시 지붕](../../renders/ryomi-roof-before.jpg) | ![북측 추가 지붕과 남은 도시 벽 프록시](../../renders/ryomi-roof-after.jpg) |

## 재현

원본은 기준 커밋 `75938120d0971bf2f8abb30f76019b58d6e84f1e`의 `models/ryomi-hanok-front.blend`(blob `2759381c52152212aea37d7b59019176eabd04c7`)이며, 현재 완성 원본에 중복 적용하지 않는다.

```sh
blender -b /path/to/baseline/ryomi-hanok-front.blend -t 3 --python-exit-code 1 --python scripts/build-ryomi-roof-completion.py -- out/ryomi-roof
gltfpack -i out/ryomi-roof/ryomi.raw.glb -o assets/ryomi-hanok-front.glb -c -kn -km -ke -vpf -vp 20
node scripts/extract-ryomi-context.mjs assets/city-detail.glb out/ryomi-roof/context.json
blender -b out/ryomi-roof/ryomi-hanok-front.blend -t 4 --python-exit-code 1 --python scripts/render-ryomi-roof-completion.py -- out/ryomi-roof/context.json
RYOMI_OLD_GLB=/path/to/baseline/ryomi-hanok-front.glb node --test tests/ryomi-roof-complete.test.mjs tests/ryomi-hanok-front.test.mjs
```
