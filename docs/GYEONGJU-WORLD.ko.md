# 경주월드와 드라켄 × 무궁화호

[경주 디지털 트윈](https://twin.gyeongju.rhee.life/)에서 **경주월드**는 보문 일대와 같은 좌표계의 공원 전경을, **경주월드 정문**은 출입구 외관을 보여 준다. **드라켄 · 무궁화호**에는 가상의 무궁화호 탑승이 있다. 이 구현은 경주월드·코레일 공식 서비스를 흉내 내지 않으며, 실제 차량이 코스터를 주행할 수 있다는 주장이 아니다.

## 무슨 자료로 무엇을 만들었나

- 매표소와 출입구 위치는 [OSM 공원 경계](https://www.openstreetmap.org/way/132713406)에 포함된 공개 시설 위치와 연계했다. 동쪽에서 본 실제 전경은 [Christophe95의 현장 사진](https://commons.wikimedia.org/wiki/File:Entrance_of_Gyeongju_World_and_Draken.jpg), 반대면은 [정문 사진](https://commons.wikimedia.org/wiki/File:Gyeongju_World_entrance.jpg)을 참고했다. 사진을 텍스처로 사용하지 않고 입구 덩어리·기둥·지붕·개구부를 3D 메시로 제작했다. 현장 사진의 시기와 공개 지도 제작 시점이 다르므로 최신 시설 변경, 간판 교체, 내외부 실측 치수는 확정할 수 없다.
- [경주월드 공식 가이드](https://www.gjw.co.kr/images/contents/guidemap.pdf)는 시설 종류와 상대 배치를 확인하는 자료지만, 그림을 미터 단위 높이 또는 지상 좌표로 읽지 않는다. 건물 평면도와 도보로는 출처가 있는 지도를 이용하고 미등록 외관은 추정임을 구분했다.
- [드라켄 공식 소개](https://www.gjw.co.kr/Contents/eng_contents.php?cmsNo=ENGN100%2Fview%2F14)의 63m, 두 차례 수직 드롭과 [관람차에서 본 트랙](https://commons.wikimedia.org/wiki/File:Draken_(Gyeongju_World).jpg)을 대조했다. 지도에 있는 20개 선형 조각을 연결한 XY를 사용하고 Z와 기울기는 시각 재현을 위한 별도 모델로 만들었다. 지도 태그가 일반 철도처럼 보인다고 해서 임의의 대체 경로를 그리지 않았다. 실측되지 않은 높이·뱅킹·구조물 하중·체결부 치수를 정확한 설계값처럼 쓰지 않는다.
- 열차는 [코레일 트윈 `5d17fcc`](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/tree/5d17fcc750de13e9c26a41fc16bc542ae1992541)의 원본 `.blend`를 사용했다. 기관차와 객차를 별도 움직이는 GLB로 내보내고, 배치 비율을 조절했다. 코레일 SVG는 그라데이션을 제거하고 한 가지 진남색(#102849)으로 지정한 뒤 네 측면 로고를 실제 면으로 변환했다. [철도 원본, SVG와 모델 변환 기록](DRAKEN-KORAIL.ko.md).

## 출발부터 같은 승강장 복귀까지

[에버랜드의 티익스프레스 사례](https://github.com/hslcrb/everland-resort-digital-twin/blob/main/docs/MUGUNGHWA-T-EXPRESS.ko.md)에서 출발 대기, 탑승/빈 열차, 차체 앞뒤 대차 기준 보간, 폐곡선 정차를 가져오되 경주월드 전용 좌표와 별도로 결합했다. 목조 코스터 자산이나 에버랜드에 덧붙인 가상 회송선을 여기로 가져오지 않았다.

```mermaid
flowchart LR
  P["경주월드 · 같은 도시 장면"] --> D["드라켄 승강장 선택"]
  D --> L["원본 열차 GLB를 같은 출처에서 1회 로드"]
  L --> W["정차"]
  W --> C["탑승 또는 빈 열차 출발 · 4초"]
  C --> R["폐곡선 1바퀴"]
  R --> A["같은 승강장 복귀"]
  A --> W
  R -.-> V["운전석 · 3인칭 · 지도 시점 전환"]
  classDef park fill:#16485c,color:#fff,stroke:#71c5dd
  classDef motion fill:#633822,color:#fff,stroke:#ffaa6a
  class P,D,L park
  class W,C,R,A,V motion
```

선로와 웹 애니메이션은 Blender가 내보낸 같은 점열과 레일 단면 윗방향을 쓴다. 열차의 앞뒤 대차 위치를 서로 다른 거리에서 샘플링하고 두 점의 방향과 단면을 합쳐 회전시킨다. 종점을 출발점과 중복 저장하지 않고 거리로 감아서 브라우저 프레임 저하에도 끝 위치가 달라지지 않는다. 스케일을 줄인 열차가 다니는 모습은 가상의 연출이며 차량 윤중, 실제 바퀴 폭과 코스터 궤간 호환성, 모든 간섭의 공학적 검증은 포함하지 않는다.

공원 GLB는 초기 도시가 그려진 뒤 순차 로드된다. 열차 GLB와 경로 JSON은 승강장에 처음 들어가야 받아 오므로 도심만 보고 나갈 때 다운로드되지 않는다. 경로를 엔트리 JS에 묶었을 때 초기 gzip 전송량이 늘어나는 것을 확인한 뒤, 빌드가 같은 원본 JSON을 별도 파일로 그대로 내보내도록 바꿨다. 도중에 지도 시점으로 돌아가도 열차는 운행을 이어 간다. 정차하면 연속 렌더를 멈추고 기존 입력 기반 렌더로 돌아간다. 기존 비공개 Access 설정은 변경하지 않았다.

## Blender 한 파일과 웹 배포

통합 원본에서는 공원과 주변 도로·건물을 같은 위치에 편집할 수 있다. 공원 경계에 새 바닥을 덮지 않고 기존 DSM 지형을 사용한다. 열차는 **City · Draken × Mugunghwaho** 컬렉션에 기관차/객차 별개로 들어간다. Blender 타임라인의 Docked, Departure, Same station 마커는 브라우저와 같은 길이·가감속 모델의 키프레임이다.

GitHub에는 크기 제한에 맞춰 동일 파일을 바이트 순서대로 나눈 `models/world-source`가 있다. 아래 복원 명령은 각 조각 크기와 SHA-256, 최종 전체 SHA-256을 확인한 뒤 한 파일로 연다.

```sh
python scripts/reassemble-world-blend.py out/gyeongju-world.blend
blender out/gyeongju-world.blend
npm test
npm run build
```

## 이번에 확인한 범위와 수치

| 내용 | 결과 |
| --- | --- |
| 공개 지도에서 추출한 공원 자료 | 선·면 165개, 공개 지점 11개 |
| Blender에 만든 공원 외곽 | 건물 24채와 정문 주변 건물 1곳의 윤곽, 시설 평면 43개, 물 2곳, 내부 길 68개, 가이드 위치로만 그린 스케치 3개 |
| 드라켄 선로 | 공개 지도 선형 20개, 원본 평면 약 798.1m, 시각 높이·뱅킹이 포함된 Blender 경로 874점·약 954.3m |
| 전송 파일 | 공원 GLB 1,087,792 B, 열차 GLB 668,880 B, 경로 JSON 56,390 B |
| 통합 원본 | 47,775,293 B, 1,334개 오브젝트와 21개 최상위 컬렉션. 21개 조각을 복원해 Blender 4.3.2로 재개방. |
| 출발·도착 검사 | Blender 프레임 1 정차, 프레임 270 이동, 마지막 프레임 1075에서 두 차량 모두 같은 자리(오차 0.1mm 미만) |
| 초기 JS | 경로를 직접 포함한 시안 197.38kB gzip → 경로를 탑승 때 요청하도록 바꾼 측정 174.79kB gzip; 파일 압축 크기이지 LCP 실측이 아니다. |

공식 가이드 26개 항목별 지도 대응, 2018·2024년 사진에 따라 확인한 부분, 아직 정확한 윤곽이 없는 시설은 [출처·시설별 대조표](GYEONGJU-WORLD-SOURCES.ko.md)를 참조한다. 입구를 덮어 보행 공간을 막던 OSM 건물 외곽 하나는 지도 평면 윤곽만 남기고, 사진에 확인된 매표구와 동선은 별도의 정문 모델로 나타냈다. 청록색 광장, 비대칭 청록 돔과 사각 탑, 회색 기둥 위 빨간 별, 문·차양을 각각 분리해 사진과 렌더를 다시 비교했다. 선로 사진과 달리 보였던 색은 주황 레일과 갈색 지지주를 분리해 조정했다. 수직 단면과 비어 있는 현재 시설 정보는 근사다.

![Blender 모델의 정문. 편평한 청록 광장, 매표 동선, 오른쪽 둥근 돔](renders/gyeongju-world-gate.jpg)

![Blender 모델에서 본 드라켄. 주황 레일과 갈색 지지대](renders/gyeongju-world-draken.jpg)

![Blender에서 원본 철도 차량 양 옆의 진한 남색 코레일 로고 메시](renders/draken-korail-train.jpg)

### 웹에서 실제로 확인한 화면

| 드라켄 3인칭 주행 | 실제 운전석 메시 안 카메라 | 390px 터치 화면 |
| --- | --- | --- |
| ![같은 선로를 따라 수직 구간을 지나는 가상 열차](renders/draken-ride-chase.jpg) | ![앞 유리창 사이로 보이는 주황 레일](renders/draken-ride-cab.jpg) | ![가상 열차와 터치 조작](renders/draken-ride-mobile.jpg) |

Node 테스트 38개와 TypeScript/Vite 프로덕션 빌드를 통과했다. Chromium 1280px에서는 동일한 WebGL 캔버스 안에서 정문 보기, 승강장 탑승, 4초 대기, 1인칭과 3인칭 및 지도 시점 전환, 한 바퀴 뒤 정차와 다시 탑승을 확인했다. 390px 터치 에뮬레이션에서는 빈 열차 출발, 3인칭과 지도 시점 복귀를 확인했다(실물 모바일 기기 측정 아님). 두 폭 모두 정문을 보기 전에는 탑승 요청 0회, 승강장 접근 뒤 열차 GLB와 경로 JSON이 각 1회였다. 더 큰 도시 장면을 복원하고 지하 도로 컬렉션과 실제 네 코레일 메시를 확인했다.

후속 버전의 레일·석조 포털·용 조각을 가까이에서 보려면 [드라켄 외관 메시 정밀화](DRAKEN-EXTERIOR.ko.md)를 참고한다. 위의 표는 첫 공원 구현 버전의 기록이다.
