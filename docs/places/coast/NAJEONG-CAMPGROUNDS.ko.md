# 나정고운모래해변 오토캠핑장 · 야영 부지

감포읍 동해안로 1976, 나정의 백사장 안쪽으로 이어지는 약 192 × 20m 캠핑장 포장 모형이다. 북측 보조열·남측 두 열의 야영면 윤곽과 진입부 블록, 노면에 보이는 고래 그림과 원형·줄무늬를 Blender의 편집 가능한 메시로 만들었다. 기존 해변·물·나무·도로 파일은 바꾸지 않았다.

![캠핑장 포장과 야영면을 해안 쪽으로 바라본 실제 Blender Cycles 렌더](../../renders/najeong-campgrounds-overview.jpg)
![캠핑장 남측 노면을 살핀 실제 Blender Cycles 렌더](../../renders/najeong-campgrounds-arrival.jpg)

- [운영기관 시설 배치도](https://njcamping.or.kr/camping_facility/facility_map.php)는 포장 안쪽에 A·B열이 있고 해변 산책로·주차장·안내실이 구분됨을 확인하는 데 썼다. [공개 항공 보기](https://www.google.com/maps/@35.78331088283695,129.49072390794754,18z/data=!3m1!1e3)에서 지오리퍼런스한 몇몇 관측점으로 포장 윤곽과 남쪽 고래 위치를 맞췄다. 색 그림은 현장 특징을 참고해 새 메시로 단순화했다. 배치도나 항공 이미지 파일·텍스처는 저장소나 GLB에 포함되지 않는다.
- 바닥·도색 정점은 배포본과 동일한 `Terrain_GampoNature_남부` 삼각형 위에 샘플링해 각각 접지했다. 부지 경계는 수목과 서쪽 진입도로를 건드리지 않도록 이미지로 판별되는 포장의 안쪽에 맞췄다. 이 모형은 실측 도면이나 운영사의 예약용 자리 배치, 정확한 마감 자재를 대체하지 않는다. 차량·야영객·실내·전기설비·차단기는 넣지 않았다.
- 답사 대신 공개 사진을 이용한 안내실 조립은 별도 자산이다. 부지 모형이 안내실 도로 간격을 통과시켜 주는 것은 아니다. 안내실과 도로 충돌 검사는 별도로 수행한다.

## 재현

```bash
WORLD_ASSETS="$(pwd)/assets/" node scripts/sample-najeong-campgrounds.ts scripts/najeong-camp-plan.json /tmp/najeong-campgrounds-context.json
blender -b --python scripts/build-najeong-campgrounds.py -- /tmp/najeong-campgrounds-context.json /tmp/najeong-campgrounds
npx --no-install gltfpack -i /tmp/najeong-campgrounds/najeong-campgrounds-raw.glb -o /tmp/najeong-campgrounds/najeong-campgrounds-city.glb -cc -kn -ke -vpf -vn 12
node scripts/verify-najeong-campgrounds.mts "$(pwd)/assets" assets/najeong-campgrounds-city.glb data/najeong-campgrounds-metrics.json --require-complete-roads
```

로컬 4개 도로 자산은 main Git blob과 일치했고 24,000개 도로 삼각형 대조에서 겹침 0, 4,391개 실제 압축 GLB 정점에서 기존 지형 대비 높이 약 4.2–8.2cm, 백사장 및 잔풀 경계 겹침 0이다. 나머지 도로 자산이 없는 로컬 결과로 운영 검사를 대신하지 않는다. 완전 도로 검사는 `--require-complete-roads`에서 미존재/교차가 있으면 실패한다.
