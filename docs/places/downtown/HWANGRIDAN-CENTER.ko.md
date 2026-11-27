# 황리단길 생활문화센터: 2026년 9월 정비 이후 전면

황남관처럼 전통 숙박형 입면으로 만들면 실제 건물과 달라진다. 여기는 전통 곡면 기와와 하얀 서까래 아래에 두꺼운 회색 캔틸레버, 현대식 유리 난간, 원기둥과 검은 치장벽돌이 들어간 공공 문화시설이다. 위치는 포석로 1058-26으로 황남관과 다른 필지다.

| 자료 | 확인한 부분 |
|---|---|
| [경주시 2026-09-14 정비 보도](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&pageNo=1&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=332377&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) · [시 제공 사진이 실린 경북신문](https://www.kbsm.net/news/view.php?idx=533999) | 최신 정비를 서술한 기사와 전면 사진에서 밝은 서까래, 상부 현수 배너, 주간판 아래 목재 루버와 전면 자동문을 대조했다. |
| [한국관광공사 열린관광, 사진 1–4](https://access.visitkorea.or.kr/ms/detail.do?cotId=f8e4ee7a-a2b3-44a9-bc5f-d3bb5583e68e) | 사선 사진에서 앞으로 돌출된 좌측 출입구 위 발코니, 우측의 검은 벽돌, 난간, 계단과 나란한 접근 경사로·손잡이, 자동 유리문 및 황색 점자블록을 확인했다. 갤러리 사진의 촬영일은 단정하지 않는다. |
| [경주시 시설 안내](https://www.gyeongju.go.kr/hwangridan/index.nm?contentId=517) · [OSM 건물 외곽](https://www.openstreetmap.org/way/1481128675) | 주소와 지상 2개 층을 대조하고 공개 지도 외곽을 중심·수평 각도의 기준으로 사용했다. © OpenStreetMap contributors, ODbL. |

## 만든 범위와 해석

- 돌출된 좌측 전면과 우측 후퇴부, 슬래브의 세로 단차, 개별 루버와 기와 골, 원형 기둥, 유리 난간의 접합부를 메시로 구성했다. 하부 창유리는 맑은 실내 스캔이 아니라 반사감을 가진 외관 재질이다. 2층 난간은 투명 계층으로 배치해 그 뒤의 흰 난간 장식과 벽이 보이도록 했다.
- 사진에서 확인한 경사로는 덩어리나 경사 표지가 아니라 실제 경사 메시와 단차, 금속 난간으로 만들었다. 구배·폭·문 폭을 측정한 자료가 없으므로 접근성 법정 치수나 현장 통행 안내로 사용하면 안 된다. 자동문은 외관 형상이며 애니메이션이나 내부 탐색은 구현하지 않았다.
- 상부 배너는 사진의 크기·배치·색 균형만 참고하고, 일러스트나 로고를 복제하지 않고 일반 글자를 넣었다. 보고서에 나오는 느린 우체통은 정확한 설치 사진과 모양이 교차 확인되지 않아 모델에 넣지 않았다. 확인하지 않은 뒤쪽은 중립 벽으로 닫았다. 건물 전면 위치는 OSM 외곽과 접근 방향을 기준으로 추정했다. 원본 사진이나 지도 타일을 텍스처로 포함하지 않았다.
- 별도의 근거리 상세 GLB는 장소 선택 때만 전송한다. 이 레이어를 불러오기 전에는 경주시 전역 모델 하나로 시작한다. 확대 상태가 별도라 배경의 점포와 실제 도로 전 구간이 복원된 것은 아니다.

## 재현

```sh
blender -b -t 8 --factory-startup --python-exit-code 1 --python scripts/hwangridan-center.py -- out-center --render
npx --no-install gltfpack -i out-center/hwangridan-center-raw.glb -o assets/hwangridan-center.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
node tests/browser-smoke.ts
```

Blender 원본은 미터 단위. 웹 좌표는 도시 OSM 외곽의 중심과 회전에 맞추고 기존 표고 샘플을 적용한다. Noto Sans CJK Bold는 입체 문자 메시로만 쓰며 폰트 파일은 배포하지 않는다.

![생활문화센터 전면과 계단·경사로를 함께 담은 Blender 렌더](../../renders/hwangridan-center-exterior.jpg)
![경사로와 자동문, 유리 발코니의 근거리 Blender 렌더](../../renders/hwangridan-center-ramp.jpg)

