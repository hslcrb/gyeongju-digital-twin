# 경주 디지털 트윈 개발기 · 대각선 에지 보강과 모션 고스트

![현재 프레임 기반 에지 보정과 TAA·업스케일러의 데이터 경로 비교](diagrams/SPATIAL-AA-PIPELINE.svg)

## 결정

기본 화면은 기존과 같은 네이티브 MSAA다. `?aa=edge`를 붙였을 때만 **현재 프레임 공간 에지 보강**이 켜진다. 해상도, 최고 DPR 1.65, 카메라 투영, 깊이, 지형·건물 모델, 날씨, UI 레이아웃은 바꾸지 않았다. 도시의 최종 색을 작은 경계에서만 다듬는 실험이며 FXAA/TAA/FSR/DLSS 구현이나 프레임 생성이 아니다.

기존 장면을 렌더러의 기본 프레임버퍼에 그린 뒤, [Three.js r180의 FramebufferTexture](https://github.com/mrdoob/three.js/blob/r180/src/textures/FramebufferTexture.js)로 그 프레임을 복사한다. 이 순간에는 기존 색 관리와 버퍼의 MSAA resolve가 이미 적용되어 있다. 앱의 native 표시 좌표에서 자리를 맞춘 것이므로, 두 번째 sRGB 변환이나 톤 매핑을 하지 않는다. 화면 좌표에 맞춘 삼각형 한 장이 표시 값을 내보내며, CSS·HTML UI는 원래처럼 브라우저가 따로 합성한다.

## 우리가 추가한 조건과 제외한 양상

1. 중심 및 상하좌우 픽셀의 명도 범위를 본다. 낮은 대비 영역이나 거의 무채 경계, 화면 바깥쪽 한 픽셀은 입력 값을 그대로 낸다.
2. 가로·세로 기울기 우세 값을 비교한다. 축 정렬 줄과 반대 방향 변화가 대칭인 작은 문자 또는 가는 특징은 보정할 필요가 낮으므로 통과시킨다. 대각선 후보만 네 모서리 픽셀을 더 읽어 윤곽의 일관성을 살핀다.
3. 확실한 대각선에서만 에지 접선 방향으로 양쪽 최대 0.69 기기 픽셀 위치를 읽는다. 두 표본이 모두 중심보다 갑자기 밝거나 어두우면 작은 선·구석을 배경과 섞을 위험이 있어 적용하지 않는다. 남은 경우에도 현재 중심값을 유지하는 부분 블렌드만 사용한다. 저대비·가늘고 반듯한 세부를 지우거나 선명화로 인한 링을 추가하지 않는 것이 목표다.
4. 이전 이미지, 이전 매트릭스, 지터, 속도 버퍼, 확대, 재구성 히스토리는 없다. 같은 현재 화면은 이전 상태 순서와 무관하게 같아야 한다. 파도나 물체가 카메라에서 움직인다는 이유로 이 필터가 잔상을 만들 수는 없지만, 모형이 직접 만드는 시각적 끌림, 프레임 간 깜빡임, 모니터의 응답 특성은 별개의 문제다.

기본 프레임버퍼가 아니거나 scissor/부분 viewport/XR이 있으면 원래 렌더링을 유지한다. 기기 픽셀 185만 개를 넘으면 복사 텍스처를 잡지 않는다(4 B/px 기준 상한 약 7.40 MB, 캔버스 자체·GPU 드라이버 내부는 포함하지 않음). 복사 실패 시 그려진 도시 프레임을 그대로 살리고, 합성에서 예외가 났으면 native 장면을 다시 그린다. 실패 후 같은 컨텍스트에서는 native 상태를 유지하고 WebGL 컨텍스트 복원 때 다시 검사한다.

## 기법별 정리

| 방식 | 입력과 출력 | 고스트·얇은 선의 문제 | 경주 웹 적용 |
| --- | --- | --- | --- |
| Native MSAA | 픽셀 내부의 다중 커버리지 샘플, 같은 해상도 | 전 프레임 이력이 없어 시간축 잔상 없음. 셰이더 내부 및 일부 텍스처의 떨림까지 모두 처리하지는 못함 | 기본 경로 유지, 드라이버와 기기마다 실제 샘플 수는 달라질 수 있음 |
| [FXAA 원리 및 Three.js 참조 코드](https://github.com/mrdoob/three.js/blob/r180/examples/jsm/shaders/FXAAShader.js) | 현재 표시 색의 에지 방향 추정과 표본 보간, 같은 해상도 | 외곽 지그재그를 낮추지만 얇은 선이나 작은 글자까지 부드러워질 수 있음 | 현재 프레임·색만 참조한다는 발상을 참고했으며 제공 FXAA 코드를 실행하지 않음 |
| [Intel CMAA2](https://github.com/GameTechDev/CMAA2) | 한 장의 색에서 형태 패턴을 확인하고 선택적으로 다시 씀 | 모든 에지를 동일하게 흐리지 않는 선택 기준이 중요 | 참조 구현은 D3D 계산 셰이더이므로 웹에서 가져오지 않음 |
| [일반 TAA와 Three.js 누적 예제](https://github.com/mrdoob/three.js/blob/r180/examples/jsm/postprocessing/TAARenderPass.js) | 여러 위치의 서브픽셀 샘플과 이력; 일반적인 실시간 TAA는 모션 벡터·깊이로 이전 색 좌표를 다시 찾음 | 이전 프레임 픽셀이 현재 다른 표면으로 넘어갈 때 고스트. 단순 평균 누적은 안정 카메라용이지 움직이는 물 또는 기차의 실시간 TAA가 아님 | 도입하지 않음 |
| [AMD FSR 1](https://gpuopen.com/fidelityfx-superresolution/) | 안티앨리어싱된 현재 저해상도 색 → 에지 적응 공간 확대(EASU) → 선명화(RCAS) | 시간축 잔상은 없으나 빠진 서브픽셀 정보를 항상 복원하지는 못함 | 확대나 선명화 구현하지 않음 |
| [AMD FSR 2](https://gpuopen.com/manuals/fsr_sdk/techniques/super-resolution-temporal/) | 작은 해상도의 현재 색·깊이·움직임, 이전 이력, 선택적 반응 마스크·노출 → 목표 해상도 | 가려짐이 풀리거나 움직임 벡터 없는 파도·투명 재질의 이력이 남을 수 있음 | 미구현, 요구 버퍼가 현 렌더러에 없음 |
| [NVIDIA DLSS Super Resolution / DLAA](https://github.com/NVIDIA-RTX/Streamline/blob/main/docs/ProgrammingGuideDLSS.md) | 전용 SDK 경로, 현재 색·깊이·모션·지터·노출; DLAA는 공간 축소 없는 AA 선택 | 알고리즘만 복제할 수 없고 호환 SDK와 런타임·GPU 배포 필요 | 미구현. ‘DLAS’는 어떤 제품을 뜻하는지 확인되지 않으므로 DLSS/DLAA로 임의 동일시하지 않음 |
| [Intel XeSS Super Resolution](https://github.com/intel/xess/blob/main/doc/xess_sr_developer_guide_english.md) | SDK가 시간 정보와 모션 벡터·깊이 처리, 목표 해상도 | 입력 모션/깊이와 지터 일치가 핵심. SDK API가 웹GL2 필터와 다름 | 미구현 |
| [Epic TSR](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine) | 이력 재투영·재거절과 선택적 높은 표본 수 | 투명 재질과 고주파 변화의 과도한 이력 사용에 주의 | 향후 연구 항목 |

시간 기반 방식으로 넘어갈 때는 먼저 카메라와 객체 변환을 일관되게 기록하는 속도 패스, 깊이 경계에서 이력을 거절하는 단위, 순간 카메라 이동·레이어 전환·가변 해상도에 따른 이력 폐기, 물결·식생·가로등의 공간적 반응 마스크가 필요하다. 마지막 조건 하나라도 검증되지 않으면 움직임이 많은 장소에는 현 공간 모드를 남겨야 한다. 공개 SDK를 다른 이름으로 대체하거나 실제 네이티브 미지원 기능을 메뉴에 약속하지 않는다.

## 실측

Chromium의 WebGL 2 / SwiftShader에서 저장한 색 버퍼를 직접 비교했다. 동일한 3D 시험 씬에는 대각선, 가는 평행선, 배경의 고정 DOM 표지와 이동 피사체를 배치했다. CSS 크기는 288×196, 동일 오버샘플 참조는 두 모드 각각의 해당 버퍼 선형 크기 4배를 렌더하고 면적 평균으로 축소한 것이다. 기준과 비교한 픽셀별 RGB 채널 최대 오차의 평균은 아래와 같다.

| 장치 DPR | 실제 캔버스 버퍼 | Native MSAA 샘플 | Native → Edge 참조 오차 | 이전 프레임 순서가 바뀐 같은 현재 상태 | 근사 시간 중앙값 |
| --- | --- | --- | --- | --- | --- |
| 1 | 288×196 | 4 | 0.3474 → 0.2963 (−14.7%) | 3쌍 모두 다른 픽셀 0 | 0.1 → 0.2ms / 0.1 → 0.1ms |
| 2 | 475×323 (DPR 1.65 캡) | 4 | 0.4173 → 0.3903 (−6.5%) | 3쌍 모두 다른 픽셀 0 | 0.1 → 0.1ms |

비교는 가열한 뒤 25쌍을 교대로 실행하고 `renderer.render()`부터 `gl.finish()`까지 측정했다. 타이머 해상도, 반복 범위의 겹침과 작은 화면 때문에 속도 개선/FPS 수치로 해석하지 않는다. 네이티브 씬 15개 드로에 선택 합성 1개가 추가되며, 원래 장면을 다시 그리지는 않는다(실패 복구 제외). 두 모드에서 카메라 투영 행렬과 DOM 표지 텍스트·위치·크기도 일치했다. 픽셀 수준에서 가는 축 정렬 표지의 중앙 312px·924px와 균일 바탕 182px·529px는 각 DPR에서 완전히 같았다. 의도적으로 프레임버퍼 복사를 실패시켰을 때 픽셀 차이는 0이며, `WEBGL_lose_context`로 실제 컨텍스트 상실·복원 뒤 옵션이 다시 켜지는 것까지 확인했다. 다른 해상도·장치·실제 원경 텍스처에서는 정도가 달라질 수 있으며, HR 참조에는 인접 픽셀 분포가 달라 최대 오차가 증가한 지점도 있었다. 예를 들어 DPR1의 최대 8비트 채널 오차는 56 → 61이었다.

| DPR1 정지 | DPR2 (1.65 캡) 이동 장면 |
| --- | --- |
| [기존](../renders/spatial-aa-dpr1-native.png) · [보강](../renders/spatial-aa-dpr1-edge.png) | [기존](../renders/spatial-aa-dpr2-motionNative.png) · [보강](../renders/spatial-aa-dpr2-motionEdge.png) |

[원시 측정](measurements/spatial-aa-measurements.json) · 다음 코드로 재현:

```sh
node --test tests/spatial-aa.test.mjs
CHROMIUM=/path/to/chromium SPATIAL_AA_CAPTURE_DIR=/tmp/spatial-aa node tests/measure-spatial-aa.ts
```
