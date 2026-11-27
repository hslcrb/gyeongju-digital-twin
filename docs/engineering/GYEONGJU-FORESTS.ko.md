# 경주 전역 산·숲: 실제 위성 식생 경계와 높이 지형

경주시 행정경계(시군구 코드 47130) 안에서 위성자료의 나무 덮임이 실제로 관측된 곳에만 숲 레이어를 얹었다. 산의 지형은 기존 경주 Copernicus WorldDEM DSM 지형과 맞췄다. **숲의 위치와 봉우리 위치는 출처 데이터 기반이며, 개별 나무의 수종·나이·위치는 실측이 아닌 대표 배치다.**

## 원자료와 적용 범위

- [ESA WorldCover 2021 v200](https://esa-worldcover.org/en/data-access) ([데이터 DOI](https://doi.org/10.5281/zenodo.7254221), CC BY 4.0)의 네 타일 `N33E126`, `N33E129`, `N36E126`, `N36E129`를 사용했다. © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data 2021. 원본 10m 래스터 분류 `10 Tree Cover`를 24m 장면 셀 중심에서 표본화하고 행정경계로 잘랐다. 숲 1,625,380개 셀, 약 936.22km². 표본 셀 면적을 합산한 수치로 공식 산림 통계가 아니다. 산림청 [임상도 공개목록](https://www.data.go.kr/data/15093362/fileData.do)은 확인했지만 시군별 원본 신청 절차가 있어 포함하지 않았다. 2021년 이후 변화와 실제 수종은 반영하지 않는다.
- 높이는 프로젝트의 [Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) DSM을 재사용했다. 현재 지형은 약 250m 높이 격자, 표시 높이는 기존과 동일한 2배다. ESA 10m 숲 분류는 10m 정밀 3D 산악 지형을 뜻하지 않는다. 나무 뿌리는 기존 DSM의 삼각형 표면과 동일한 방식으로 높이를 구한다. 도로·해안 장면의 기존 고도는 바꾸지 않았다.
- [OpenStreetMap 기여자](https://www.openstreetmap.org/copyright) 및 [Geofabrik 한국 공개 PBF](https://download.geofabrik.de/asia/south-korea.html)의 2026-11-24T21:21:23Z 스냅샷으로 경주시 안의 이름 있는 `natural=peak` 노드 204개를 추렸다(ODbL 1.0). 토함산·금오봉·고위봉·단석산·구미산·무장산·삼태봉·소금강산·낭산 바로가기는 물론 드롭다운에서 나머지도 찾을 수 있다. OSM 표기 정상고도와 DSM 표시 지형 고도는 분리했고, OSM 미등재 정상까지 모두 목록에 들어있다는 뜻은 아니다.
- 정확한 해시·데이터 버전·개체별 출처는 [피복 매니페스트](../../data/gyeongju-forest-coverage.json), [수목 매니페스트](../../data/gyeongju-tree-stock.json), [봉우리 추출 자료](../../src/gyeongju-mountains.json)에 남겼다.

## 가까이서 보이는 수목 모델

4개 모두 원 게시자가 CC0로 공개한 모델이다. 원경에서는 지형의 위성 수관 텍스처와 간결한 인스턴스, 중경에서는 다중 수관 실루엣, 근경에서는 아래의 입체 메쉬와 소재를 사용한다. CSS 착시나 단일 녹색 면으로 대체하지 않았다.

| 종류 | 원본 | 적용 |
| --- | --- | --- |
| 소나무 | [Tevy Scots Pine](https://tevy.dev/models/scots-pine) | 소나무속 시각 대용이며 한국 소나무(*Pinus densiflora*)의 정확한 모델은 아님 |
| 참나무 | [3DAssets Oak Tree Mature](https://3dassets.dev/assets/dense-temperate-forest-flora-oak-mature-7bc940c3) | 일반 참나무 수형, 게시자가 AI 제작 보조를 명시 |
| 벚나무 | [Tevy Cherry Blossom Tree](https://tevy.dev/models/cherry-blossom-tree) | 개화한 관상 모델, 현재 개화 상태나 세부 종을 뜻하지 않음 |
| 은행나무 | [Tevy Ginkgo Tree](https://tevy.dev/models/ginkgo-tree) | 가을 수형, 수목 보호 그레이팅/토양 모형은 산림 배치에서 제외 |

나무는 고도와 연속된 숲 패치를 반영한 고정 시드로 배치했다. 소나무·참나무 위주이며 벚나무·은행나무는 저지대에 드물게 보인다. 경주월드·감포의 기존 정밀 장면에 모델을 겹쳐 심지 않되, 자료 자체에는 경계 구멍을 만들지 않았다. 네 원본 합계 약 813KB, Basis 디코더 및 3D 모델은 접근할 때에만 로드된다. 이번 샘플 최대치: 원경 38,293, 중경 2,600, 근경 510 인스턴스. 모바일에서 전역 장면을 보자마자 원본 수목 메쉬를 내려받지 않는다.

## 로컬 검증 및 증거

- 전역 산맥/산림 [브라우저 캡처](../renders/gyeongju-forest-regional.jpg), [토함산](../renders/gyeongju-forest-tohamsan.jpg), [낭산](../renders/gyeongju-forest-lowland.jpg), [모바일 390px](../renders/gyeongju-forest-mobile.jpg).
- `node --test tests/gyeongju-forest.test.mts`: 실자료 마스크 해시·경계·수종 및 배치 재현성과 CC0 모델 해시 세 검사. `npm run build` 및 `node tests/browser-forest.ts`: 실제 Chromium + 소프트웨어 WebGL에서 1280px·390px를 띄워 전역 초기 3D 다운로드 없음, 토함산 이동 후 4개 GLB 및 Basis 로드, 셰이더 오류 없음, 단일 캔버스를 확인했다. 기기 실측 FPS나 공개 배포 성공을 뜻하지 않는다.
- 별도의 [편집용 토함산 Blender 샘플](../../models/gyeongju-forest-sample.blend)은 토함산 서사면 약 2.0×1.7km의 DSM·피복 발췌와 4종 원본 메쉬/소재, 편집 가능한 컬렉션 인스턴스를 담았다. [실제 Cycles 서사면 렌더](../renders/gyeongju-forest-cycles-toham.jpg), [수종 4종 비교 렌더](../renders/gyeongju-forest-cycles-species.jpg): 왼쪽부터 소나무·참나무·벚나무·은행나무. 이 샘플은 확인용이며 경주시 통합 Blender 원본을 대체하지 않는다.

### 재현

```sh
python scripts/derive-gyeongju-forest.py --region data/gyeongju-scene.json.gz --tiles /path/to/worldcover-tiles --output assets/gyeongju-forest.bin --manifest data/gyeongju-forest-coverage.json
python scripts/extract-gyeongju-mountains.py --pbf /path/to/south-korea-latest.osm.pbf --region data/gyeongju-scene.json.gz --output src/gyeongju-mountains.json
node scripts/prepare-forest-blender-stock.mts /tmp/gyeongju-forest-stock
blender -b --python-exit-code 1 --python scripts/gyeongju-forest.blender.py -- --stock /tmp/gyeongju-forest-stock --output /tmp/gyeongju-forest-cycles
```

토지 피복 생성에는 `numpy`, `shapely`, `pyproj`, `rasterio`; 산 위치 추출에는 `osmium`, `shapely`, `pyproj`가 필요하다. 입력 타일과 PBF는 원본 배포처에서 받으며 저장소에 복제하지 않는다. 브라우저용 텍스처는 Blender 가져오기 전에 PNG로 변환하고, 원래의 알파·정규 텍스처와 메쉬를 보존했다.

현재 연결 방식과 더 조밀한 토함산 렌더는 [숲·도로·자유비행 후속 기록](GYEONGJU-WOODLAND-AND-FLIGHT.ko.md)을 참조한다. 아래는 전역 피복을 처음 적용한 시점의 보고 자료다.

## 보고용 렌더 갤러리

| 토함산 서사면 · Blender Cycles | 소나무·참나무·벚나무·은행나무 · Blender Cycles |
| --- | --- |
| ![실제 지형·위성 수관에 맞춰 네 수목을 배치한 토함산의 실제 Cycles 렌더](../renders/gyeongju-forest-cycles-toham.jpg) | ![Blender에서 원본으로 불러온 네 종류의 수형과 재질 비교](../renders/gyeongju-forest-cycles-species.jpg) |

| 경주시 전역 · WebGL | 토함산에서 · WebGL |
| --- | --- |
| ![전역에서 볼 수 있는 위성 숲 분포와 지형에 맞춘 수관](../renders/gyeongju-forest-regional.jpg) | ![토함산 근처 수목의 실제 웹 화면](../renders/gyeongju-forest-tohamsan.jpg) |

| 저지대 · WebGL | 390px 화면 · WebGL |
| --- | --- |
| ![낭산 저지대 수관 배치 화면](../renders/gyeongju-forest-lowland.jpg) | ![390픽셀 모바일 경주 산림 검수 화면](../renders/gyeongju-forest-mobile.jpg) |

### 교목층과 하층 식생 구분

산에서는 낮은 관목만 반복되지 않도록, 수관이 관측된 24m 셀마다 키 큰 대표 수관을 하나 유지하고 조건에 따라 두 번째 성목을 섞었다. 성목층은 소나무 17~29m·참나무 16~27m, 하부의 어린 교목은 4.8~12.5m, 관목은 0.9~3.7m의 장면 높이로 분리했다. 벚나무·은행나무도 각각 12~19m·15~24m까지 자란 형태를 쓰지만 기존처럼 저지대에 드물게 나타난다. [국립생물자원관 한국식물지 소나무](https://www.nibr.go.kr/aiibook/access/ecatalogt.jsp?Dir=316&callmode=admin&catimage=&eclang=ko&start=186&um=s)와 [경상북도수목원 신갈나무 도감](https://www.gb.go.kr/Main/open_contents/section/art/page.do?BD_CODE=arbore_directory&B_LEVEL=0&B_NUM=34956500&B_STEP=34956499&Start=36&V_NUM=56&bdName=&cmd=2&dept_code=&dept_name=&key=4&mnu_uid=16277&p1=0&p2=0&word=)을 키 범위의 참고로 삼았다. 실제 경주 나무의 수고·수령을 관측한 값은 아니다. 소나무 에셋은 여전히 같은 속의 시각 대용이다.

먼 산에서 보이던 대표 성목은 가까이서도 같은 좌표·수종·높이를 유지한다. 중거리 교목은 땅에서 수관까지 줄기가 있고, 가까이서는 성목에 3D 메쉬를 우선 배정한다. 관목은 별도의 낮고 넓은 형태이며 전체 근경 메쉬 수 상한은 510개로 유지했다. 토함산 Blender 예시는 같은 수고 범위를 사용하되 웹과 개별 나무 위치까지 동일하지는 않다.

[토함산 교목층 Cycles 렌더](../renders/gyeongju-forest-tall-toham.jpg) · [크기 비교 Cycles 렌더](../renders/gyeongju-forest-tall-species.jpg) · [토함산 지면 가까운 웹 비행](../renders/gyeongju-forest-tall-flight.jpg)

### 잎 사이가 보이는 거리별 Blender 메시

웹에서 원경·중경·임상에 쓰던 불투명 다면체 수관을 제거했다. 소나무의 바늘잎과 층진 가지, 참나무의 넓은 잎 덩어리, 벚나무의 꽃잎 실루엣, 은행나무의 폭이 좁고 키가 긴 수관을 다른 패턴으로 제작했다. [Blender 원본](../../models/gyeongju-forest-leaf-lod.blend)은 수종 4종 × 거리 단계 4개인 편집 가능한 거리별 메시 16개와 참나무 근접 수관 추가 메시, 그리고 알파가 있는 512×384 PNG를 내장한다. 잎과 가지 사이의 빈 공간은 투명하다. 먼 산의 얇은 교차 메시 4삼각형, 중경 22삼각형, 근거리 보조 수목 30삼각형, 관목 8삼각형이며, 바로 옆에서 보는 주요 성목은 기존 잎·줄기 CC0 입체 메쉬를 쓴다. 다만 기존 참나무의 불투명 수관은 없애고 동일한 줄기를 유지한 채 잎 사이가 보이는 88삼각형 근접 수관으로 교체했다. 별도 GPU 다운로드는 최초 잎 LOD GLB 약 90KiB이며, 네 원본 성목 모델은 가까워졌을 때만 읽는다.

원경→중경은 220m, 중경→근처 수관은 82m 경계 띠 안에서 한 그루씩 거리 문턱이 달라진다. 고도가 높아지면 상세 범위 자체도 곡선으로 좁아진다. 같은 나무는 식재 좌표·높이·수종을 그대로 사용하고, 두 거리 단계의 교체 판단에 같은 식별자와 문턱을 써서 겹치거나 원형 띠 전체가 동시에 바뀌는 현상을 줄인다. 잎과 가지 윤곽은 시각용 모델이며 측정된 개별 잎 자료는 아니다.

재생성: `blender -b --python-exit-code 1 --python scripts/build-forest-leaf-lod.blender.py -- --output /tmp/leaf-lod`. [Blender Cycles 검수 시트](../renders/gyeongju-forest-leaf-sheet.jpg), [브라우저 토함산](../renders/gyeongju-forest-leaf-toham.jpg), [브라우저 모바일](../renders/gyeongju-forest-leaf-mobile.jpg). 검증: 단위 테스트 7개에 각 메시의 UV·삼각형·내장 PNG를 포함했고, 실제 Chromium에서는 1280px와 390px에서 원경 GLB 한 건과 근경의 지연 로딩을 확인했다.
