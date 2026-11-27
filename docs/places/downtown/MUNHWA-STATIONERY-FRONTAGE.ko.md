# 문화문구, 대릉원 정문 옆 골목에서 보이는 앞면

## 외관과 확인 범위

포석로 본선의 기존 상가를 한 번 더 만드는 대신, 황남동 **포석로1092번길 62-4** 문화문구의 한옥 외관을 더했다. 황남빵·황남샌드·료미·미실카페와 별개의 장소다. 근처 카페 솔이나 비옷, 대릉원 입구 시설의 외관을 복제하지 않았다.

동쪽 골목에서 보이는 부분은 흰 담, 수직 널로 만든 목문, 검은 테두리의 상·하단 표찰이다. 위쪽은 지붕 모양 표식과 ‘문화문구 / 소품샵’, 아래는 ‘慶州 / Boutique de cadeaux / Tourist shop / 문화문구 / 文化文具’를 분리했다. 글꼴과 자간은 정사 사진이 없어 근사했지만, 활자를 원본 사진에서 자르거나 텍스처로 붙이지 않고 얇은 메시로 만들었다. 한옥 남쪽 면의 밝은 회벽, 황갈색 문살과 종이, 낮은 툇마루 판재와 돌 받침도 각각 메시다. 회색 암키와 403장(31열 × 13단), 겹친 수키와, 처마 끝과 서까래 단면은 원 건축을 통째로 바꾸지 않고 사진에서 보인 경사면만 모델링했다. 사람, 상품이나 사진 속 이동식 소품, 내부, 영업 정보, 출입·운영 방식, 정원 식재의 추정 복제는 포함하지 않았다.

## 근거와 한계

- [경주시 월간황리단, 문화문구 소개](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=657&bbsId=6)에서 상호와 주소 확인. [골목 표찰 사진](https://gyeongju.go.kr/hwangridan/images/monthly/202510/img_44.jpg), [툇마루와 창살](https://gyeongju.go.kr/hwangridan/images/monthly/202510/img_46.jpg), [처마 아래](https://gyeongju.go.kr/hwangridan/images/monthly/202510/img_42.jpg)를 외관 참고로 대조했다.
- [같은 주소 최근 외관 기록](https://im-bell.tistory.com/4?category=1358750)의 마당 사진과 [카카오 공개 등록 지점](https://place.map.kakao.com/1941791433)을 대조했다. 등록 지점 129.21487968E, 35.83527922N는 남쪽 마당이며, 간판 자리의 측량점이 아니다.
- [OpenStreetMap 호스트 way 1481128577](https://www.openstreetmap.org/way/1481128577), [동쪽 골목 1573419804](https://www.openstreetmap.org/way/1573419804). © OpenStreetMap contributors, ODbL. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)는 골목, 마당, 외피의 상대 배치 확인에만 사용했다. 공개 사진이나 지도 타일의 원본 픽셀은 배포하지 않는다.
- 간판·재질·창살 배치는 각각 외관 사진에서 확인된다. 고정 표찰의 정확한 위치나 치수는 현장 측량이 아니며 항공과 골목 단면에 맞춘 근사다. 새 담과 표찰이 실제 보존된 도로 메시를 침범하지 않게 초안에서 0.67m를 대지 쪽으로 물렸다. 옆 건물 전체나 뒤쪽을 고증하려 하지 않았다.

## 공간 배치와 구현

| 항목 | 값 |
| --- | --- |
| Place / GLB focus | munhwa-stationery-frontage / munhwa-stationery-frontage-focus |
| 골목 쪽 새 관람 초점 WGS84 | 129.2149326289 E, 35.8352396674 N |
| 현 세계 앵커 | E 351.12 m, N 364.77 m / 시각 Y 86.72802734375 m |
| 바닥 높이 변환 전 값 / 관람 Place 높이 | 43.364013671875 / 44.039013671875 |
| 골목 쪽 방향 (Three) | [+0.99234216, +0.17, +0.12351938] |
| 경주 원점 / 축 | 129.211 E, 35.832 N; x 동, y 위, −z 북; m × 0.001 |

원 도시 데이터 city-detail.json.gz에서 같은 OSM 호스트의 남쪽 두 꼭짓점을 읽고 변 앞에 얕은 외피를 맞췄다. 낮은 기존 지붕의 남쪽 앞부분만 새 지붕 아래 가려지고, 뒷면과 이웃 매스는 남는다. 건물·도로·수목·DSM을 하나도 숨기거나 잘라내지 않는다. 실제 클라이언트 Meshopt 버전으로 지붕 앞뒤 레이, 마루 받침 위치 12곳의 DSM 접지, 표찰 텍스트 메시, 과거 상가/유적 레이어와 비중첩을 검사했다. 도심 원래 골목과 도로 상세 팩 아스팔트가 실제로 주변에 있는지 확인한 뒤, 삼각형 단위 2D 분리축 검사를 수행했다. 옆 도로나 기존 가게를 지우거나 도로 데이터와 추후 어긋나는 구멍을 만들지 않았다. 첫 카메라는 골목 반대쪽 모델 벽을 통과했으므로 이웃을 지우는 대신 초점에서 x로 4m, y로 1.15m, z로 −0.25m인 짧은 상대 위치로 바꿨다. 실제 도시와 도로가 로드된 WebGL 데스크톱 1280×768 및 모바일 390×844에서 위·아래 표찰과 목문이 가려지지 않는지 확인했고, 카메라에서 7개 메시 목표로 쏜 시야 레이를 Node 검사에 추가했다.

### 빌드와 재현

1. 4.3.2 이상 Blender에서 scripts/build-munhwa-stationery-frontage.py를 headless로 실행한다. 인자는 디코드한 **실제 city-detail.glb**의 --terrain, 저장소 scripts/road-ground.py의 --ground-script, 한글 NotoSansCJK-Regular.ttc의 --font, --out out/native.
2. 결과 GLB는 node_modules/.bin/gltfpack의 -c -kn -km -ke -vpf -vp 20으로 assets/에 내보내고, metrics JSON은 data/로 복사한다.
3. 패킹된 주변 자산이 assets/에 있어야 한다. Node에서 MUNHWA_PROJECT_ASSETS=assets node --test tests/munhwa-stationery-frontage.test.mjs를 실행한다.
4. 원본 .blend를 연 headless Blender에서 scripts/render-munhwa-stationery-frontage.py를 실행한다. --terrain, --ground-script, --metrics data/munhwa-stationery-frontage-metrics.json, --out docs/renders. 렌더링은 Cycles CPU / 48 samples / 1300×780. 배경 지표와 하늘은 점검에만 쓰며, 미리보기용 카메라와 빛을 GLB에 넣지 않는다.

![남쪽에서 본 회벽·나무 문살·툇마루](../../renders/munhwa-stationery-south-hanok.jpg)

![골목에서 본 검정 테두리 표찰과 백색 담·목문](../../renders/munhwa-stationery-alley-sign.jpg)
