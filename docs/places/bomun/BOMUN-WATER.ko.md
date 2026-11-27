# 보문호: 담수 표면을 하나의 실제 메시로 교체

## 원본을 그대로 지킨 범위

보문호는 경주시 관광 안내가 지목하는 대형 인공호수다. 이번 작업은 그 호수에서 보이는 물을 개선한 것이고, 수위 관측이나 잠수 지형 복원은 아니다. [경주문화관광 보문관광단지](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=239&mnu_uid=4715), [경주문화관광 보문호반길](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=2557), [OpenStreetMap 수역 way 28419792](https://www.openstreetmap.org/way/28419792) 참조. 호안 데이터 © OpenStreetMap 기여자, ODbL. 시 자료의 호수 면적은 현장 설명이고, 아래 면적은 저장소에서 실제 로드한 경계의 투영 면적이라 동일한 수치가 아니다.

기존 `gyeongju.glb`를 Meshopt 해제한 뒤 이름이 정확히 `수역_28419792`인 수역의 연결 경계만 추출했다. 땅·산·다리·공연장·다른 연못·동해는 건드리지 않았다. North Shore 정합 지형과 물너울교도 기존 자산에 남겼다. 지역 GLB 바이트를 그대로 지켰으므로 도로·학교·노면 소유권 검증의 해시 핀이 바뀌지 않는다.

- 투영 면적: 원본 1,440,233.588㎡. 원본 279버텍스, 277삼각형 → 새 Blender 13,115버텍스, 25,017삼각형.
- 새 경계 정점과 원 경계 선분 간 거리 1mm 미만, 실제 GLB 면적 차이 0.03㎡ 미만. 분할은 호안 바깥을 채우지 않는다.
- 정지 상태의 메시 높이는 `195.49560546875` 시각화 m. 이 저장소는 지역 고도를 두 배 과장하며 이 값은 관측 수위가 아니다.
- 압축 GLB에는 하나의 메시와 호안까지의 거리를 담는 UV뿐이다. GLB 자체에 다른 지형, 새 물 바닥, 하늘, 외부 텍스처가 없다. 따로 전달되는 Blender 원본은 UV와 편집할 수 있는 물 재질·잔물결 범프를 포함한다.
- GLB 수신 실패나 이름·버텍스·UV·배치 검증 실패 시 기존 물을 숨기지 않는다. 원본 이름과 같은 정확한 호수 한 개를 확인한 뒤에만 독립 GLB가 화면 소유권을 얻는다.

## 담수로 보이게 만든 방법

동해 쪽 긴 너울, 해안 쇄파, 흰 포말 코드를 재사용하지 않았다. Blender가 호안 내부를 11m 격자에 맞춰 재삼각화하고, 브라우저의 버텍스 셰이더가 각 절점을 얕은 교차 파군으로 최대 약 0.48m 움직인다. 얕은 구간은 호안에 가까울수록 변위가 0으로 수렴한다. 동시에 프래그먼트에 짧고 더 불규칙한 바람잔물결을 한 방향으로 몰지 않고 포갠다. 아주 작아진 주파수는 픽셀 발자국에 맞춰 빼므로 멀어질수록 물결선이 뭉쳐 보이지 않게 했다.

초안에서는 평면 위아래로 파형을 만들었다. 멀리서 찍으니 지역 DSM의 **물 자체를 샘플링한 표면**과 깊이 테스트에서 교대로 경쟁해 호수 전역이 모자이크처럼 얼룩졌다. 최종 버전은 호안의 원래 높이를 유지하고 물결이 전개되는 곳에서만 매우 작게 양의 변위를 주어 겹친 수면 샘플에 파도가 계속 잘리지 않게 했다. 무조건 화면 앞으로 드러나는 깊이 테스트 해제나 임의 DSM 삭제는 쓰지 않았다. 눈에 띄는 기존 호안 지형 근사의 남은 형태도 수면을 늘려 덮어 숨기지 않았다.

- 위에서 비스듬히 보면 주변 날씨와 햇빛 각도에 맞춰 광택이 늘고, 바로 내려다보는 얕은 호안은 밑의 실제 기존 지표가 더 잘 비친다. 안쪽은 푸른 녹회색을 더 많이 남긴다. 이 깊이 전이는 호안까지 거리에서 온 광학적 근사다. 수심 측정을 가정하거나 지형을 뚫고 아래 내용을 그리는 것이 아니다.
- 표면 아래에서는 시야각에 따라 위쪽이 보이는 창과 어두운 청록 반사를 분리한다. 카메라의 지면 여유 3.2m와 건물 충돌은 기존 그대로다. DSM이 수면에 닿은 대다수 구간은 잠수 가능하지 않으며, 실제 비어 있는 모델 공간에서만 표면 아래가 보인다. 수중 지형 고증, 체적 산란, 굴절 후 화면 변위, 장면의 반사 캡처는 제공하지 않는다.
- 한 메시·한 투명 드로우를 유지한다. 두 면을 허용하되 한 번만 그리며, 기존 불투명 지표의 깊이가 우선한다. 별도의 물 반사 렌더패스, 고정 해상도 텍스처, 전체 지형 재전송이 없다. 카메라가 3km 넘게 떨어지거나 수면이 프러스텀 밖이거나 문서가 백그라운드면 물만을 위한 재렌더를 요청하지 않는다. 시스템의 동작 줄이기에서는 고정 프레임을 사용한다.

## 재현

```bash
node scripts/extract-bomun-water-outline.ts assets/gyeongju.glb /tmp/bomun-outline.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b --python-exit-code 1 \
  --python scripts/build-bomun-water.blender.py -- /tmp/bomun-outline.json /tmp/bomun-build
npx gltfpack -i /tmp/bomun-build/bomun-water.glb -o assets/bomun-water.glb -cc -noq -kn -ke -kv
node --test tests/bomun-water.test.mjs
npm run build
CHROMIUM=/path/to/chromium PLAYWRIGHT_REQUIRE=/path/to/playwright-core \
  node tests/browser-bomun-water.ts
# 개발 확인 전용 카메라 주입. 공개 번들에 이 파일을 적용하지 않는다.
npx vite build -c tests/bomun-water-viewer-proof.config.ts --outDir dist-pose
WORK_DIST=dist-pose BOMUN_POSE_PROOF=1 CHROMIUM=/path/to/chromium \
  PLAYWRIGHT_REQUIRE=/path/to/playwright-core node tests/browser-bomun-water.ts
```

BOMUN_POSE_PROOF의 첫 위치만 테스트 도구로 지정한다. 아래로 내려가는 동작과 지면 정지는 제품과 같은 자유 비행 버튼·키 입력으로 시험한다. 전체 도시와 시설에 대한 FPS 검증이 아니라, 보문 지역을 별도로 재현하고 기존 지형·관련 자산을 같이 켠 Chromium 소프트웨어 렌더 검사다.

## 검수 결과 및 렌더

- Blender 원본을 재개봉하여 유일한 수면 객체가 `MESH`이고, 13,115개 정점·25,017개 면·`ShoreOptics01` UV, 외부 라이브러리 0개를 확인했다. 동일한 메시의 배포 GLB는 108,308바이트다.
- TypeScript + Vite 프로덕션 빌드 성공. Node 검증 4/4: 원본 해시·메시 면적·경계 거리, 잘못된 대체 모델과 로딩 실패 시 기존 수면 유지, 카메라 안팎/재생 중지 검증, 기존 비행 지면 제한의 실제 DSM 값.
- Chromium의 900px·390px 뷰포트에서 북안의 움직임과 동작 줄이기를 모두 확인했다. 같은 고정 시각의 두 캡처는 바이트까지 동일했다. 일반 모드의 정지 카메라 두 프레임은 RGB 어느 한 채널에서 3/255보다 크게 달라진 픽셀이 각각 7,782개·4,876개였다. 프로그램 및 셰이더 오류는 0개다. 이 수치는 움직임 검증이지 FPS 수치가 아니다.
- 서안 (시각화 X, Z) ≈ (5,037.55, −1,771.20)m의 실제 땅은 187.45m다. 자유 비행에서 Q로 192.32m까지 내려가 물 밑면이 보였고, 계속 눌러도 190.65m에서 멈춰 실제 땅 위 3.20m를 유지했다. 모델의 실측 수심이라고 해석하면 안 된다.
- 초기 재캡처에서 동시 Chromium 실행 때문에 스크린샷 프로토콜 오류가 한 번 발생했다. 테스트에서 정확한 캔버스 범위를 잡아 제한적으로 재캡처하도록 했고, 최종 프로덕션 씬과 비행 검수 씬을 각각 통과했다.

| 뷰 | 원래 수면(대체 GLB 차단) | 새 수면 |
|---|---|---|
| 보문호 전경 | [원본](../../renders/bomun-overview-before.jpg) | [낮](../../renders/bomun-overview-after.jpg) |
| 북안 같은 카메라 | [원본](../../renders/bomun-north-before.jpg) | [낮](../../renders/bomun-north-after.jpg) · [밤](../../renders/bomun-north-night.jpg) · [390px](../../renders/bomun-north-mobile.jpg) |
| 서쪽 자유 비행 검증 | | [수면 위](../../renders/bomun-west-above.jpg) · [실제 비행으로 내려간 수면 아래](../../renders/bomun-west-below.jpg) |

![보문호 서안의 낮은 시야에서 보는 바람잔물결](../../renders/bomun-west-above.jpg)
