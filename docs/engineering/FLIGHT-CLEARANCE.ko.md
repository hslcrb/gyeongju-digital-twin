# 자유 비행: 건물 후면과 지면을 통과하지 않는 카메라

기준 코드에서는 큰 건물 후면이 보이는데도 카메라가 통과할 수 있었다. 지면 높이는 확인했지만, 지면에 닿기 전에 실제 카메라가 따라가는 구간과 건물의 이름이 같은 기준으로 검사되지 않았다. 이번 수정은 비행 모드만 바꾼다. 지형, 건물 모델, 숲과 배치는 그대로다.

## 원인과 교정

- **근화여중 본관 후면:** 배포 GLB의 15.2m 벽 `02_Enclosure_CreamShadow`는 이름에 wall·roof가 없어 충돌 인덱스에 들어가지 않았다. 실제 자산에서 후면 25m 직진을 재현했을 때 수정 전에는 아무 면도 검사하지 않고 이동 전체를 허용했다. 수정 후에는 동일한 실체 삼각형에 카메라가 닿기 전에 멈춘다. 건물 전체의 직육면체를 막는 대신, 확인한 후면 벽·벽돌 날개·시계부, 일부 박물관 벽체, 화랑전시관 석재 몸체, 노곡교 거더와 교각에 한해 실제 메시를 분류했다. 숲·장식·지형을 가상 벽으로 만들지 않았다.
- **가파른 지면과 낮은 덮개:** 종전에는 이동할 목적지의 높이만 올려, 가까운 능선을 만나는 첫 조각에서 카메라의 대각선 경로가 그 능선 아래로 들어갈 수 있었다. 충돌 후 지면 높이로 추가로 올리는 보정도 구조물과의 접촉 검사를 건너뛰었다. 이제 먼저 같은 자리에서 필요한 높이까지 상승을 검사하고, 지형 복도 전체보다 높은 곳에서만 전진한다. 천장/교량 등에 닿으면 그 자리에서 멈추고 추가 상승이나 전진을 하지 않는다.
- **울트라와이드:** 카메라가 멈춘 뒤에도 시야의 가까운 평면 모서리가 충돌 구체를 넘을 수 있던 값은 해상도가 바뀔 때 보정한다. 보통 화면의 0.35m 가까운 평면은 유지한다. 건물의 실제 모델에 문이나 통로가 열려 있으면 막지 않으며 상공 통과도 가능하다.

## 검증

- 기존 근화여중 GLB(동일 SHA)의 후면, 가상 좌표 X 1430/Y 101/Z −4417m에서 같은 직진 벡터 사용. 수정 전 이동 허용 비율 1.0, 수정 후 0.895524. 실제 브라우저 키 입력으로 접근하면 Z −4394.61m에서 지속적으로 멈췄고, 장애물은 정확히 `02_Enclosure_CreamShadow`였다.
- 폭이 가상 거리 0.20m인 좁은 능선의 선행면, 그 위 객체, 일반 평탄면 내려가기/후진, 고화각·울트라와이드 가까운 평면을 수치 시험으로 추가했다. 기존 실제 GLB 벽체/쇼핑가·불국사·가시성·지역 보정 지형 테스트를 함께 실행했다.
- Chromium에서 배포용 빌드로 십원빵 점포 정면 막힘, W 지속, S 후진, E 상승 및 고도 상승 후 같은 벽 위로 통과를 실제 재현했다. 실제 배포용 번들에서 토함산 하강 테스트도 실행해 기준 지면 위 +3.20m에서 멈췄다. 근화여중 비교 도구는 배포된 학교·지형을 별도 검증 장면에 놓고 같은 비행 제어 코드를 테스트하며, 운영 전체 도시의 렌더는 아니다.

[근화여중 후면 접근](../renders/flight-geunhwa-rear-approach.jpg) · [근화여중 후면 충돌](../renders/flight-geunhwa-rear-block.jpg) · [근화여중 상공 통과](../renders/flight-geunhwa-rear-overflight.jpg) · [실제 빌드 십원빵 정면 충돌](../renders/flight-sipwon-stops.png) · [실제 빌드 십원빵 상공 통과](../renders/flight-sipwon-over-roof.png) · [실제 빌드 토함산 하강 정지](../renders/flight-toham-ground-stop.png)

```sh
node --test tests/flight-sweep-clearance-regression.test.mts tests/flight-controls.test.mjs tests/flight-solids.test.mjs tests/flight-terrain.test.mts
npm run build
MOUNTAIN=1 DEPLOY_DIST=dist PLAYWRIGHT_REQUIRE=playwright-core CHROMIUM=chromium node tests/browser-flight-solid.ts
```

후면 브라우저 검증 장면은 `tests/flight-rear-web-proof`에서 실제 지역/근화여중/근화여중 접합 지형 GLB와 현재 `src`를 Vite로 노출하여 실행한다. `PROOF_URL`, `PLAYWRIGHT_REQUIRE`, `CHROMIUM`, `SHOT_DIR`를 넘기고 `node tests/flight-rear-web-proof/run.ts`를 실행한다. 직접 카메라 위치를 바꾸는 외부 API나 다른 움직임 모드는 이 검증 범위가 아니다.
