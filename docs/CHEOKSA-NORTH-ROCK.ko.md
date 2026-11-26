# 감포 척사마을 북쪽 · 육지 쪽 노출 암반(B20)

## 근거와 위치

척사항 방파제의 북쪽, 오류고아라해변 남쪽 **육지의 노출 암반 한 구간**이다(초점 129.513273°, 35.815977° 전후, 정확 좌표는 장소 JSON). 정식 해수욕장 등록, 별도 지명이나 접근 동선을 추정하지 않는다. 암반을 착지한 대상은 화면에서 실제 선택되는 기존 `gampo.glb`의 `감포_일대_·_해안선_따라_절단한_DSM`이다. 지역 `gyeongju.glb` Copernicus DSM의 이 위치는 감포 상세 레이어가 나오면 덮어써지므로 접지 기준으로 사용하지 않았다.

- [경주시 척사 어촌마을 안내](https://gyeongju.go.kr/tour/page.do?mnu_uid=4661) [공개 사진](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2022/220303_3.jpg)에서 밝은 노출 암반과 멀리 척사 방파제가 같은 프레임에 있다. [경주시 등대 코스](https://gyeongju.go.kr/tour/page.do?mnu_uid=4701)의 [동일 방향 공개 프레임](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-03.jpg)에서 위치 방향을 대조했다. 성분 분석이나 별도 두 현장조사로 취급하지 않는다.
- © OpenStreetMap contributors [ODbL](https://www.openstreetmap.org/copyright) [해안선 576409437](https://www.openstreetmap.org/way/576409437), [방파제 1499209907](https://www.openstreetmap.org/way/1499209907), [방파제 1499209916](https://www.openstreetmap.org/way/1499209916), [척사길 1080695327](https://www.openstreetmap.org/way/1080695327). 항공에서 연회색 노출 바탕과 인공 덱·터미널을 구별하고, 공개 지도에 있는 방파제 및 도로·시설은 지형 선택에서 제외했다.
- [Esri World Imagery 검수 타일의 예](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103105/225380), z18 x225379–225381 / y103105–103107. 명암과 물/육지 경계만 참고했다. 제한된 사진에서 암맥 두께, 암종, 암반 높이와 각도를 실측할 수 없다. 굴곡·열극·윤곽은 보이는 형태의 대표 근사이며 원본 사진을 모델에 굽지 않았다.

## 제작

- 광물성 바탕 전이 237.91m² 안에 세 암반(56.99, 37.26, 24.09m²)을 각각 바닥까지 닫힌 메시로 만들었다. 층리의 서로 다른 방향, 좁게 갈라지는 결, 돌출과 옆면에 색과 기하를 반영했다. 단면의 높이는 모형 표시 기준의 근사이고 자연 지역 전체의 정밀 채집 자료가 아니다.
- 얇은 면은 원 감포 지형의 삼각 경계에서 먼저 분할한 뒤 그 위에 약 8–27mm의 표시용 높이를 둔다. 외곽 정점의 원 감포 색·법선을 그대로 보간하고, 노출부 쪽으로 색과 방향 변화가 작게 이어진다. 암반 바닥은 기존 지형 속으로 접혀 장식층이 공중에 뜨지 않는다.
- 기존 감포 높이/절단 지형을 수정하지 않으며, 바다·해안선·파도/거품·도로·진입로·방파제·관리 운영을 만들거나 바꾸지 않았다. 원 감포 상세 지형 로드가 성공한 경우에만 이 암반을 보여 준다. 실패 시 원 지역 지형 위에 잘못된 높이로 암반을 띄우지 않는다. 반대로 암반만 실패하면 기존 감포가 그대로 보인다.
- Blender의 원 감포 DSM·물·방파제·도로 장면은 **검수 참조용** collection에만 둔다. 두 Cycles 컷에 사용했으며 웹 Meshopt GLB에는 섞이지 않는다.

## 검수

- 원 감포 GLB와 562개 페어 레이: 최소 기존 표시 해면 대비 지표 3.647m, 표면 최대 돌출 0.673m, OSM 해안선에서 최소 6.490m, 기존 도로·방파제 메시와 교차 0. 인공 지물 제외 마스크에서 최소 약 7.013m. 기존 감포 자연 해안 오류단 컷에서 122.241m, 구조물 없는 범위만 썼다.
- 바탕 339개 레이에서 최대 표면 띄움 0.02672m. 외곽 70개 샘플의 원 감포 대비 선형 RGB 차이 최대 0.002783, 법선 각차 최대 0.004071rad. 닫힌 암반 3개와 기존 전촌·송대말·오류 근처 GLB의 분리도 실제 파일에서 테스트했다.
- 실제 Cycles 화면 2컷과 로컬 Chromium(WebGL) 캡처, 전체 프로덕션 Vite 빌드로 로컬에서 검수했다. 데스크톱·390px 모바일·상세·전역 복귀, 오류고아라해변·송대말·전촌 구형 장면, 감포 지형이 없을 때 새 암반을 숨기는 동작, 새 암반이 없을 때 기존 감포를 유지하는 동작을 포함한다. 불필요한 대형 장면 요청은 테스트에서 제외했다. 환경 일치 시험이지 실제 사이트 배포가 아니다.

## 재생성

```sh
python scripts/extract-cheoksa.py path/to/cheoksa.osm data/cheoksa-north-rock.odbl.json
node scripts/extract-cheoksa-terrain.mjs assets/gampo.glb data/gampo-terrain.json
blender -b -t 4 --python scripts/build-cheoksa-rock.py -- data/cheoksa-north-rock.odbl.json data/gampo-terrain.json raw-build --render
node scripts/pack-cheoksa-rock.mjs raw-build/cheoksa-north-rock.glb assets/cheoksa-north-rock.glb
CHEOKSA_REGIONAL_ASSETS="$PWD/assets" node --test tests/cheoksa-north-rock.test.mjs
npm run build
```

Blender Python Shapely 2.1+ 경로를 `BLENDER_VENDOR`로 지정한다. Esri 및 사진 원본 파일은 편집·배포 파일에 추가하지 않는다.
