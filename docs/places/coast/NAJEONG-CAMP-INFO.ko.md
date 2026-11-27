# 나정고운모래해변 오토캠핑장 · 캠핑장 안내실

경주시 감포읍 **동해안로 1976**의 오토캠핑장 입구에 놓인 작은 붉은 안내실이다. 실제 외관 사진에서 확인되는 붉은 챙·세로 패널, 먹회색 판넬, 청록색 창과 은회색 프레임을 편집 가능한 Blender 메시로 만들었다. 해변 쪽 별동인 관리센터나 남쪽 편의동은 이 모델이 아니다.

![재배치한 안내실의 Blender Cycles 정면 렌더](../../renders/najeong-camp-info-facade.jpg)
![붉은 챙과 알루미늄 창틀의 Blender Cycles 사선 렌더](../../renders/najeong-camp-info-corner.jpg)

## 근거와 모델

- [경주시 개장 공지](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=416&parm_bod_uid=230561&step=258)와 [고캠핑 정보](https://www.gocamping.or.kr/bsite/camp/info/read.do?c_no=100274)에서 주소를, [공식 시설 배치도](https://njcamping.or.kr/camping_facility/facility_map.php)에서 안내실과 관리센터가 다른 시설인 것을 확인했다.
- [고캠핑 외관 사진](https://gocamping.or.kr/upload/camp/100274/3077uVyqjb8O7uHzS7h4vrys.jpg), [경주시 매거진의 사선 사진](https://www.gyeongju.go.kr/webzine/GJstory/vol151/html/images/sub1-6_img03.jpg)에서 창과 챙, 입구 시설의 배치를 대조했다. [공개 항공 보기](https://www.google.com/maps/@35.78243986545237,129.4906630218029,20z/data=!3m1!1e3)에서 지붕의 네 점과 서쪽 도로의 관계를 맞췄다. [OSM 캠핑장 경계](https://www.openstreetmap.org/way/1507441182) 및 [진입로](https://www.openstreetmap.org/way/1505970033)는 부지와 도로의 보조 근거다.
- 지붕 약 5.76 × 4.60m와 방향은 항공영상 기반 근사다. 운영번호·기관 로고·임시 안내판, 실내·차량·게이트는 재현하지 않았다. 사진과 원본 위성 이미지가 GLB에 포함되지 않는다. 두 렌더의 지형은 각도를 확인하기 위한 주변 자료로, 내보낸 안내실에는 들어가지 않는다.

## 도로와 겹친 이유, 고친 방법

처음에는 소수의 로컬 도로만 보고 안내실을 맞췄다. 전체 Pages 데이터로 검증하니 지붕·차양의 하향 표본 43개가 도로 위에 놓였고, 안내실은 편집용으로만 남겼다. 이후 전체 도로 투영 진단에서 서쪽 도로가 그리는 `road-network-southeast.glb`의 `Surface_Public_Asphalt_6_-2`에 한정해 삼각형 6321–6323의 간섭을 확인했다. 고정된 실제 지붕 형상과 챙은 줄이지 않고 항공 원점에서 동쪽으로 약 **0.36m**(지붕의 로컬 X 방향 -0.36m)만 옮겼다. 기존 노면·백사장·해안선·야영 구역은 수정하지 않았다. 이 이동은 공개 영상과 지도 메시를 맞추는 보정이며 실측 위치나 시공 이격 거리가 아니다.

- [확인된 도로 삼각형](../../../data/najeong-camp-kiosk-road-control.json)을 재생한 검사에서 이전의 지붕·차양과 도로 삼각형 간 교차 5쌍이 **0쌍**으로 바뀌었다. 지붕·차양을 모두 덮는 보수적 검사 영역이 확인된 삼각형에서 약 **9.4cm** 떨어진다. 이 수치는 지도 메시의 투영 거리다. 전체 배포 도로를 다시 읽는 게시 조건과 구분한다.
- [야영 구역](NAJEONG-CAMPGROUNDS.ko.md)의 실제 압축 GLB 삼각형 **8,510개**와 안내실·챙 영역의 최소 평면 이격은 약 **1.05m**였다. 안내실 다시 접지까지 포함한 기존 해안·백사장·잔풀 경계의 대조 표본 **1,287개**에서 겹침이 없다.
- 접지 정점 **88개**는 기존 감포 DSM 아래 약 13.5cm를 보존한다. 지형은 건드리지 않았다. 불투명 외벽·창 9곳, 곡면 차양 10곳, 지붕 6곳을 바깥쪽에서 대조했다. OSM 도로·보행로 표본 1,438개와 충돌 없음, 안내실 윤곽까지 최소 2.128m(선형 기준)를 확인했다. 이 역시 지도 대조이지 실측 차로 폭이 아니다.
- 원본 모델이 미완전한 도로 환경에서 활성화되지 않도록, 사용 가능한 전 도로를 읽고 겹침이 없을 때만 웹 장소 목록을 등록한다. 도로 파일 누락이나 검사 오류는 게시하지 않는 쪽으로 처리한다.

## 재현

```bash
WORLD_ASSETS="$(pwd)/assets/" node scripts/sample-najeong-camp-context.ts scripts/najeong-camp-plan.json /tmp/najeong-camp-info-context.json
blender -b --python scripts/build-najeong-camp-info.py -- /tmp/najeong-camp-info-context.json /tmp/najeong-camp-info
npx --no-install gltfpack -i /tmp/najeong-camp-info/najeong-camp-info-exterior-raw.glb -o /tmp/najeong-camp-info/najeong-camp-info-exterior-city.glb -cc -kn -ke -vpf -vn 12
node scripts/verify-najeong-kiosk-registration.mts
node scripts/najeong-camp-road-projection.ts "$(pwd)/assets" data/najeong-camp-info-placement.json
```

최종 웹 자산은 46,420바이트, 32메시, 3,432삼각형이다. 기존 해안·도로·나무 자산에는 변경이 없다.
