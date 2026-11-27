# 식생 LOD: 제자리에서 고개를 돌릴 때 거리 계산 생략

카메라 위치가 그대로인데 방향만 바뀌어도, 일부 숲은 화면 밖을 검사하기 위해 거리별 전환 값을 다시 계산했다. 식생의 거리별 전환은 카메라 위치가 변할 때만 갱신하고, 방향이 바뀔 때는 화면 안팎 검사만 한다. 화면에 하나만 남아 인스턴스 묶음이 풀리면 기존 개별 메시를 다시 사용한다.

카메라가 움직일 때도 제곱 거리로 판정할 수 있는 구간은 제곱근을 계산하지 않는다. 근거리·원거리 모델이 섞이는 구간이나 서서히 사라지는 구간에서는 이전과 같은 거리와 보간식을 사용한다. 나무 수·위치, 원거리 실루엣, 재질, 시야, 그림자 설정을 바꾸지 않았다.

## 실제 GLB + Chromium WebGL 검증

보문 숲, 오릉, 황성공원, 북천 초화 GLB를 모바일 390×300과 데스크톱 900×520에서 실제로 렌더했다. 각 자산에서 회전·이동을 각각 6회 비교했다. **모든 비교에서 바뀐 픽셀 0개, 같은 드로콜과 삼각형 수**였다.

| 자산 | 제자리 회전의 타일 거리 호출 합 (전 → 후) | 이동 프레임 제곱근 호출 합 (전 → 후) |
|---|---:|---:|
| 보문 숲 | 96 → 0 | 186 → 96 |
| 오릉 | 480 → 0 | 540 → 66 |
| 황성공원 | 444 → 0 | 504 → 84 |
| 북천 초화 | 0 → 0 | 642 → 60 |
| 합계 | **1,020 → 0** | **1,872 → 306** |

북천의 해당 장면은 회전 중 확인할 인스턴스 묶음이 없어 종전에도 위치가 같을 때 계산하지 않았다. 제곱근은 LOD 업데이트 구간에서 계측했으며 일부 화면 밖 검사 계산도 포함한다. 테스트에서 약 84% 호출을 줄인 수치이지 FPS, CPU 전력 또는 전체 씬의 모든 경로를 개선한 비율은 아니다.

[계측 수치](measurements/paired-distance-measurement.json) · [보문 390px 수정 전](../renders/paired-distance-bomun-390-before.jpg) · [수정 후](../renders/paired-distance-bomun-390-after.jpg) · [900px 수정 전](../renders/paired-distance-bomun-900-before.jpg) · [수정 후](../renders/paired-distance-bomun-900-after.jpg)

```sh
node --test tests/paired-distance-threshold.test.mts
# proof/baseline.ts에는 같은 기능을 수정하기 전 파일(src/paired-model-lod.ts)을 복사.
# 파일 검증값은 계측 JSON의 baselineSrcSHA256에 있다.
CHROMIUM=chromium PLAYWRIGHT_REQUIRE=playwright-core STATIC_BATCH_FS="$(realpath assets)" PROOF_IMAGE_DIR=/tmp/paired-proof node tests/measure-paired-distance.mts
```
