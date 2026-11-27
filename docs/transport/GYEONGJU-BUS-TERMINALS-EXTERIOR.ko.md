# 경주 버스터미널 2곳: 서로 다른 현재 시설의 공개 외관

경주고속버스터미널과 경주시외버스터미널은 길 건너 버스 정류장 한 곳이나 통합 건물이 아니다. [경주시 교통 주소](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4836&wifiType=c)는 **고속 경주시 태종로685번길 2**, **시외 경주시 강변로 184**로 구분한다. [경주시 2026년 시정 자료](https://search.gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=26&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=312129&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258)에서도 현 시설과 지연된 통합 구상을 구분한다. 통합 예정안은 모델링하지 않았다.

| 대상 | 공개 출처와 적용 범위 | 웹 위치 ID |
| --- | --- | --- |
| 고속버스터미널 | [OSM 1334007334](https://www.openstreetmap.org/way/1334007334), [터미널 공식 관광안내](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=2382), [경주시 현황 위치도](https://www.gyeongju.go.kr/design/mayor2022/file/20240805_07.pdf#page=15)와 [지도 영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206170/450310)에서 현재 남쪽 본관과 낮은 북쪽 지붕 반환부를 확인했다. 최근 정면 공식 접사는 확인하지 못해 외벽 띠와 창호는 절제해 근사했다. 시설 이름은 자체 문자 메쉬로 표시하고 실제 현판 형태·상점 상표를 복사하지 않았다. | `busterminal` (기존 링크 유지) |
| 시외버스터미널 | [OSM 1334007333](https://www.openstreetmap.org/way/1334007333), [경주시 사진·2022년 공공디자인 사업](https://www.gyeongju.go.kr/webzine/GJstory/vol154/html/sub1-4.html), [서쪽 공개 광장 지도 영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206168/450308)에 맞춰 긴 흰 외벽·파란 전면 띠·녹색 평지붕·원형 무늬의 포장 광장을 구분했다. 사진의 정부 및 기업 로고는 제외하고 시설명만 한글 메쉬로 작성했다. | `intercity-bus-terminal` |

두 OSM 시설 위치점은 약 160m 떨어진다. 원 지도의 외곽을 보존했다. 건물 높이ㆍ창문 및 포장 무늬의 세부 치수는 조사값이 아닌 사진/지도 근사치다. 내벽, 사무·운영 공간, 경비 설비, 운행표, 후면 차량 동선, 승차장 상세, 가게·사람 사진을 모델링하지 않았다. 공개 광장 묘사는 개방 상태나 실제 보행 경로를 말하지 않는다. 원 사진/지도 타일은 포함하지 않았다. OSM 기여자, [ODbL 1.0](https://www.openstreetmap.org/copyright).

## 접지와 기존 프록시

`data/gyeongju-bus-terminal-context.json`의 도심 지표 삼각형을 직접 읽고 기단과 포장 높이를 맞췄다. 원본 도심 모델, 도로, 충돌체는 건드리지 않았다. 기존 일반 건물의 소유자 일치 여부는 별도 마스크 데이터에 길이 및 체크섬과 함께 보존한다. 시외 22개(벽 16 + 지붕 6), 고속 25개(벽 18 + 지붕 7), 총 47개 면은 검사된 **로컬 기준 GLB에서만** 유효하다. 현재 후보의 로컬 기준 SHA256은 `d845fc685b6bf06a3ec2df9a5eab2fa169f8995ec5c7f8da2d2ee12883a16486`이며, 실제 서비스의 다른 바이트에 마스크를 적용하는 검증은 미완료다. 전체 SHA256과 노드별 index 순서/해시가 일치하지 않으면 달라진 바이너리에 마스크를 추정 적용하지 않는다. 동일한 원본을 공유하는 다른 시설 교체가 있다면 원본 index에서 대상 집합을 합한 후 한 번만 필터해야 한다. 이 폴더는 운영 마스크나 기존 모델을 교체하지 않는다.

## 같은 도시 원본에서 두 모델의 면을 합치기

배포 및 Blender 편집본 준비 단계는 현재 체크아웃의 `city-detail.glb`를 직접 읽어 두 터미널의 재질·벽과 지붕 꼭짓점·실제 면 수를 대조한다. 기존 검수 순번은 현재 빌드에 그대로 적용하지 않는다. 교촌과 터미널이 일부 재질 노드를 공유하므로 항상 변경 전 원본에서 합집합을 구한다. 두 오버레이가 모두 올라오면 교촌 82개와 터미널 47개, 총 129개만 뺀다. 준비되지 않거나 브라우저에서 실제 도심 파일의 해시가 다르면 기존 건물로 돌아간다. 지형 삼각형 60개의 중심도 높이 변동을 교차 확인한다.

## 결과와 검증

- [편집 가능한 Blender](../../models/gyeongju-night-facilities-09.blend) 한 파일과 위치 복원이 끝난 웹 GLB 한 파일에 두 외관을 별도 컬렉션으로 묶었다. 편집 원점은 미터 단위이고 `coordinate_origin_world_metres`에 월드 원점을 기록했다. 웹 GLB에는 미리보기 지면과 카메라, 광원이 들어가지 않는다.
- [고속터미널 Cycles](../renders/gyeongju-bus-terminals-exterior-express.jpg) · [시외터미널 Cycles](../renders/gyeongju-bus-terminals-exterior-intercity.jpg) · [고속 Chromium](../renders/gyeongju-bus-terminals-exterior-express-browser.jpg) · [시외 Chromium](../renders/gyeongju-bus-terminals-exterior-intercity-browser.jpg).
- Chromium은 신규 자산과 동결된 기준 도심 GLB를 함께 렌더한 로컬 검수다. 사진과 마스크가 운영 배포를 확인했다는 뜻은 아니다. 기존 통합 시 위치별 카메라를 사용하며 전체 자산 바운딩으로 카메라를 다시 맞추지 않는다.

```sh
node scripts/inspect-terminal-context.ts assets data/gyeongju-bus-terminal-context.json
python scripts/derive-terminal-proxy-candidates.py data/city-detail.json.gz data/gyeongju-scene.json.gz /tmp/terminal-owner.json
node scripts/derive-terminal-proxy-triangles.mjs assets/city-detail.glb /tmp/terminal-owner.json data/gyeongju-bus-terminal-proxy-triangles.json
blender -b --python-exit-code 1 --python scripts/build-gyeongju-bus-terminals.py -- /tmp/terminal --render
npx --no-install gltfpack -i /tmp/terminal/gyeongju-bus-terminals-exterior.glb -o assets/gyeongju-bus-terminals-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-bus-terminals-exterior.test.mjs
CHROMIUM=chromium SHOT_DIR=/tmp/terminal-web node tests/browser-gyeongju-bus-terminals-exterior.ts
```
