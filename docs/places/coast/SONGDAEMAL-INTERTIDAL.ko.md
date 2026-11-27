# 감포 송대말 · 갯바위, 너울, 물의 접점

## 감포 안에서 확인한 곳

[경주시 2025년 7월 감포항 답사](https://gyeongju.go.kr/tour/page.do?mnu_uid=4701)의 [물가에서 본 사진](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-13.jpg)과 [위에서 본 사진](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-14.jpg)을 함께 봤다. 같은 송대말 곶의 적갈색·회갈색 바위, 조밀한 세로 결, 낮고 가파른 판상면, 물가와 이어지는 청록색 물의 차이를 확인했다. 개별 사진의 조위, 바람, 수심, 가까운 맨눈 사진의 정확한 촬영 방위는 알 수 없다. 공개 사진의 배경·사람·색을 텍스처로 복사하지 않았다.

[경주시 해파랑길](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742)에서도 송대말을 등대와 많은 갯바위가 함께 있는 감포 쪽 곶으로 설명한다. 기존 척사 북쪽 모델은 바닷물에서 떨어진 건조한 암반 세 무더기이고, 오류고아라·전촌솔밭·나정의 모래 해변과는 별개다. 양남 읍천·관성은 감포를 대체할 장소로 사용하지 않았다. 사진에 보이는 옛 수족관의 인공 벽, 출입 동선, 등대 건물에는 손대지 않았다.

위치는 기존 data/songdaemal-lighthouse-exterior.json에 저장된 공개 항공영상 기반 네 외곽과 [OpenStreetMap 해안선 576409430](https://www.openstreetmap.org/way/576409430)(© [OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright))을 유지했다. 바탕 높이와 물이 그려지는 곳은 지역 개요가 아니라 실제 화면에 장착되는 assets/gampo.glb의 DSM과 해면 메시를 읽었다. 좌표 [129.511…°E, 35.806…°N] 근처 곶의 일부다. 각각의 바위를 측량한 것이 아니며 기존 사진 추적 바깥으로 암초를 늘리지 않았다.

## 모델과 물

기존의 몇 개 색으로 칠한 넓은 면과 네모 조각 19개를 네 개의 닫힌 Blender 암반 메시로 바꿨다. 0.47m 격자가 이미 찍힌 바깥선을 바꾸지 않고 그 안쪽만 잘게 자른다. 빗겨가는 결, 깊이가 다른 옆 골, 낮은 바위마루, 해수면이 드나드는 옆면을 불균일하게 만들었다. 돌 색은 정점에 두고 Blender용과 웹용이 같은 원본을 읽는다. 중간에 블렌더 바닥까지 윗면과 같은 해상도로 중복해 넣었던 부분을 **낮은 바닥의 경계 연결만**으로 줄여 외부에 실제 보이는 면의 세부를 버리지 않았다.

별도 바닷물이 아니라 기존 감포 해면 폴리곤 안쪽에서만 그리는 얇은 접촉 메시다. 암반 세 구역 바깥 17m 이내에서 거리에 따라 위치별 색과 투명도를 페이드했다. 배포 모델은 암반 4개와 접촉층 1개뿐이고, 숲·등대·도로·다른 물이나 외부 이미지를 포함하지 않는다. 물의 정점 너울·파도 방향·거품·날짜 빛은 기존 east-sea.ts의 클럭에 연결했다. 늦어지거나 빠지는 거품은 바위를 따라 잠깐 보이게 하고, 돌의 높은 부분은 밝은 마른 색으로 남겼다. 초안의 접촉층을 시각화 0.30m에 두었더니 낮은 암반을 많이 가려 0.18m로 낮추었고, 미세하게 겹친 원 해면보다 내려가서 깜박이지 않도록 최대 하강만 제한했다. 밀물·썰물 관측, 쇄파 유체 해석, 수심·수중 암반 지도는 아니다.

scripts/intertidal-rock-kit.py의 rock()과 wash()는 감포 지명 없이 투영 외곽·지형 샘플·해면 영역을 인자로 받는다. 날짜 환경을 재사용하는 src/rock-coast.ts도 지점 좌표를 내장하지 않는다. 다른 해안에 같은 돌 형상을 무조건 복사하지 않고, 새 사진과 지형 근거가 있는 곳에 같은 제작 방식만 적용할 수 있다.

감포 지형·기존 송대말 자산·새 암반(정점 색을 가진 바위 4개와 접촉 물 1개)이 함께 로드된 경우만 바꾼다. 실패 시 기존 암반을 보이게 두며, 정상 교체해도 등대와 먼 해안은 기존 그대로다. 거품 층은 자유 비행의 바닥으로 잘못 쓰이지 않고, 암반 면은 기존 지면 여유와 합성한다. 새 태양·카메라·나무·시계는 배포 장면에 추가하지 않는다.

## 재현

```bash
node scripts/unpack-world-glbs.mts out/songdaemal-reference gampo.glb songdaemal-lighthouse-exterior.glb
BLENDER_VENDOR=/path/to/Blender-Python-compatible-Shapely blender -b -t 4 --python-exit-code 1 \
  --python scripts/build-songdaemal-rock-shore.blender.py -- \
  data/songdaemal-lighthouse-exterior.json out/songdaemal-reference/gampo.glb out/songdaemal
npx --no-install gltfpack -i out/songdaemal/songdaemal-rock-shore.raw.glb \
  -o assets/songdaemal-rock-shore.glb -cc -noq -kn -km -ke -kv
node --test tests/songdaemal-rock-shore.test.mjs
npm run build
CHROMIUM=/path/to/chromium PLAYWRIGHT_REQUIRE=/path/to/playwright-core \
  node tests/browser-songdaemal-rock.ts
```

GLB 위치 양자화를 강하게 걸면 가는 파편의 모서리 둘이 같은 점에 합쳐지는 경우가 있었다. 림을 정확히 닫은 메시를 보장하기 위해 최종본은 위치 양자화를 끄고 Meshopt 압축만 사용했다. 원본 gampo.glb SHA-256은 b629580951fd27e6f53b6b5b71df00e354e7f5f2272655dc3fc74e1e55f75226, 바뀌지 않는 구등대/신등대 GLB SHA-256은 1d4f030a9c503d46b89dafbc180687b7e76a09ff3cafeb55d35276f6ffeef46f다.

## 검수 렌더와 수치

| 비교 | 기존 | 이번 변경 |
|---|---|---|
| 동일 카메라 · Chromium 데스크톱 | [전](../../renders/songdaemal-rock-web-before.jpg) | [후](../../renders/songdaemal-rock-web-after.jpg) |
| 동일 카메라 · Blender Cycles | [전](../../renders/songdaemal-rock-cycles-before.jpg) | [후](../../renders/songdaemal-rock-cycles-after.jpg) |
| 모바일 뷰포트 390px |  | [후](../../renders/songdaemal-rock-web-mobile.jpg) |

![송대말 갯바위 및 너울 접합 검증](../../renders/songdaemal-rock-web-after.jpg)

- 새 파일은 933,316바이트. Blender에서 외부 라이브러리 없이 다섯 메시로 재개봉했다. 닫힌 암반 네 개의 원시 면은 각각 7,862·2,583·5,815·2,275개다. 물 삼각형 2,569개의 중심을 실제 감포 GLB 해면에 광선을 쏴 전부 겹침을 확인했다. 새 해면을 대표하는 추가 텍스처 요청은 0개다.
- TypeScript와 Vite 프로덕션 번들, 단위/실제 GLB 검사 3건을 통과했다. 디스크 때문에 로컬 증명은 Vite의 전체 공용 파일 복제를 없애고 원본 공용 파일을 그대로 제공했으며, 빌드 설정과 코드 번들은 동일하다.
- Chromium WebGL에서 감포 지형이 빠지면 새 레이어가 대기 처리되고, 새 GLB가 누락되면 종전 암반이 유지됐다. 정상 모델은 850px/390px 뷰포트에서 렌더 및 자바스크립트·셰이더 오류 0개를 확인했다. 동작 줄이기에서는 같은 두 캡처가 바이트까지 같았다. 동작을 허용했을 때 암반과 해면 영역의 두 프레임에서 RGB 어느 채널이든 3/255를 넘게 다르게 나온 화소는 각각 44,520개·11,969개다. 기존 동해 시계를 공유하므로 이 숫자는 암반 재질만의 별도 성능 테스트가 아니다.
- Blender Cycles는 공유 파도 시뮬레이터를 실행하지 않는 정지 물의 재질 검수다. 렌더러에 없는 OIDN 후처리를 처음 설정했을 때 오류가 발생하여, 16 샘플 기본 렌더로 전후 이미지를 다시 생성했다.

추가 검증: 감포 상위 물의 해안거리 기반 변위를 접촉면에서도 재사용하도록 정점색의 R 채널에 같은 범위 해안 거리를 별도로 담았다. G 채널의 17m 접촉 가중치는 거품과 투명도에만 계속 쓰인다. 해면 두 장이 다른 방향으로 뚫고 올라와 보이는 문제를 줄였으며, 접촉층이 원 해면 밖으로 나가도록 넓히지 않았다.
