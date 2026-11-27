# 경주의 고속도로 관문 네 곳 | 외관 메시 개발기

경주·서경주·동경주·남경주 요금소를 서로 다른 네 현장으로 모델링했다. 서경주는 예전 건천IC 이름이 OSM에 남은 곳이므로 지도를 옮기지 않고 최신 표기로 구분했다. [경주시의 서경주IC 명칭 변경 발표](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=47&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=296372&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258)에서 경주·동경주·남경주와 함께 구분한 이름을 사용한다. [한국도로공사 영업소 목록](https://ex.co.kr/portal/biz/bbs/layout8/selectBoardList.do?bbsId=BBSMSTR_000000000691)은 운영 명칭의 참조다. 나들목 도로 분기점과 요금소 지붕은 같은 좌표가 아닐 수 있다.

## 경주: 2025년 개통 후 외관을 기준으로

[한국도로공사 개통 자료](https://www.ex.co.kr/portal/biz/bbs/layout1/selectBoardArticle.do?authFlag=Y&bbsAttrbCode=BBSA06&bbsId=BBSMSTR_000000000183&bbsTyCode=BBST01&nttId=29050&pageIndex=1)의 [PDF 3쪽 개통 후 사진](https://itskorea.kr/downloadFile.do?fileId=FILE_000000000106189&fileSn=1)을 기준으로 썼다. 이 자료는 입구 및 출구 각각 두 차로의 다차로 하이패스를 확인해 준다. 옛 사진에 보이는 차로별 칸막이를 이 네 넓은 차로에 그대로 옮기지 않았다.

높은 중심 지붕과 낮은 양옆 지붕, 밝은 용마루·합각·처마 끝을 서로 다른 메시로 만들었다. 기와골과 서까래도 사진 텍스처 대신 입체 형상으로 분리했다. 한글 현판은 메시로 바꾸고, 차로 유도 도색·일반 수납 부스·섬 방호턱·분리 펜스·차로 위 가로 프레임을 모델링해 기존 관문 개념형보다 현장 사진과 바로 비교할 수 있게 했다. OSM 지붕 윤곽 모델은 횡폭 63.37m, 깊이 11.48m다. 단, 처마 높이와 곡률, 일반 차로·부스의 위치와 수, 도색 세부, 고정 프레임의 단면은 모델 값이다. **사진과 면적 윤곽에 근거한 외관 근사이며 현황 실측도나 100% 복제본이 아니다.** 도로공사 원본 사진은 결과물에 재게시하지 않는다.

![경주 요금소 외관 Blender 검수](../renders/toll-exterior.jpg)

## 세 곳은 지도 윤곽을 다르게 적용

| 요금소 | 지도에서 확인한 지붕 | 모델 횡폭 × 깊이 | 근거 밖인 것 |
|---|---|---|---|
| 서경주 | [OSM way 915302454](https://www.openstreetmap.org/way/915302454), 긴 직사각형 | 32.76 × 12.63 m | 높이, 부스·표지·정지선 위치 및 외장 |
| 동경주 | [OSM way 862107433](https://www.openstreetmap.org/way/862107433), 어긋난 복합 지붕 평면 | 29.45 × 15.82 m | 높이, 부스·표지·도색 위치 및 외장 |
| 남경주 | [OSM way 1531903380](https://www.openstreetmap.org/way/1531903380), 단이 있는 지붕 평면 | 32.46 × 15.96 m | 높이, 부스·표지·도색 위치 및 외장 |

OSM 지붕 벡터는 지도 기록이지 측량 자료가 아니다. 나머지 세 요금소는 OSM 지붕 평면에 맞춰 만들었지만 외관을 검증할 동일 시기의 사진 또는 설계도에 대조하지 않았다. 그래서 이 현장들은 ‘공개 지도 지붕 윤곽·외장 및 차로 근사’라고 표시한다. 원본 OSM에 기록된 요금시설 노드가 없거나 지붕 전체를 나타내지 않아도 지붕 윤곽은 확인된 way를 사용했다. 공통 구성이 추정인 부분은 다른 요금소의 기와 지붕을 그대로 복사하지 않았다.

![서경주 지붕 윤곽 기반 Blender 검수](../renders/seo-toll-exterior.jpg)
![동경주 지붕 윤곽 기반 Blender 검수](../renders/dong-toll-exterior.jpg)
![남경주 지붕 윤곽 기반 Blender 검수](../renders/nam-toll-exterior.jpg)

## 지도·Blender 결합 및 확인

- 네 지붕의 좌표와 원본 OSM 데이터 해시를 `data/gyeongju-toll-footprints.json`에 보관한다. OSM 부분은 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 현장별 뷰의 중심과 크기는 `data/gyeongju-toll-metrics.json`으로 관리한다.
- 요금광장 메시와 차로 표지는 경주 기본 지형의 실제 렌더 삼각면에서 높이를 표본화한다. 이 높이는 표시용이며 실제 고도·공사 단면이 아니다. 이후 고속도로 레이어와 정합할 때 광장 이중 표면과 옛 한옥 테스트 메시의 중복을 제거하고, 일반 도로 전면을 잘라 내지 않도록 네 현장을 따로 처리한다.
- 각 에셋의 `toll-focus-…` 노드를 통해 지도 위치를 가리킨다. 웹에서는 시설별 경량 GLB를 쓸 수 있고, 경주 전체로 조립하는 Blender에서는 구역과 형상별 편집용 오브젝트를 유지한다. 이 모델은 관람용이며 실제 차로 선택·통행료 또는 운전에 쓰지 않는다.
- 생성한 네 에셋을 Three.js로 실제 디코딩하고, 각각의 OSM ID, 위치, 이름 붙인 카메라 앵커, 메시 높이와 개수를 테스트했다. Blender 검수 이미지는 도로공사 사진 자체가 아니라 이 프로젝트 모델의 렌더다. 전역 지도·배포 테스트는 별도로 기록한다.

## 재현

```bash
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-gyeongju-tolls.py -- \
  --input data/gyeongju-toll-footprints.json --terrain out/world-editable/gyeongju.glb \
  --out out/tolls --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
for asset in out/tolls/*.glb; do
  npx --no-install gltfpack -i "$asset" -o "assets/${asset##*/}" -c -kn -km -ke -vpf -vp 20
done
node --test tests/gyeongju-tolls.test.mts
blender -b out/tolls/gyeongju-toll-gates.blend -P scripts/render-gyeongju-tolls.py -- \
  --metrics data/gyeongju-toll-metrics.json --terrain out/world-editable/gyeongju.glb --out docs/renders
```

## 웹 통합

지역 원형의 경주 요금소 관문은 상세 경주 요금소 GLB가 성공한 뒤에만 숨긴다. 서경주·동경주·남경주에는 지도 좌표에 맞춘 각자의 GLB와 기본 관람 각도를 주었다. 기존 진출입 곡선과 요금소 사이의 연결은 같은 경주 좌표계를 재사용한다. 네 개 웹 GLB는 합계 415,828바이트이며, [편집용 Blender](../../models/gyeongju-toll-gates.blend)에 네 외관이 들어 있다.

![경주 요금소의 실제 Chromium 렌더](../renders/gyeongju-toll-web.jpg)

[서·동·남경주 현존 정면 추가 근거 점검](TOLL-REFERENCE-CHECK.ko.md)에서 실제 기관 사진인지와 명칭을 다시 대조했다. 사진이 현재 정면을 충분히 보여 주지 않아 세 곳의 기존 지도 기반 외관 및 도로·표지를 바꾸지 않았다.
