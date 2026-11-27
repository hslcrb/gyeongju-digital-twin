# 경주 디지털 트윈은 어떤 자료를 쓰나요?

이 문서는 **어느 도형이 자료에서 온 것이고, 어느 부분이 화면을 위한 근사인지** 찾는 안내다. 경주 전역의 기본 도로·수역·건물에는 공개 지도와 표고 모델이 들어간다. 일부 장소는 현장 사진과 기관 자료를 대조해 Blender에서 외관을 따로 만들었다. **국토교통부의 경주시 건물 전수 SHP, 개별 동의 공식 건축물대장 원 레코드 또는 시공 도면은 이 스냅샷에 확보하지 않았다.** 경주시가 공개한 공동주택 현황 목록 일부를 별도로 정리한 것은 나라의 건축물대장 원문이나 건물 외곽과 다르다.

## 출처별로 볼 수 있는 것

| 자료 | 이 프로젝트에서 한 일 | 이 자료만으로 알 수 없는 것 |
| --- | --- | --- |
| [OpenStreetMap](https://www.openstreetmap.org/copyright)과 [Geofabrik 대한민국 추출](https://download.geofabrik.de/asia/south-korea.html) | 도로·철도·수역 윤곽, 건물 바닥 외곽, 일부 높이·층수 태그를 추출해 잘라 썼다. 기본 장면은 2026-11-23 21:21:17 UTC/순번 **4502**, 전역 도로·건물 대조는 2026-11-24 21:21:23 UTC/순번 **4503**을 [원자료](SOURCES.ko.md)와 [도로](../transport/ROADS.ko.md)·[건물](GYEONGJU-BUILDINGS-COVERAGE.ko.md) 문서에서 구분한다. 국지 상세는 항목별 OSM 취득 시점을 따로 확인한다. © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). | 태그가 없다고 실제 도로나 건물이 없다는 뜻이 아니다. 위치점은 외곽이 아니며, 건물 윤곽이 같아도 높이·창문·내부는 자동으로 알 수 없다. |
| [Copernicus DEM GLO-30](https://doi.org/10.5270/ESA-c5d3d65) · [공개 배포](https://registry.opendata.aws/copernicus-dem/) | 지형의 높고 낮음을 만드는 바탕. 약 30m 원자료를 광역에서는 250m 화면 표본으로 줄였고 일부 지방 상세는 별도 밀도로 사용했다. 광역 모델의 높이는 표시상 두 배 강조했다. [해안](../places/coast/GAMPO-NATURE.ko.md)과 [시각화 원자료](SOURCES.ko.md) 참고. | DSM은 나무와 지붕을 포함할 수 있다. 땅만의 실측, 보행로 경사, 교량 하부나 수심을 그대로 주지 않는다. 250m 화면 표본의 단차를 현장 단차로 읽으면 안 된다. |
| [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)와 날짜가 확인되는 공개 사진 | 항공·지도 영상은 외곽·방향·길 또는 물과 만나는 선을, 외관 사진은 보이는 면의 창·재질·층수 후보를 비교하는 데 썼다. 자료마다 타일·촬영 날짜·공급원이 다르며 확인된 경우에만 항목 개발기에 적었다. 예: [근화여중 운동장 북쪽](../places/civic/GEUNHWA-EARTH-FIELD.ko.md), [송대말](../places/coast/SONGDAEMAL-INTERTIDAL.ko.md). | 사진의 촬영 방향 밖이나 지붕 아래는 보이지 않는다. 항공 영상은 표면 색이나 법적 지적 경계를 보증하지 않는다. 이 목록은 이미지 저작권을 일괄 부여하지 않으며, 예로 든 사진·원타일은 저작 참고용이지 배포용 텍스처가 아니다. |
| [경주시 관광 안내](https://www.gyeongju.go.kr/tour/) · [국가유산포털](https://www.heritage.go.kr/) · [경주월드 공식 지도](https://www.gjw.co.kr/images/contents/guidemap.pdf) | 공공 장소 명칭·주소·공개 외관과 시대·구성을 비교했다. 시청 둘레나 유적 외관, 놀이공원처럼 서로 다른 기관의 지도와 사진을 함께 볼 때도 자료 단위를 유지했다. [시청 캠퍼스](../places/civic/GYEONGJU-CITYHALL-CAMPUS.ko.md) · [천마총](../places/downtown/CHEONMACHONG-PORTAL.ko.md) · [경주월드 자료](GYEONGJU-WORLD-SOURCES.ko.md). | 안내 지도 핀은 현장 입면 꼭짓점이나 도면이 아니다. 안내 지도에 보이는 현재 운영 및 입장 정보도 이 비실시간 모델의 주장이 아니다. |
| 행정 경계 두 계열 | 지역 바탕 경계는 [2023년 시군구 가공본](https://github.com/KnellBalm/kr-admin-geojson)에서 경주시 47130을 선택했다. 경계 토글은 [SGIS](https://sgis.mods.go.kr/view/pss/openDataIntrcn) 기반 [admdongkor 2026-07-01 가공판](https://github.com/vuski/admdongkor/blob/7360288277dfd12d74e54b959c59bdd66f852e3a/ver20260701/HangJeongDong_ver20260701.geojson)에서 해당 **22개 읍·면·행정동**을 추출했다. [출처·가공 범위](ADMIN-BOUNDARIES.ko.md). | 행정동·법정동·필지 경계는 서로 다르다. 두 자료의 작은 해안 조각이 달라도 한 계열의 오류로 추정하지 않는다. 해상 관할선을 덧그리지 않았다. |
| [경주시 공동주택 현황](https://www.data.go.kr/data/15052317/fileData.do) | 시청에서 확보한 **2026-01-31 기준** XLSX의 번호 행 246개를 대조 작업에 썼다. 비교 DB에 필요한 필드만 정리했다. 상세는 [건물 외곽 대조](GYEONGJU-BUILDINGS-COVERAGE.ko.md). | 246은 원본 목록의 **행 수**다. 246개 단지, 246동, 관내 아파트 총계, 지상층 실측 중 어느 것도 아니다. 경주시가 공개한 해당 파일과 국토교통부의 공식 건축물 개별 대장은 다르다. |

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 공식 건축물대장은 어디까지 확인했나요?

2026-11-27★ 공개 카탈로그의 제품·제공기관·자료 종류만 다시 확인했다. 열람 신청·인증키 발급·대량 내려받기·개별 등본 발급은 하지 않았다.

| 공식 출처 | 무엇인지 | 이번 확인 결과 |
| --- | --- | --- |
| [국토교통부 GIS건물통합정보](https://www.data.go.kr/data/15083092/fileData.do) · [VWorld 공급 페이지](https://www.vworld.kr/dtmk/dtmk_ntads_s002.do?svcCde=NA&dsId=18) | 건물 공간정보와 건축물대장 속성을 결합한 **SHP**, 카탈로그의 이용조건은 공공누리 제1유형. | 카탈로그 설명만 확인했다. 먼저 [구축 기록](../engineering/WORLD-ARCHITECTURE-AND-REVIEW.ko.md)에 남은 2026-11-27★ 범위 읽기는 503이었고, 새로 대량 재시도하지 않았다. 경주시 공식 건물 SHP의 바이트·레코드·렌더 반영은 확인되지 않았다. |
| [국토교통부 건축물대장 표제부 파일](https://www.data.go.kr/data/15044720/fileData.do) | 주소·동 명칭, 주/부속 구분, 구조·용도·높이·층수·사용승인일 등 행정 속성의 파일 안내. | 공식 카탈로그만 확인했다. 이 저장소에 원본 파일이나 개별 동의 공식 원 레코드가 들어갔다는 증거는 없다. |
| [건축HUB 건축물대장정보 API](https://www.data.go.kr/data/15134735/openapi.do) · [건축HUB 자료 안내](https://www.hub.go.kr/portal/psg/idx-arch-data-sub.do) | 기본개요·표제부·총괄표제부·층별개요 등이 다른 조회 기능이다. 표제부 API는 서비스키와 시군구/법정동 코드를 요구한다. | 인증키나 개인 계정 없이 문서만 확인했다. 공식 실시간 경주시 등록 속성 대조는 하지 않았다. |
| [정부24 건축물대장 발급·열람 안내](https://www.gov.kr/mw/AA020InfoCappView.do?CappBizCD=15000000098) | 한 주소의 증명서가 필요할 때 확인할 공식 서비스다. | 신청이나 열람은 별도 절차다. 이 문서는 증명서를 대체하지 않는다. |

사이트에서 조회되는 공개 주소 요약을 참고한 예가 있다. [프리미엄댄스학원 외관](../places/civic/PREMIUM-DANCE-BUILDING.ko.md)과 [황리단길 점포 외관](../places/downtown/HWANGRIDAN-STREETFRONTS.ko.md)의 이런 자료는 **제3자 재공개 요약**이다. 높이·층수에 대한 공식 원문 검증과 구분하고, 주소의 건물관리번호를 건축물대장 PK로 해석하지 않았다.

공식 데이터를 확보할 수 있게 되면 (1) 배포일·해시·좌표계·이용조건 기록, (2) 경주시 코드와 대상 동에 범위 제한, (3) 주소와 법정동·번지뿐 아니라 주/부속 및 동 이름·건물 표제부 ID를 확인, (4) 외곽/항공/공개 사진과 상호 대조, (5) 불일치·누락·0 높이에는 미확인 판정을 유지한다. 한 주소의 여러 동이나 한 건물 여러 표제부를 일괄 결합하면 안 된다. 외벽·창·높이가 화면에서 실제 어떻게 보이는지는 공식 행정 속성을 확보한 뒤에도 별도 검증한다. 개인·전유부·실내 정보가 없는 공개 외관 자료만 모델에 반영한다.

## 모든 데이터 파일을 찾는 방법

[고정 파일 목록 JSON](gyeongju-data-provenance-7184082.json)은 [main 커밋 7184082](https://github.com/hslcrb/gyeongju-digital-twin/commit/71840825d32bc6441cb9d66c2fe86e755f869ff3)의 **Git 추적 `data/` 파일 253개, 8,181,517바이트**를 경로·Git blob SHA·SHA-256·자료 역할과 함께 열거한다. 253개 모두 내용이 같은지 검증했다. 개발 중 복제물인 `.wire`, 다운로드 원본 PBF·TIF·개별 사진, `assets/` GLB·`models/` Blender·`docs/` 렌더는 현재 목록 범위 밖이다. 목록은 데이터가 누락 없이 정리되었음을 뜻하지, 각 건물의 실측이 완료되었음을 뜻하지 않는다.

JSON에서 찾을 것:

- **`sourceKeys`**는 확인한 출처 계열이다. `osm-geofabrik-4502/4503`, `copernicus-dem`, `sgis-admdong`, `city-apartment-workbook`은 위 표의 계열이다. `ngii-derived-sig`는 기존 시군구 가공본, `city-public-reference`·`heritage-public-reference`·`park-public-reference`는 공개 시설 안내, `orthophoto-reference`는 영상/항공사진의 외관 참고다. `third-party-register-summary`는 공식 원자료가 아닌 재공개 속성, `project-transform`은 자체 가공·저작·검수라는 뜻이다.
- **`sourceStatus`**는 계열과 주의점을 개별로 정리한 **41개**, 이름이 실제로 나오는 문서·코드를 찾은 **120개**, ODbL이 이름에 표시되나 세부 범위를 따로 확인해야 할 **37개**, 측정값·증명·검수 목록 같은 자체 **산출물 55개**를 구분한다. 파일명에 `.odbl`이 있어도 추가 참고사진까지 ODbL이라거나, 산출 통계 자체가 관측값이라는 뜻은 아니다.
- **`references`**에는 파일명 그대로의 출현이 확인된 대표 개발기·코드가 들어 있다. 정확한 커밋에서 검증된 참조가 있는 파일은 **220개**다. 이는 전후 맥락을 읽으라는 연결이며, 문장 하나의 파일명 출현을 그 안의 모든 데이터의 출처로 승격하지 않는다. `evidence`에는 연결된 전체 안내 또는 직접 대조한 장소 문서를 구분해 적었다.

전역 건물 예시: [외곽 원본 파생본](../../data/gyeongju-buildings-20261124.odbl.json.gz)은 OSM **7,814개 외곽**, [대조 요약](../../data/gyeongju-building-coverage-summary.json)의 **3,756건**은 광역·도심·감포 세 작업 베이스에서 대응을 찾지 못했을 뿐이다. 별도로 이미 저작된 GLB, 최신 현장 여부, 층수·외관의 정확성까지 의미하지 않는다.

## 같은 목록 다시 만들기

Node 22.18 이상, 로컬 Git이 필요하다. 해당 커밋의 Git 객체에서 추출하므로 현재 작업 중인 파일 내용이나 폴더의 백업 파일은 읽지 않는다. 스크립트는 SHA와 바이트를 다시 계산하며, 외부 사이트에 요청하지 않는다.

```sh
node scripts/build-data-provenance.mts \
  --ref 71840825d32bc6441cb9d66c2fe86e755f869ff3 \
  --out /tmp/gyeongju-data-provenance.json
cmp docs/data/gyeongju-data-provenance-7184082.json /tmp/gyeongju-data-provenance.json
node --test tests/data-provenance-manifest.test.mts
```

Git 객체가 없는 검수 폴더에서는 확인된 `경로<TAB>blob SHA<TAB>바이트` 목록과 그 커밋의 정확한 파일을 `--tree-tsv <목록> --files <검수 폴더>`로 공급할 수 있다. 둘 중 하나의 크기나 내용이 다르면 출력하지 않는다. 참조 목록은 고정 커밋용 [별도 인덱스](../../scripts/data-provenance-evidence.json)이며, 새 커밋으로 옮겨갈 때 파일 이름만 같다고 기존 근거를 그대로 적용하지 않는다.

## 소스와 이용조건을 함께 확인하기

[프로젝트 라이선스·재사용 안내](../../LICENSE.md)는 자체 제작에 대한 포괄 재사용 허락을 새로 부여하지 않으며, OSM·Copernicus DEM·WorldCover·Poly Haven·동봉 트랜스코더·별 데이터의 조건을 나눠 보여 줍니다. [파일별 근거](gyeongju-data-provenance-7184082.json)는 기준 시점 253개 파일의 내용을 고정해 확인하는 도구입니다. 신규 WebGL 스틸컷은 [별도 촬영 기록](../../data/photo-essay-provenance.json)으로 구분했습니다. 공식 건축물대장은 여전히 원자료가 확보되지 않았습니다.
