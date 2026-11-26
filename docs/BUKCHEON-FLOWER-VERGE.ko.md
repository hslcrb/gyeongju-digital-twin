# 북천 북안: 알천북로의 6월 초화 비탈

## 장소와 자료

알천2축구장 북쪽 맞은편, 알천북로 405 아래쪽의 공개 둔치에서 **건조한 한 비탈 1,056.28㎡만** 표현했다. 장면 중심은 WGS84 약 35.841430°N, 129.241329°E다. 기존 동부사적지 꽃단지와 서천 둔치에 겹치지 않는다. 장면은 **경주시의 2025년 6월 사진**을 참고한 계절 경관이며 방문한 날짜의 생육 상태, 개화량, 수목 위치를 보증하지 않는다.

- [경주문화관광의 2025년 6월 큰금계국 소개](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4700)는 알천북로 405 아래쪽, 알천 2축구장 건너편을 명시한다. [꽃 비탈 원거리 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202506-16.jpg)과 [가까운 꽃부리 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202506-22.jpg)을 경관 기준으로 썼다. 원사진, 이곳의 사람·표지판·카페·운동장 모델은 포함하지 않았다.
- [OSM 북천 수역 361265541](https://www.openstreetmap.org/way/361265541), [북안 자전거길 556933606](https://www.openstreetmap.org/way/556933606), [알천북로 1353619522](https://www.openstreetmap.org/way/1353619522)를 위치와 보존 경계에만 이용했다. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225181–225183, y103081–103083을 겹쳐 현존 마른 초지와 지면 자국을 구분했다. 항공 원본은 모델에 포함하지 않았다. ODbL 경계 발췌와 제공주체는 `data/bukcheon-flower-verge.odbl.json` © OpenStreetMap contributors.
- 북천 수역 데이터는 **식생 배제 검사**에만 사용한다. 이번 범위의 원 지역 GLB에는 북천 수면 메시가 없고, 날짜별 수위·수심과 하상 단면 역시 없어서 물을 추가하지 않았다. 기존 육지·강·길·호수, 자전거 통행 조건은 어떤 값도 변경하지 않았다. 실제 Blender 검수에는 기존 DSM과 인접 도로·포장 메시 일부를 참조로만 불러왔다.

## 만들고 확인한 것

- 약 104m 길이의 짧은 구간에 실제 줄기·낱잎·기부의 가는 풀잎·가운데 둥근 꽃판·8갈래 톱니 꽃잎을 각각 입체로 만들어 배치했다. 실제 자연의 포기 수를 재었다는 뜻이 아니라 자료에 맞춘 대표 배치다. 꽃이 있는 메시 세 종류 4,132포기, 녹색 잎 위주 753포기, 총 **4,885개 뿌리**. 사진이나 평면 노란색 판으로 대체하지 않았다.
- 정확히 동일한 변환을 쓰는 107개 원근 쌍. 배치마다 전환 거리를 조금 다르게 두고 좁은 전환대에서 히스테리시스를 걸었다. 멀리서도 원래 뿌리에 낮은 가지와 같은 모양의 꽃잎이 남는다. 실제 렌더에 쓰는 정점·인스턴스 위치는 Meshopt 손실 없이 저장했다. 4,885개 중 4,880개는 102개 GPU 인스턴스 묶음이고, 가장자리 5개만 개별 객체다. 독립 GLB는 370,656바이트이며 대체 수면·도로·패치 지형을 담지 않는다.
- 간과하기 쉬운 영역도 따로 확인했다. 수역까지 21.39m 이상 떨어진 식생 자리만 선택했다. 실제 배치된 뿌리의 수역 이격은 최소 21.965m, 보호 선 여유 외에 0.872m 추가 이격. 기존 아스팔트 메시까지 건조 구역 경계 14.33m, 기존 포장 메시까지 1.65m로 겹치지 않는다. 실제 배치 376개 표본에서 원 DSM 접지의 설계 오차는 최대 0.861mm이며 원 도로 메시와 충돌하지 않았다. 이 값들은 가상 모델의 좌표 검사이지 현장 측량 정밀도가 아니다.

## 편집 · 렌더 · 적용

- `models/bukcheon-flower-verge.blend`: 개별 편집이 가능한 뿌리 배치, 4종별 원형, 107개 spatial batch와 원형의 근·원 재사용 구조 포함. 검수 전용 원 지형/도로 컬렉션은 GLB에 포함하지 않는다.
- `models/bukcheon-verge-slope.jpg`와 `models/bukcheon-verge-petals.jpg`: 각각 낮게 내려다본 비탈과 실제 꽃 중심에 카메라를 둔 좌표 기반 Blender Cycles 1120×720 렌더.
- `assets/bukcheon-flower-verge.glb`, `src/bukcheon-flower-{places.json,lod.ts}`: 지역 렌더에 기존 두 지점과 구별되는 ‘초여름 큰금계국 비탈’/‘큰금계국 꽃잎 가까이’ 조망점. 신규 로드가 실패하면 기존 도시와 북천 주변을 그대로 표시한다. 무조건 미리 로드하거나 현재 날짜를 강제로 6월로 변경하지 않는다.
- 실제 로컬 생산 Chromium WebGL (SwiftShader) `models/bukcheon-verge-web-{desktop,mobile,detail}.jpg`: 770px·390px 초지 17개 근경/90개 원경, 꽃 확대 25/82, PC 휠 원경 0/107과 전역 복귀. 별도 서천으로 이동과 모델 로드 실패 시 기존 지역 유지도 검사한다. Node 지리·접지·원근 테스트 3개와 `npm run build`(TypeScript 및 Vite) 통과.
- `scripts/extract-buk.py`는 항공에서 확인한 건조 범위를 OSM 힌트와 겹쳐 지오메트리를 기록한다. `scripts/extract-buk-terrain.mjs`로 원 GLB 지면/도로를 추출한다. `scripts/build-buk.py`는 Blender 생성, `scripts/pack-buk.mjs`는 Meshopt 패킹, `scripts/meta-buk.py`는 앱 카메라 생성. Blender Python Shapely 경로는 `BLENDER_VENDOR`. `scripts/prepare-buk.py`는 현재 체크아웃의 컴포넌트와 한 번에 통합할 표준 패치를 생성한다.
