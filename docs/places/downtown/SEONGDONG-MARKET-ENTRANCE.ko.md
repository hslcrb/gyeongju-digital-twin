# 경주 성동시장: 북쪽 서편 아케이드 입구

원화로281번길 쪽에서 보이는 **성동시장 서편 아케이드의 북향 입구 한 곳**을 만들었다. 경주 중앙시장, 옛 도심 경주역, 성동시장 동편 진입부와는 별개다. 시장 전체나 상가 건물을 교체하지 않고 사진에서 반복 확인되는 철제 정면과 짧은 차양 입구만 입체 메시로 제작했다.

## 자료와 모델링 범위

- [경주시 문화관광 공식 안내](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=193&mnu_uid=4715)의 [정면 외관 사진](https://www.gyeongju.go.kr/upload/content/thumb/20200626/34D88B8A6D7A41B2B1CAD8C1FA076C55.jpg)에서 청색 아치의 흰 글자 **경주성동시장**, 주황색 끝판, 아이보리 가로판, 금속 차양과 열린 개구부를 확인했다. 해당 사진의 임시 배너는 포함하지 않았다.
- [경주시 간판 정비 안내](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=166&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=239376&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258), [2022년 공개 외관 사진](https://m.newsprime.co.kr/section_view.html?no=571623), [2025년 공개 기사에 사용된 사진](https://www.yeongnam.com/web/view.php?key=20250430028203790)에서 이후 양쪽 인사말 **오이소! / 사이소!**, 금색 하부 패널, 청색 원형 시계를 대조했다. 기사 게재일이 사진 촬영일을 의미하지는 않는다.
- [OSM 성동시장 영역](https://www.openstreetmap.org/way/477075258), [OSM 공영주차장](https://www.openstreetmap.org/way/1167341430), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)에서 사진 오른쪽의 큰 건물과 길게 이어지는 아케이드 지붕의 상대 배치를 대조했다. 경주시 공공 지도 핀은 시장 내부를 가리켜 입구 좌표에 사용하지 않았다. [OSM 저작자](https://www.openstreetmap.org/copyright).

사진은 텍스처에 사용하지 않았다. 한글 글자를 Noto Sans CJK Bold에서 별도 입체 메시로 변환했다. 청색 아치, 하부 금색 판, 시계·꽃·왕관은 직접 만든 기하다. 두 왕관 장식은 대략적인 위치와 색을 따르는 단순화로 원본 캐릭터 아트나 로고 복제가 아니다. 시계 바늘은 고정되어 있으며 실제 시간을 나타내지 않는다.

실측도가 없어 정면 폭 약 4.56m, 최고 5.54m, 구조 단면과 정확한 설치점은 공개 항공·사진에서 추정했다. 외부로 보이는 아케이드 지붕 가장자리만 깊이 0.82m까지 만들었다. 가상 판으로 개구부를 막지 않았으며 시장 내부, 상인·손님, 개인 점포·상호·판매 정보 및 인접 도로 포장은 만들지 않았다.

## 좌표와 접지

- WGS84 `129.21595841646194, 35.84581293674523`. 기존 원점 기준 동 `447.0004516289m`, 북 `1535.9284881320m`. Three.js 좌표는 km 단위이고 북쪽이 `-Z`다. 정면은 거의 북향(방위각 약 2.8°).
- 도시 DSM 시각 Y `91.709716796875m`. 기존 수직 배율용 장소 고도 `45.8548583984375`. 좌우 기둥은 각각 DSM `91.79345703m`, `91.62597656m`에 붙고, 위쪽 프레임은 수평을 유지한다.
- GLB `seongdong-market-entrance.glb`, 장소 `seongdong-market-entrance`, 모델 포커스 `seongdong-market-entrance-focus`, Three 방향 `[.04884977,.14,-.99880614]`. 정면 간판 이름을 읽는 컷은 포털 정면 약 10~12m 바깥에서 중앙 높이 약 2.5m를 바라본다.
- 지형 교체, 도로 마스크, 시장 전체 숨김, 시가지 프록시 컷을 모두 사용하지 않는다. 가까운 OSM 건물은 주차장이며 같은 입구 프록시가 아니다. 실제 패킹된 도시 GLB에서 모형 아래 격자를 검사해 도로와 건물 레이어가 겹치지 않는 결과를 얻었다. 통행·비행 지면은 원본 상태를 유지한다.

## 검증과 재생성

Three.js `GLTFLoader`와 `MeshoptDecoder`에서 월드 앵커, 여섯 한글 메시의 순서, 두 지지점의 접지, 개구부 시선과 차양 깊이를 검사했다. 기존 패킹된 도시 DSM에서 기둥 발 위치 오차 3cm 이내 및 정면 직하 도로·프록시 비중첩을 확인했다. 두 컷은 편집용 Blender 원본을 같은 도시 지형 위에 얹은 Cycles 증거다. 배경 지표색은 프리뷰용이며 주변 상가를 렌더에 재현하지 않았다.

![성동시장 아케이드 입구 외관 정면](../../renders/seongdong-market-front.jpg)

![아치 한글과 인사판, 시계 외관](../../renders/seongdong-market-sign-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-seongdong-market-entrance.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/seongdong-market-entrance.glb -o assets/seongdong-market-entrance.glb -c -kn -km -ke -vpf -vp 20
cp out/native/seongdong-market-entrance-metrics.json data/
SEONGDONG_PROJECT_TERRAIN=assets/city-detail.glb node --test tests/seongdong-market-entrance.test.mjs
blender -b out/native/seongdong-market-entrance.blend -t 5 --python-exit-code 1 --python scripts/render-seongdong-market-entrance.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/seongdong-market-entrance-metrics.json --out docs/renders
```

[17회차 Blender 편집 원본](../../../models/gyeongju-night-facilities-17.blend). 기존 도시 지면이 올라온 다음만 아치를 표시하며 다른 현지 시장·옛 경주역과 함께 같은 캔버스에 남는다.

![서편 북향 아치와 글자 Blender Cycles](../../renders/seongdong-market-front.jpg)
