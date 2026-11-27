# 경주시청 · 공영주차장 쪽 마당과 본관 붓글씨

기존의 본관·신관·증축관·별관은 다시 그리지 않았다. 본관 정면 상부의 **역사를 품은 도시, 미래를 담는 경주** 입체 글씨와 골드 장식, 앞마당의 낮은 말뚝, 공영주차장 쪽의 노면·발길·주차선·청색 도색·남쪽 연석을 같은 청사 GLB에 보강했다. 공영주차장의 잔여면·운영·차량 동선이나 실제 주차 구역 표준은 안내하지 않는다.

## 출처와 판단

- 사용자가 제공한 정면 사진에서 옅은 석재 상부 띠에 붙인 불규칙한 검은 붓글씨와 양 끝 장식, 마당 쪽 낮은 금속 말뚝을 확인했다. [경주시의 시정 슬로건 발표](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=135759&parm_mnu_uid=1334&step=258), [시 공식 매거진](https://www.gyeongju.go.kr/webzine/GJstory/vol162/html/post/3893.html)으로 문구와 띄어쓰기를 대조했다. 촬영 시기와 현행 부착 상태가 같다고 단정하지 않는다.
- [경주시 청사 공중 사진](https://www.gyeongju.go.kr/design/ko2019/img/sub03/sf.jpg), [공영주차장 안내](https://search.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=3863), [공개 항공 지도](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)에서 본관 앞에 공영주차장이 놓인 사실과 양쪽 주차 줄 사이 보행 폭, 밝은 연석을 확인했다. 공중 사진의 보이는 배치를 현재 주차 용량, 구획 번호나 용도 데이터로 쓰지 않았다. 양정로 등 외부 차로와 주변 건물은 기존 지도 그대로다.
- 문구는 [나눔손글씨 붓체(SIL OFL 1.1)](https://github.com/google/fonts/blob/main/ofl/nanumbrushscript/OFL.txt)로 독립 구성해 작은 두께가 있는 글자 메시로 만들었다. 실제 글씨의 선을 한 획씩 따라 그리거나 시의 공식 디자인 파일을 복제하지 않았다. 양끝 금빛 잎 장식도 독립적인 형상 해석이다. 사용자가 첨부한 사진, 공식 사진과 항공 지도, 폰트 바이너리는 Blender·GLB에 넣지 않았다.
- 사용자 사진에서 보이는 임시 현수막, 사람, 차량, 번호판, 카메라나 기타 운영 장비를 옮기지 않았다. 덧댄 범위는 외부 관람 시 보이는 공간뿐이다.

## 메시, 이음과 성능

- 주차 블록은 앞쪽 기존 포장 끝에서 떨어진 지역 좌표의 바깥 범위 약 70m × 34m를 사용한다. 마당 노면·주차선·보행 띠·연석을 Blender에서 별도 메시로 만들고, 빗물 방향이 없는 공중 평면 대신 기존 Copernicus DSM의 각 지점 표고에 맞췄다.
- 첫 시안은 공중사진만 보고 전체 포장 판을 만들었다. 실제 월드의 주차장 내부 일부에는 기존 도로 삼각형이 DSM보다 약 0.39m 위에 있었다. 새 포장을 억지로 올리거나 원본 도로를 지우지 않았다. 현재 중앙·동북 도로 에셋에서 추출한 28개 삼각형을 평면 절단기로 사용해 주차선과 횡단 띠·연석이 원 도로를 덮지 않게 표시의 경계를 잘랐다. 도로 타일을 불러오기 전에 녹색 지면이 비쳐 주차면이 쪼개지지 않도록 바탕 아스팔트는 원 도로보다 낮게 연속시켰다.
- 기존 87개 메시의 월드 좌표 삼각형 지문이 모두 동일하다. 84개 포장 수직 표본은 DSM 약 32mm 위에 있다. 그중 기존 도로가 있는 28개 표본에서 원 도로 아래 최소 345mm에 바탕이 있고, 새 표시와 겹치는 도로 표본은 0개다. 종방향 실측치나 도로 중앙선 이격이 아닌 두 프로젝트 메시 간 비교다.
- 열린 글꼴 곡선에 넓은 베벨을 걸었던 첫 GLB는 3.04MB였다. 실제 눈높이에서 거의 보이지 않던 글자 베벨을 없애고 곡선 세분을 줄여 검은 자획과 두께를 유지하면서 최종 Meshopt GLB를 **1,588,352 B**로 줄였다. 기존 대비 205,712 B 추가이며 원 캠퍼스의 표면은 단순화하지 않았다.

## 렌더 비교

같은 Blender 카메라·렌즈·조명을 쓰고 추가 컬렉션만 켰다. 아래 사진이 아니라 실제 Blender 모델 렌더이며 비교용 지형과 기존 아스팔트 표본을 포함했다.

| 카메라 | 기존 | 추가 후 |
| --- | --- | --- |
| 양정로 쪽 공개 마당 | [이전](../../renders/cityhall-public-parking-before.jpg) | [마당·주차장](../../renders/cityhall-public-parking-after.jpg) |
| 본관 석재 상단 띠 | [이전](../../renders/cityhall-public-brush-before.jpg) | [입체 붓글씨](../../renders/cityhall-public-brush-after.jpg) |

실제 Vite 뷰어에서 이 GLB만 후보 바이트로 바꿔 지역 레이어와 함께 열었다. [390px 웹](../../renders/cityhall-public-390-browser.jpg) · [1280px 웹](../../renders/cityhall-public-1280-browser.jpg). 새 주차장 시점은 본관·캠퍼스 시점 외에 하나를 추가한다. 로컬 재생 검증이며 운영 배포가 완료됐다는 뜻은 아니다.

## 다시 만들기

    node scripts/extract-cityhall-public-ground.ts assets/gyeongju.glb data/gyeongju-cityhall-public-ground.json
    node scripts/extract-cityhall-public-roads.mts data/gyeongju-cityhall-public-roads.json assets/road-network-central.glb assets/road-network-northeast.glb
    blender -b --python-exit-code 1 --python scripts/build-cityhall-public-surroundings.py -- models/gyeongju-cityhall-campus.blend build-cityhall --brush-font /path/to/NanumBrushScript-Regular.ttf --render
    gltfpack -i build-cityhall/gyeongju-cityhall-public-surroundings-raw.glb -o assets/gyeongju-cityhall-exterior.glb -cc -noq -kn -km
    node --test tests/gyeongju-cityhall-exterior.test.mts tests/gyeongju-cityhall-public-surroundings.test.mjs

호환 전후 비교에는 CITYHALL_BASELINE에 기존 정식 GLB를 지정할 수 있다. 저장 위치와 별개로 원본 편집은 미터 좌표이고 내보낸 웹 데이터만 프로젝트의 1km 단위 좌표다.
