# 모바일에서 카메라를 움직일 때만 줄이는 3D 픽셀

이전에는 모바일 기기에서 화면을 돌리는 동안에도 정지 화면과 같은 GPU 버퍼 해상도 상한(1.65×)을 사용했다. 이제 터치가 주 포인터이고 기기 해상도가 충분히 높을 때, 실제 카메라 위치나 방향이 바뀌는 동안만 1.20×로 그린다. 마지막 움직임 후 250ms를 기다려 평상시 해상도로 자동 복귀한다. 물결이나 풀 같은 장면 애니메이션만 재생될 때, 데스크톱, 원래 1×인 기기에는 적용하지 않는다.

CSS 레이아웃, 카메라 투영, 소재, 메시와 시야 범위는 그대로다. 기본 WebGL MSAA 및 기존 선택 외곽선 모드 `?aa=edge`도 끄지 않는다. 이 변경은 움직이는 동안만 화면이 조금 부드러워지는 대신 픽셀 처리량을 줄이는 선택이다.

## 실제 전·후

같은 최신 코드에서 모듈 전후만 분리해 Vite로 빌드했다. Chromium 모바일(390×844, DPR 3 요청)에서 실제 도심 GLB를 띄운 뒤 터치로 같은 방향으로 회전했다.

| 실제 렌더 버퍼 | 수정 전 | 수정 후 |
|---|---:|---:|
| 정지 상태 | 643 × 862 | 643 × 862 |
| 터치로 지도 회전 | 643 × 862 (554,266픽셀) | 468 × 627 (293,436픽셀) |
| 터치 종료 후 정지 | 643 × 862 | 643 × 862 |
| 실제 네이티브 MSAA 샘플 수 | 4 | 4 |

회전할 때 **프레임당 버퍼 픽셀이 47.06% 감소**했다. 기본 모드와 선택 외곽선 모드 모두 같은 수치, 같은 CSS 너비·높이, 정지 후 자동 복귀를 확인했다. 별도의 WebGL 장면에서는 실제 도심 메시 125,500삼각형의 동일한 카메라 순서를 비교했다. 삼각형과 안티앨리어싱 모드는 그대로였고 픽셀은 710,515→376,272로 47.04% 줄었다.

이 수치는 브라우저 드로잉 버퍼 계측이다. 테스트 머신의 SwiftShader에서 프레임 완료 시간을 추가로 확인했지만 일관된 차이를 측정하지 못했다. 실기기 GPU 프레임률, 전력 소모나 로딩 시간의 개선율로 해석하지 않는다.

| 1.65× 정지 해상도 | 1.20× 이동 중 해상도 |
|---|---|
| ![원래 해상도](../renders/mobile-motion-city-fixed.png) | ![모바일 이동 중](../renders/mobile-motion-city-motion.png) |

[브라우저 계측 원자료](measurements/mobile-motion-measurement.json)

```sh
node --test tests/mobile-motion-resolution.test.mts
BEFORE_DIST=/path/to/base AFTER_DIST=/path/to/patched PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node tests/browser-mobile-motion-resolution.ts
```

실제 도시의 별도 렌더 비교를 반복할 때는 동일한 `city-detail.glb`를 Vite 검증 서버의 루트에서 제공하고, `PROOF_URL`을 설정하여 `tests/measure-mobile-motion-resolution.ts`를 실행한다.
