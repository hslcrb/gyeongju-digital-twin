# 봉길대왕암해변 육지 쪽 모래와 잔풀 · 개발기

봉길대왕암해변 전체를 다시 만들지 않고, 대종천 하구와 대왕암 사이의 북쪽 백사장 안쪽 한 조각만 새 Blender 메시로 보강했다. 마른 모래의 색과 작은 자갈, 항공에서 확인되는 육지 쪽의 좁은 잔풀 일부다. 기존 해안선·바다 파도·문무대왕릉 암초·이견대 뷰는 수정하지 않았다.

## 근거와 범위

- 경주시 [경주의 해변](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4713), [해변 공개 안내 및 사진](https://www.gyeongju.go.kr/tour/page.do?area_uid=157&cmd=2&code_uid=1016&mnu_uid=4718&pageNo=2&sortKwd=), [해안 자갈에 대한 경주시 현장 설명](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1342&parm_bod_uid=169042&step=258). 문서가 소개하는 전 해변의 치수는 새 모형의 실제 제작 영역이 아니다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. 공개 해변 [564995117](https://www.openstreetmap.org/way/564995117)과 본토 해안선 [22493499](https://www.openstreetmap.org/way/22493499)에서 실제 해변 내부만 발췌했다. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225358–225359/y103172–103173에서 모래색과 조그만 녹색 접점을 확인하고 지도 도로·건물·주차장·농경지와 겹치는 부분은 제외했다. 사진·항공 타일은 배포 파일에 넣지 않았다.
- 모래·자갈 경관 2,308.78m²와 잔풀 16.04m². 작업 범위 x 24,548.99–24,634.20m / 북방향 y -10,076.71~-9,985.25m. 수면 쪽 경계는 보수적으로 오픈스트리트맵 해안선에서 최소 9.50m 안쪽. 기존 현장 수종·줄기 위치·정밀 지표·수위·파고를 추정하지 않았다.

## 렌더 메시와 기존 파일

- 원 지역 `gyeongju.glb`의 Copernicus DSM 삼각형을 그대로 따르는 얇은 물리 표면이다. 각 폴리곤 끝은 기존 DSM 정점색으로 감쇠돼 해안선을 새로 잘라내지 않는다. 화면 기준 최대 몇 cm의 들림은 지면 Z-fighting 방지와 근시각의 미세한 요철용이며 실제 모래 높이 측정이 아니다.
- 네 그룹: 건조 모래 바닥, 작은 자갈 입체 155개, 좁은 잔풀 흙 표면, 낮은 잎 47포기. 해안 방향으로 이어지는 길, 새 계단·다리·장벽·물·파도·건물은 없다. 물 진입이나 대왕암 접근 방식을 설명하는 모델이 아니다.
- 지금까지의 `munmu-daewangam.glb`, `igyeondae-pavilion-exterior-city.glb`, `gampo-nature-coast.glb`, 나정·오류 섬세 모델과 새 모델의 바운딩 박스가 겹치지 않는다. 웹 런타임은 Vite 장소 메타데이터와 모델만 추가했고 동해 파도, 지역 셰이더 및 합성, 다른 장소를 바꾸지 않았다. Blender 내부의 원 DSM와 원 동해의 국소 복사본은 편집 검수용으로만 남기고 GLB에서는 제외한다.

## 재현·검증

`extract-bonggil.py`(OSM과 항공 독립 자료), `extract-bonggil-terrain.ts`(기존 실제 GLB), `build-bonggil-landward.py`(편집 가능 Blender 및 두 Cycles 컷), `pack-bonggil-landward.mts`(Meshopt GLB). 위치·자료 범위는 `data/bonggil-landward.odbl.json`. 참고용 원 DSM/해수면은 내보내지 않는다.

`BONGGIL_REGIONAL_ASSETS=assets node --test tests/bonggil-landward.test.mjs`는 실제 WebGL GLB를 연 뒤, 해안 원본의 DSM과 수면을 paired ray로 참조한다. 주변 시설 5개 GLB와 접촉하지 않는지 실제 삼차원 범위를 검사하고, 해변에 두 개의 새 물 모델이나 임의 접근로가 없는지도 확인한다. 실제 Chromium에서 해변과 잔풀 장소, 대왕암과 이견대 조망을 검수한다. 세부물은 사이트의 가상 장면이지 실시간 해변 상태가 아니다.

최종 샘플 1,115쌍(잔풀 89): 원터레인 위 최대 +0.04102m, 원 동해 표시 평면과 최소 수직 간격 4.758m, 원 해안선 참조점과 최소 수평 거리 9.563m(표본 기준). 이 수치는 기존 모델과 충돌 검사에 쓴 장면 수치이며, 수문·수심이나 현장 수위 관측값이 아니다. 지역 DSM의 성긴 해안 주변 색과 형태는 원래 것이므로, 웹의 갈색 샌드 패치는 해당 육지 내부만 표시하며 해안선 전체가 사실화된 것이 아니다.

Chromium 실검수: 데스크톱·390px 모래와 잔풀 장소, 전역 복귀, 기존 대왕암/이견대에서 원래 GLB, 새 GLB 강제 다운로드 실패 시 원래 도시·동해 유지. 두 Cycles 컷과 실제 WebGL 캡처를 따로 보관했다.

[14회차 편집용 Blender](../../../models/gyeongju-night-facilities-14.blend)

![육지 모래와 작은 초본지, 실제 Blender Cycles 두 컷](../../renders/bonggil-cycles-overview.jpg)

[실제 Chromium 두 폭](../../renders/bonggil-web-overview.jpg) · [기존 대왕암](../../renders/bonggil-browser-reef.jpg) · [기존 이견대 조망](../../renders/bonggil-browser-pavilion.jpg). 이번 조각 밖의 해변과 지역 지형은 기존 표현이라 색감과 질감이 다를 수 있다. 땅 위에 얹은 것은 최대 0.04102m이며, 섬이나 새 물길을 추가하지 않았다.
