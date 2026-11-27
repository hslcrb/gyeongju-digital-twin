# 안티앨리어싱: 밝기가 비슷한 지붕·숲 경계 검증

기본 모드는 브라우저의 네이티브 MSAA 그대로다. `?aa=edge`를 명시하면 기존 화면의 동일한 한 프레임에 외곽선 마무리를 추가한다. 장면이나 카메라를 재구성하지 않는다.

기존 외곽선 검출은 회색조 밝기만 보았다. 그래서 색 차이는 큰데 밝기는 비슷한 대각선(적색 지붕/녹색 주변과 같은 조합)이 4배 표본 기준으로 픽셀 오차를 남겨도, 후처리가 고친 픽셀이 0개였다. 이제 밝기 차이가 낮고 RGB 한 채널이 0.19 이상 크게 변하는 경우 가장 강한 채널을 검사한다. 방향, 대각선 일관성, 얇은 표식 보존 조건은 그대로 적용하고 색 경계에 대해서는 원래 필터보다 약하게 섞는다.

| Chromium WebGL 검증 | 4배 해상도 기준 색 경계 평균 오차: 원래 후처리 → 수정 | 바뀐 경계 픽셀 |
|---|---:|---:|
| DPR 1 | 0.881 → 0.749 (−15.0%) | 107 |
| DPR 2 요청, 앱 상한 1.65 | 0.675 → 0.570 (−15.5%) | 182 |

수치는 작은 고정 검증 장면의 RGB 최대 채널 차(0–255) 평균이다. 실제 모든 카메라 위치의 오류나 해상도·FPS 개선율을 뜻하지 않는다.

- 기존 회귀 테스트에 더해 실제 Chromium에서 두 DPR 모두 외곽선 패스 1회, 가는 축정렬 표식 및 평탄 픽셀 불변, DOM 라벨·카메라 행렬 불변, 앞 프레임에 따른 잔상 없음, GL 오류 때 네이티브로 복귀 및 컨텍스트 복구를 확인했다.
- 실제 1,950,000픽셀 버퍼는 예산 초과로 `native-budget`을 선택하고 크기를 줄이면 다시 `edge`가 된다. 현재 운영용 소스의 로컬 빌드에서도 기본 `native`, 옵트인 `edge`, 넓은 2× 요청에서 `native-budget`, 축소 후 복귀를 분리해 확인했다.
- 이 필터는 색을 흐리게 만들지 않는 범위에서 외곽선만 다듬는다. 원래 장면의 모델·텍스처·지형, 네이티브 MSAA, GPU 프레임 예산은 바꾸지 않는다.

| 기본 | 색 경계를 포함한 선택 후처리 |
|---|---|
| ![네이티브](../renders/spatial-aa-chroma-native.png) | ![외곽선 후처리](../renders/spatial-aa-chroma-edge.png) |

```sh
node --test tests/spatial-aa.test.mjs
CHROMIUM=chromium SPATIAL_AA_CAPTURE_DIR=/tmp/aa-proof node tests/measure-spatial-aa.ts
DEPLOY_DIST=dist PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node tests/browser-spatial-aa-modes.ts
```
