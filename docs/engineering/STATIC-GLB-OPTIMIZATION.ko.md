# GLB 외관을 바꾸지 않는 렌더 최적화

지형·건물·도로처럼 움직이지 않는 GLB는 씬이 움직여도 모델 내부 변환이 매 프레임 바뀌지 않는다. 정적 모델 최상위 노드와 상위 월드 행렬이 이전 프레임과 같을 때, 자식 노드 전체의 월드 행렬 재계산을 건너뛴다. 상위 변환 또는 모델 자체의 위치·회전·크기가 달라지면 즉시 다시 계산한다. 가시성·재질·명암·그림자는 그대로다. 카메라, 바다 애니메이션, 이동하는 드라켄 차량, 본이나 애니메이션을 가진 모델은 최적화 대상이 아니다. 형상·재질·텍스처·인증 정책은 그대로다.

### 재현

일반 개발 빌드는 `npm run build`, 단위 테스트는 `node --test tests/static-glb-transforms.test.mts`. 아래 측정 빌드는 결과 계측을 위한 브라우저 함수만 임시 추가하므로, 별도 작업 트리에서 실행하고 배포하지 않는다.

```sh
mkdir -p out
cp src/main.ts out/production-main.ts
trap 'cp out/production-main.ts src/main.ts' EXIT
python scripts/instrument-static-glb-test.py --baseline
npm run build
mv dist out/baseline
cp out/production-main.ts src/main.ts
python scripts/instrument-static-glb-test.py
npm run build
mv dist out/optimized
CHROMIUM=/path/to/chromium SHOT_DIR=out/evidence node tests/browser-static-transform.ts
python scripts/compare-static-glb-scenes.py
```

실제 Chromium + SwiftShader 1280×850에서 두 빌드의 모델 바이트와 고정 시간·카메라의 장면을 비교한다. 계측은 워밍업 뒤 월드 행렬 업데이트 80번씩 3회, 행렬 곱은 실제 Three.js 호출 수이며 CPU 시간은 이 월드 행렬 순회 비용만 뜻한다. 시점별로 측정 뒤 별도 WebGL 렌더와 캔버스 캡처로 드로 콜·삼각형·픽셀을 확인했다. 프레임 제한·GPU 완료 대기·브라우저 전체 속도는 수치에 포함하지 않으므로 FPS가 아니다.

### 측정 결과

| 시점 | 월드 행렬 곱, 80회 | 행렬 곱 감소 | 행렬 단계 CPU 중앙값 | 드로 콜 / 삼각형 (동일) | 다른 픽셀 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 경주 전역 | 110,880 → 1,520 | 98.63% | 10.6 → 0.5ms | 1,241 / 1,522,535 | 0 |
| 토함산 | 111,760 → 2,400 | 97.85% | 11.1 → 0.3ms | 28 / 1,173,917 | 0 |
| 첨성대 | 112,400 → 3,040 | 97.30% | 16.1 → 0.4ms | 207 / 1,016,861 | 0 |

캔버스 980×850에서 세 쌍의 PNG가 바이트까지 일치했다. 비교 빌드에 들어간 GLB 23개(합계 15,525,480바이트) 역시 바이트 단위로 동일하다. 보이는 삼각형·드로 콜이나 다운로드 크기를 줄인 것이 아니라, 같은 장면의 CPU 작업 중 불필요한 부분을 없앤 변경이다.

[실제 전역 최적화 화면](../renders/static-glb-optimized-overview.png) · [전후 PNG 해시](../renders/static-glb-pairs.sha256) · [원시 측정값](../renders/static-glb-measurements.json)
