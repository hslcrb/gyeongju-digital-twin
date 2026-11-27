# 프리미엄댄스학원 · 중앙로29번길 4의 동쪽 외관

경주시 **중앙로29번길 4, 노동동 104-2**의 기존 OSM 윤곽과 학원 공식 2층 위치는 유지했다. 예전 모델은 골목 쪽인 남쪽 벽에 확인되지 않은 간판과 창을 붙이고 2층에 지붕을 올렸다. 이번에는 실제 도로 영상에서 읽은 중앙로 쪽 동쪽 입면과 주소 건물의 지상 3개 층을 Blender 메시로 만들었다.

## 장소와 입면을 확인한 근거

| 구분 | 확인한 자료와 범위 |
| --- | --- |
| 학원 주소와 층 | [학원 공식 채널](https://www.youtube.com/channel/UCBatunD4YgAwzy8Xrd1ucOw)과 [학원 공식 발표회 안내](https://www.youtube.com/watch?v=Oo0stoH4yKY)는 주소를 중앙로29번길 4, 2층이라고 안내한다. [같은 주소의 도로명·지번 대조](https://findby.co.kr/details/38154-471304716089-st-652b12fc8c641f9e388efc9e). |
| 건물 외곽과 층수 | 기존 [OpenStreetMap 윤곽 1479834501](https://www.openstreetmap.org/way/1479834501)을 사용했다. [주소별 공개 건축물대장 요약](https://juso.zzxxccvv.com/a/%EA%B2%BD%EB%B6%81/%EA%B2%BD%EC%A3%BC%EC%8B%9C/%EC%A4%91%EC%95%99%EB%A1%9C29%EB%B2%88%EA%B8%B8/4)은 지상 3층·지하 1층, 철근콘크리트, 1994년 사용승인으로 표시한다. 원본 실측도나 실제 층고는 확보하지 않았다. |
| 동쪽 학원 입면 | [카카오맵 중앙로 로드뷰, 남쪽 촬영점](https://map.kakao.com/link/roadview/35.84263,129.211656) 1187221224, **2024-10-31**. 사진을 서쪽으로 돌리면 2층의 긴 흰색 ‘프리미엄 댄스학원’ 간판과 각진 표식, 넓은 창, 남쪽 구석의 작은 흰색 간판, 지면에 있는 별도 유리문의 ‘PREMIUM DANCE STUDIO’ 세 줄이 보인다. |
| 같은 건물의 동쪽 상가와 상부 | [카카오맵 중앙로 로드뷰, 북쪽 촬영점](https://map.kakao.com/link/roadview/35.842681,129.21161) 1187221220, **2024-10-31**. 동쪽의 짙은 외장, WELLMADE 입체 문자와 별도 쇼윈도, 연회색 상부 패널·청록색 창 띠·적갈색 지붕 끝을 대조했다. [같은 주소의 2026년 9월 업체 공개 목록](https://www.114.co.kr/life/localBillStore/detail/522831)은 ‘웰메이드 경주점’을 같은 건물로 표기한다. |

## 무엇을 만들었나

- 동면 남단의 학원 출입 유리문과 세 줄 레터링, 작은 한글 입구판, 2층 대형 한글 간판, 관찰된 도형 표식을 각각 편집할 수 있는 메시로 제작했다. 가로창의 깊이·멀리언·하부 난간 윤곽을 분리했다.
- 1층 의류점의 문과 창, 검은 가로 차양·상부의 별도 WELLMADE 입체 문자, 3층의 연회색 메짐 패널과 청록 창호 및 적갈색 파라펫을 모델링했다. 층수는 확인했고, 높이와 구획·창 폭·도장색 등 수치는 사진의 비율에 맞춘 근사다.
- 건물 번호의 OSM 평면을 옮기지 않았다. 기존 씬에서 입구가 인접 노면보다 낮던 문제는 중앙로 도로 GLB의 직접 표본을 기준으로 문턱을 올려 보정했다. 기반은 기존 DSM까지 내려가고 북쪽 낮은 길을 따라 문턱의 경사를 준다. 이는 **디지털 지형 맞춤**이지 실제 측량 표고가 아니다.
- 남쪽과 서·북쪽 및 지붕 상면은 확인이 부족한 부분으로 중립적인 매스에 머물렀다. 실내, 계단 동선, 지하층 공간, 광고물, 연락처, 사람, 사진 이미지나 저작권 대상 원본 텍스처는 넣지 않았다. 재현 상태 기준은 **2024년 10월 관측**이므로 그 이후 간판 교체 여부나 현재 영업 상태를 보장하지 않는다.

## 같은 카메라의 Blender 비교

| 종전: 동면이 비어 있던 도식 | 이번: 날짜가 확인된 영상에서 대조한 동면 |
| --- | --- |
| ![기존 모델의 중앙로 측 빈 동면과 2층 높이](../../renders/premium-dance-front-before.jpg) | ![3층, 동쪽 학원 간판과 웰메이드 쇼윈도가 있는 Blender 렌더](../../renders/premium-dance-front-after.jpg) |

![동쪽 남단의 별도 학원 유리문, 세 줄 입체 문자, 작은 입구판을 동남쪽에서 본 Blender 렌더](../../renders/premium-dance-entry-after.jpg)

## 검수와 재현

- [독립 Blender 원본](../../../models/premium-dance-building.blend): 외부 라이브러리 없이 다시 열리는 78개 메시(렌더용 지표 2개 포함). [기존 다섯 장면 통합본](../../../models/gyeongju-schools-gampo.blend)에도 다른 4개 장면을 그대로 둔 채 학원 장면만 교체했다.
- [Meshopt GLB](../../../assets/premium-dance-building.glb): 208,944바이트, 76개 모델 메시. QA 지표·카메라와 외부 참조는 내보내지 않았다.
- Three.js Node 시험 3개에서 3개 층, 닫힌 OSM 윤곽과 기초 경계 유지, 한글 메인판과 별도 출입문의 광역 위치, Meshopt와 무이미지 검증을 통과했다. 문턱은 인접 도로 표본보다 0.079m 높고, 입구 주변 도로 수직 검사 108점에는 공용 차도 투영이 없었다. OSM 윤곽 남동쪽 모서리와 기존 중앙로 도로 모델의 투영은 일부 불일치한다. 주소·도로 메시를 임의로 옮기지 않았고, 해당 지점의 새 상부 돌출부와 도로는 6m 넘게 떨어진 것을 확인했다.
- 공개 자료: OSM 원본 © OpenStreetMap contributors (ODbL). 간판 글자 메시의 저작용 글꼴은 Noto Sans CJK 및 Liberation Serif의 시스템 설치본이며, 글꼴 파일과 참조 사진을 결과물에 복제하지 않았다.

```sh
blender -b --python-exit-code 1 --python scripts/build-premium-dance-building.py -- /tmp/premium-dance --render
npx --no-install gltfpack -i /tmp/premium-dance/premium-dance-building.raw.glb -o /tmp/premium-dance/premium-dance-building.glb -cc -kn -ke -vpf -vn 12
node --test tests/premium-dance-building.test.mjs
```

이전 버전의 동면도 비교 렌더하려면 생성 스크립트에 `--before /path/to/prior/premium-dance-building.blend`를 덧붙인다. 다섯 장면 통합 파일의 학원만 바꿀 때는 기존 파일을 먼저 열고 새 학원 파일과 별개 출력 경로를 전달한다.

```sh
blender -b models/gyeongju-schools-gampo.blend --python-exit-code 1 --python scripts/refresh-focused-dance-scene.blender.py -- models/premium-dance-building.blend /tmp/gyeongju-schools-gampo-refreshed.blend
```
