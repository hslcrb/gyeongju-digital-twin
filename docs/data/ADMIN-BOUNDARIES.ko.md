# 경주시 읍·면·행정동 경계 | 데이터 기록

[경주시 현황](https://gyeongju.go.kr/open_content/ko/page.do?mnu_uid=286)은 4읍·8면·10동이다. [행정안전부 행정동 변경 고시](https://www.mois.go.kr/frt/bbs/type001/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000052&nttId=120222)와 [경주시 발표](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&pageNo=261&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=301637&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchSDate=1960-01-01&srchVoteType=-1&step=258)에 따르면 2025년 9월 1일에 중부동이 폐지되고 관할이 황오동에 통합되었다. 23개로 표시하는 이전 경계는 이 현행 레이어에 사용하지 않는다. 법정동과 행정동은 다르며, 이번 레이어는 행정동을 표시한다.

- 원자료: 국가데이터처 [통계지리정보서비스(SGIS)](https://sgis.mods.go.kr/view/pss/openDataIntrcn), 공공누리 제1유형.
- 가공 배포본: [vuski/admdongkor 2026-07-01 판](https://github.com/vuski/admdongkor/blob/7360288277dfd12d74e54b959c59bdd66f852e3a/ver20260701/HangJeongDong_ver20260701.geojson), [라이선스](https://github.com/vuski/admdongkor#license) CC BY 4.0, SHA-256 `c01ef44a0eb00978662ba7a6240ccb1da287fb52abd85104a1758969d391132f`.
- 가공 내용: `sgg=47130`로 필터하고, 기존 좌표를 단순화하지 않고 보존했다. 시 윤곽과 중복 없는 내부 선을 파생했으며 지도 라벨의 내부 기준점을 추가했다. 시 윤곽은 도시 행정구역의 병합 결과이지 별도로 측량한 법정 시계가 아니다.

## 검수와 자료 차이

- 22개 읍·면·동 경계, 폴리곤 조각 23개: 선도동은 원본의 작은 별도 조각(약 170㎡)을 보존했다. 단위 경계 유효성, 경계 공유의 위상, 겹침 없음, 면적의 합과 병합 결과를 도구로 확인했다. 선도동의 작은 조각을 시역 전체의 월경지라고 부를 수는 없다.
- 이 SGIS 계열 자료의 시 경계는 구멍 없는 하나의 Polygon이며, 투영 면적은 약 1323.47㎢다. 이 면적은 공식 통계와 개념·공간 해상도가 다를 수 있는 표시용 근사이며 공식 면적이 아니다.
- 기존 프로젝트의 2023년 NGII 계열 시군구 지형 스냅샷에는 육지와 별도로 동남부 앞바다의 매우 작은 폴리곤이 하나 더 있다. 최신 행정동 병합 자료에는 이 조각이 없다. 최신 층으로 시군구 지형 스냅샷의 외곽을 대체하지 않고 데이터 계열을 구분한다. 바다 관할선을 추정해 잇지 않았으며, 작은 조각에 확인되지 않은 지명을 붙이지 않는다.
- 지도 출처 표시 예시: **국가데이터처 통계지리정보서비스(SGIS) · 가공 vuski/admdongkor**. 경주 디지털 트윈에서의 변경 사항은 경주시 필터링, 시 윤곽 병합, 공통 경계 및 지도 라벨 생성이다.

## 화면과 Blender

왼쪽 패널의 **행정 경계 보기**는 기본 꺼짐이다. 켜면 흰 점선은 시 외곽, 하늘색 실선은 22개 읍·면·행정동 사이의 경계를 나타낸다. SGIS의 최신 본토 윤곽과 기존 NGII에만 있는 작은 해안 조각을 구분해 함께 보인다. 낮은 시점에서는 지형 높이를 따라가며 바다의 관할선을 새로 그리지 않는다. 화면용은 8m 단순화와 120m 간격 표고 보간을 적용해 가독성을 확보했고, 원본 정확도의 경주시 추출 데이터는 압축 GeoJSON에 보존한다. 링크에 `?boundary=1`을 붙이면 직접 열 수 있다.

[경계 Blender 메시](../../models/gyeongju-admin-boundary-guides.blend)에서는 편집·측색할 지오메트리를 별도로 제공한다. 웹 토글의 선은 같은 좌표를 쓰되, 확대 수준이 달라도 얇게 읽히는 화면용 지도 기호다. 지표 도로 메시나 법정동·지번 경계가 아니다.

![행정 경계 토글을 켠 Chromium 화면, 흰 점선 시계와 하늘색 읍면동 경계](../renders/gyeongju-administrative-boundaries.jpg)
