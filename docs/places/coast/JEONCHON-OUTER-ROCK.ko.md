# 전촌항 입구 바깥 · 낮은 노출 암반 개발기

기존 전촌항의 북쪽 방파제 바깥 본토 곶에서, 항구와 지형 사이에 드러난 자연 암반 중 낮은 세 덩이와 같은 기반의 밝은 표층만 Blender 메시로 만들었다. 장소 이름은 설명을 위한 “전촌항 바깥 · 노출 암반”이며, 새로 명명한 공식 지점이나 들어갈 수 있는 길이 아니다. 기존 전촌용굴과 전촌솔밭, 항구 시설, 항로, 방파제, 물결과 수위는 변경하지 않았다.

## 자료와 위치

- 경주시 [감포깍지길·전촌항](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742)의 [전촌 용굴에서 전촌항 방향 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/gampoCourse22.jpg)과 [전망대에서 본 전촌항 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/gampoCourse23.jpg)이 건너편 항구와 바깥쪽 낮은 암반/지형의 배경을 보여 준다. [별도 경주시 전촌항 안내](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4731)는 항구의 지리 자료로만 사용했다. 그 안내에서 ‘전촌항 항공’으로 붙인 이미지 중 실제 동굴 사진은 본 좁은 암반의 형상 출처로 쓰지 않았다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [본토 해안선 576373406](https://www.openstreetmap.org/way/576373406), [전촌항 5796008690](https://www.openstreetmap.org/node/5796008690), [기존 보행선 1504026473](https://www.openstreetmap.org/way/1504026473), [북쪽 방파제 1504026474](https://www.openstreetmap.org/way/1504026474), [반대쪽 방파제 1504026476](https://www.openstreetmap.org/way/1504026476)을 구분했다.
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225367–225369 / y103126–103128에서 해안 도형과 밝은 세 패치를 대조했다. 모형은 사진 자체나 주변 관광 시설을 복제하지 않았다. 세 암반의 바닥 약 68.11m²·101.52m²·71.77m², 그 사이 및 주변 광물 표층 약 453.73m²의 국소 좌표다. 기존 전촌 용굴 상세 모델의 남단과, 전촌 솔밭 지형 상세의 북단 양쪽에 겹치지 않는다.
- 2020년대 공개 자료의 모양을 참고한 외부 석질 연출이다. 개별 틈·높이의 정확한 측량값, 암석 분류, 물 위에서 보이는 암초나 선박 운항 정보, 안전·출입 안내는 아니다.

## 구현·보존

- 기존 지역 Copernicus DSM에서 각 점을 실제로 레이캐스트해 윗면과 파인 홈, 접지한 옆면, 닫힌 바닥을 갖는 세 암반을 만들었다. 세 암반 사이의 기반이 자연스럽게 이어지도록 실제 항공의 밝은 기반 부분만 별도의 2cm대 얇은 변부 메시로 만들고, 외부는 기존 정점색으로 연결했다. 원본 지형·바다를 삭제하는 컷은 없다.
- Blender의 주변 지형과 같은 원래 동해 평면은 비교 컬렉션으로만 있으며 웹 GLB에는 없다. 눈에 보이는 부피와 틈, 약간 불규칙한 석질 색은 지표 셰이더를 새로 덮는 것이 아니라 인덱스가 있는 물리 메시와 정점색이다. 사진은 저장소 자산에 포함되지 않는다.
- 지역에서는 기존 `gampo-yonggul-exterior-city.glb`, `jeonchon-pine-grove-city.glb`, 감포 자연해안 지형과 동해 물결 코드를 그대로 쓴다. 새로 추가한 브라우저 장소 두 개는 "전촌항 바깥 · 노출 암반"과 "전촌항 바깥 · 암반 결 가까이"다. 기존 해상 이동, 진입로 그리고 항구 규칙에는 변경이 없다.

## 재현·검증

`extract-jeonchon-rock.py` → `extract-jeonchon-rock-terrain.ts` → `build-jeonchon-rock.py` → `pack-jeonchon-rock.mts`. 최소 형상 데이터는 `data/jeonchon-outer-rock.odbl.json`, 장소 데이터는 `src/jeonchon-outer-rock-places.json`.

`JEONCHON_REGIONAL_ASSETS=assets node --test tests/jeonchon-outer-rock.test.mjs`: 기존 실제 지역 GLB와 1,142개 암반 광선, 변부 667개 광선. 암반의 sampled 지상 높이 차 최대 1.105m(현장 측량값이 아니다), 기존 표시 바다와 최소 수직거리 7.696m, 해안선과 최소 수평거리 2.165m, 기존 감포 암벽 컷과 최소 3.645m. 변부는 최대 +0.02312m, 기존 시설 제외 경계 밖 최소 0.747m(각 표본 값). 새 해수면·방파제·도로·접근선 노드가 없고, 삼각형으로 닫힌 세 부피 및 주변 기존 자산과 비겹침도 검증한다.

실제 Chromium 프로덕션 빌드에서 데스크톱·390px·근접 뷰 및 전역 복귀를 확인했다. 원래 전촌용굴과 전촌솔밭은 각자의 GLB를 여전히 로드하며, 신규 GLB만 고의로 누락시키면 원래 지역 도시와 동해가 그대로 보인다. 원 지역 지형의 일부 청록 정점색과 감포 상세 지형의 원래 경계는 기존 상태로 남기 때문에, 실제 수면 위에 암반을 새로 띄운 장면이라는 뜻은 아니다. 이 구간의 바닥은 지형 레이로 기존 물평면보다 위에 있음을 확인했다. 증거: 실제 Blender Cycles 2컷과 WebGL 캡처.

[17회차 Blender 편집 원본](../../../models/gyeongju-night-facilities-17.blend) · [두 폭의 실제 Chromium](../../renders/jeonchon-rock-web-overview.jpg). 기존 지역의 표고 색은 청록색으로 보일 수 있으나, 이곳 세 암반의 접지 고도는 기존 수면보다 최소 7.696m 높게 확인했다.
