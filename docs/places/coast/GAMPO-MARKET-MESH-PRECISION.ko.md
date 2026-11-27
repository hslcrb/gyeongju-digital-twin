# 감포공설시장 간판·차양 깨짐 복구

감포공설시장의 푸른 현판에 하얀 글자가 조각나고 차양과 창호가 찢어져 보이던 문제를 고쳤다. 같은 좌표와 촬영 구도로 실제 웹 뷰어에서 확인했다.

| Chromium SwiftShader | 수정 전 | 수정 후 |
| --- | --- | --- |
| 1,280px | [전면](../../renders/gampo-market-base-1280.jpg) | [전면](../../renders/gampo-market-candidate-1280.jpg) |
| 390px | [전면](../../renders/gampo-market-base-390.jpg) | [전면](../../renders/gampo-market-candidate-390.jpg) |

## 원인과 조치

- 현판은 월드 동쪽 약 26.28km 지점에 있다. 이전 GLB는 월드 km 위치에 부동소수점 Meshopt 양자화를 적용했다. 원본 Blender에서 실제 두께가 약 26mm인 첫 글자는 기존 GLB를 복원할 때 1.719m의 앞뒤 폭으로 찌그러져 패널을 관통했다. 같은 현상이 얇은 차양 띠와 창호에서도 재현됐다. 이곳의 감포 기본 GLB에는 조사 범위(약 43×68m)에서 겹치는 건물 벽·지붕 메시가 없었다.
- 시장 GLB의 정점만 앵커 상대 **m**로 옮겨 16비트 부동소수점 위치 압축을 적용하고, GLB 루트에 기존 앵커와 0.001 배율을 기록했다. 배포 파일은 220,516바이트다(기존 132,608바이트). Meshopt, 전체 노드 이름, 월드 좌표 및 지형·도로는 유지한다. 첫 글자의 두께는 다시 약 26mm이고, 여섯 글자 모두 패널 앞에 정상적으로 분리됐다.
- [경주시 전통시장 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/tradiMarket5.jpg)처럼 중앙의 흰 지붕 날개를 현판 위쪽·뒤쪽에 두어, 글자 위치에서 실제로 가려지던 부분도 바로잡았다. 시장 내부나 점포를 지어내지 않았다. 입구는 외부 차양과 뒤로 들어간 불투명 차폐판으로 표현한다. 실제 건물 치수 실측은 아니다.
- 독립된 회귀 검사는 기존 GLB에서 글자 폭 검사 실패, 새 GLB에서 통과했다. 기존 지형 접합·차폐·아스팔트 검사도 통과했고 원본 Blender를 다시 열어 외부 메시 31개를 확인했다. 브라우저 캡처는 같은 기존 앱에서 감포 지형·시장·용오름광장·바라다·감포읍사무소 응답을 제공하고 시장 GLB만 바꾼 국소 비교이며 전체 운영 검증은 아니다. 해당 화면에서 감포읍사무소 기존 대체 면 10개와 용오름·바라다 지형 연결은 유지됐다.
- 주변 발행 GLB 구조도 확인했다. 감포읍사무소·용굴·등대 등은 이번 시장과 동일한 월드 단위 양자화 방식이 아니었으며, 광역 감포 지형과 해안은 자체 도로 및 소유 검증이 있어 이번에 다시 압축하지 않았다.

## 재생성

```sh
node scripts/sample-gampo-public-market.ts out/gampo-market-terrain.json
blender -b --python-exit-code 1 --python scripts/build-gampo-public-market.py -- out/gampo-market-terrain.json out/gampo-market --mesh-only
node scripts/pack-gampo-market-local.mts out/gampo-market/gampo-public-market-exterior-raw.glb out/gampo-market/gampo-public-market-placement.json assets/gampo-public-market-exterior-city.glb
node --test tests/gampo-public-market.test.mjs tests/gampo-market-world-precision.test.mts
```
