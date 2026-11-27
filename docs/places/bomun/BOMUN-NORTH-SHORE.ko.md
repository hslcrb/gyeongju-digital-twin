# 보문호 북안 · 기존 수면과 원 DSM의 국소 정합(B19)

## 관찰과 범위

보문호 북안 신평동의 250m급 원 지역 지표가 보문호의 수평 메시보다 높게 놓여, 항공에서 물로 확인되는 곳까지 원래 물을 가리는 문제다. 실제 홍수나 수위 변화가 아니라 **두 입력 모델의 표현 충돌**이다. 기존 B18은 육지쪽 잔풀·수관만 넣었기 때문에 이 문제를 해결하지 않았다.

- [경주시 보문호반길 상세 안내](https://gyeongju.go.kr/tour/page.do?mnu_uid=4740)와 [경주시 공개 지도](https://www.gyeongju.go.kr/design/tour2019/file/dullegil/dullegil_leaflet.pdf)에서 같은 북쪽 호안과 공개 동선을 확인했다. [경주시 예시 사진](https://gyeongju.go.kr/design/tour2019/img/sub/bomun2Course11.jpg)은 코스의 물·육지 구분 참고 자료일 뿐 수정된 개별 단면의 높이 자료가 아니다.
- © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright). [호수 28419792](https://www.openstreetmap.org/way/28419792)와 [보행선 441854114](https://www.openstreetmap.org/way/441854114)를 대조했다. 원 물 메시와 OSM의 호안 선형은 같은 기준 수위가 아니므로 서로의 경계를 등치하지 않았다.
- [Esri World Imagery 확인 타일의 예](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103076/225210), z18 x225209–225211 / y103075–103077. 연한 젖은 퇴적면은 수면으로 치지 않고, 명확한 녹청색 물쪽으로 약 3–5px 더 들어온 수문·부두 없는 부분만 트레이스했다. 가져온 정사영상·공식 사진 픽셀은 모델·텍스처로 배포하지 않는다.
- 수면 기준은 **원 GLB `수역_28419792`의 195.49560546875 표시 m 그대로**다. 2026년 11월의 실제 수위·수심·저수량도, 공식 수위 기준도 아니다. 물 메시를 새로 만들거나, 높이, 재질, 파도, 디테일 표시 순서를 수정하지 않는다.

## 모델링

- 프로젝트 표시 좌표 (x 5850~6082, 북쪽 y 1760~1905 m)의 작은 DSM 영역을 동일한 원 삼각형·색으로 치환한다. 여기서 위치를 교정하는 면은 원 OSM 호수 내부 2m 이상, 원 호수 메시 내부 1.5m 이상, 항공의 확실한 물 면을 동시에 만족한다. 산책로와 최소 16.95m 떨어지고 원 B18 식생 포켓과 교체사각 자체가 16.84m 이상 떨어진다. 별도로 모델링된 B13, 수상공연장, 물너울교나 다른 지형·다리·길은 가리지 않는다.
- 원 DSM 버텍스 평면을 그 삼각형과 허용 폴리곤 교차선에서 분리하고, 약 1.05m 간격으로 분할했다. 그러므로 보호면에 교정 대상 삼각형이 삐져나오지 않는다. 기존 물이 보이는 구역으로 완만하게 이어지는 가중치로 필요한 표면만 낮췄으며, 원 지표가 이미 충분히 낮은 곳은 올리지 않는다. 프로파일의 하한은 원 물에서 0.28 표시 m 아래인 **시각적 가림 방지 오프셋**이다. 바닥 지형 측량으로 해석할 수 없다.
- 교체 사각 바깥에는 원 텍스처·색과 방향 그대로, 안쪽에도 원 지역 정점색을 보간했다. 변형 구간 법선은 평활 경사 방향과 원래의 법선을 섞어 경계를 자연스럽게 이어준다. 수면까지 변형된 부분은 원대로 물이 가린다. 국소 시험이므로 인접 미수정 DEM의 coarse 호안 문제까지 해소하지는 않는다.
- World GLB에는 `Terrain_BomunNorthShore_Reconciled` 하나뿐이다. 실제 World 로드가 완료된 경우에만 원 `Copernicus_DSM`에 기존 월드 합성 클립의 좁은 사각 조건을 추가한다. Float 오차로 틈이 나지 않도록 같은 원 DSM의 보존된 0.25m 접합 띠를 겹치고 표면 깊이 우선값으로 경계 깜빡임을 줄인다. 호수·길 메시에는 컷을 적용하지 않는다. 로드 실패 시 새로운 지형, 클립 모두 없으며 그대로 원 레이어가 나온다. 이미 있는 비행 지표 인식에서 `Terrain_` 우선순위를 받아 이 구역에선 실제 치환 지표가 원 지표보다 우선한다.

## 검사

- 조사 기준 2m 격자에 약 8,012개가 들어왔다. 그중 7,219개에서 기존 지형이 이미 있는 물을 덮었다. 이 중 북안 좁은 최초 검증 창의 3,225개에서는 모두 +2.58~+8.19 표시 m 상부였다.
- 실제 최종 GLB와 원 GLB의 1m 밀도 페어링 33,640개. 원래 가려진 29,817개 표본 가운데 17,325개에서 기존 물이 새로 보인다. 이미 열린 2,831개 표본으로 모두 연결되며, 격자상 분리된 단독 물웅덩이는 0개다. 협의하지 않은 보호면 2,035 표본 높이는 유지했다. 관찰 소수점 수치는 모형 좌표의 검수용이다.
- 실제 활성 클립 네 변 1,508 페어의 높이 최대 편차 0.000556 표시 m, 정점색 최대 1.78e-8 선형 RGB, 법선 최대 0.000118 rad. 새로 그린 수면 없이 기존 수면 위치·높이를 보존한 것을 Node의 실제 Meshopt GLTFLoader에서 확인했다.
- Cycles 두 시점과 동일 카메라 전후 비교를 저장했다. Blender에 보이는 원 DSM/원 물 참조 collection은 렌더 검수용이며 최종 GLB에는 없다. 동일 카메라 비교에서는 원 자료의 고립되어 보이던 조각이 원래 물에 연결되는 것을 볼 수 있다.
- 프로덕션 빌드는 로컬 Vite, 브라우저는 실제 Chromium/WebGL. 관련 자산만 허용해 데스크톱·390px, 전역 복귀, B18·B13·수상공연장·물너울교 유지, 의도적으로 새 GLB를 차단했을 때 원 지형 유지까지 확인했다. 같은 데스크톱 카메라의 단순 물색 픽셀 비교는 개선 효과의 보조 자료일 뿐 정확한 면적 측량이 아니다. 이 기록은 실 사이트 배포나 현재 물리 환경을 뜻하지 않는다.

## 재생성

```sh
node scripts/extract-bomun-shore-terrain.ts assets/gyeongju.glb data/bomun-north-shore-terrain.json
python scripts/analyze-bomun-shore.py path/to/osm.xml path/to/bomun-north.odbl.json
blender -b -t 4 --python scripts/build-bomun-shore.py -- --render
node scripts/pack-bomun-shore.mts models/bomun-north-shore.raw.glb assets/bomun-north-shore.glb
BOMUN_REGIONAL_GLB="$PWD/assets/gyeongju.glb" node --test tests/bomun-north-shore.test.mjs
python scripts/prepare.py path/to/repo > integration.patch
```

Blender Python의 호환 Shapely 경로를 `BLENDER_VENDOR`로 지정한다. 분석 단계에는 비교대상 B18 `bomun-north.odbl.json`이 필요하다. 테스트의 Node CLI와 브라우저는 이번 보정의 결과만 독립 검수한다.

[19회차 Blender 편집 원본의 보문호 지면 장면](../../../models/gyeongju-night-facilities-19.blend). 실제 웹에서는 성공한 때만 같은 지면 범위가 바뀌며, 자유비행에는 새 화면의 바닥이 쓰인다. 원래 수면을 바꾸지 않는다. 새 지면을 기준으로 기존 3.2 표시 m의 최소 비행 여유를 적용하고, 이 보정에서 지면이 원 수면 아래로 내려가는 양은 최대 0.28 표시 m다.

![원래 동일 카메라의 가려진 호수와 보정 이후, 실제 Chromium 전후](../../renders/bomun-north-shore-browser-comparison.jpg)
