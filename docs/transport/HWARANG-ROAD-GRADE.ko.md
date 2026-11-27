# 화랑전시관 주변 지형과 석현로 접속부 교정

화랑마을 · 화랑전시관 외관에서 전시관만 사각형 구덩이에 빠지고 진입로가 별도의 검은 띠처럼 보이던 문제를 재현했다. 오른쪽·왼쪽 테두리만 가리는 방식 대신, 전시관 부지와 접근로를 같은 높이 기준으로 다시 맞췄다. 도로 본체와 주변 산의 원본은 바뀌지 않았다.

## 확인한 원인
- 기준 커밋: `7ffe39132eff3176be2b6512c3a65c0fce721d4b`. 해당 커밋의 실제 지역 지형 `gyeongju.glb`, 중부 도로 `road-network-central.glb`, 기존 화랑전시관 상세 모델로 재현했다. 중부 도로와 광역 지형 SHA-256은 [재현 메타데이터](../../data/hwarang-grade-summary.json)에 남겼다.
- 기존 상세 부지는 가로 약 118m, 세로 105m의 지형을 교체하면서, 약 16m 폭으로 경계 높이를 맞췄다. 외곽 경계 80점을 잰 결과 경계 자체의 높이 불일치는 −0.029~+0.138m였지만, 내부에서는 국소적으로 주변 기준보다 가상 좌표 기준 22~34m가량 낮아졌다. 그래서 메시가 사라진 것이 아니라, 지역 지형이 짧은 거리에서 가파르게 꺾였다.
- 예를 들어 프로젝트 좌표 E −2,880m/N 3,175m에서 부지 상세 레이어의 포장 고도는 162.75m, 실제로 로드되는 별도 중부 도로 포장 고도는 188.27m였다. 두 도로 표면의 차이는 해당 구간 시료에서 최대 27.36m였다. 이 값들은 **프로젝트의 수직 과장 좌표**이며 현지 측량 표고가 아니다.
- [경주시 시설 배치도](https://www.gyeongju.go.kr/hwarang/page.do?mnu_uid=2010)로 시설을 확인했다. 석현로 진입로의 [OpenStreetMap way 971088526](https://www.openstreetmap.org/way/971088526)은 서비스 도로로, 폭과 중앙선 태그가 없었다. 기존 생성기의 3.3m 기본값만 대체 포장에 사용했고, 실물 확인 없이 차선·정지선·표지판을 만들어 넣지 않았다.

## 부지·도로가 이어지는 방식
- 교체 구역을 가상 지도 좌표 E −3,110~−2,715m/N 3,000~3,405m로 넓혔다. 실제 배포 메시의 경계 고도를 기준으로 고정하고, 내부에서는 도로 단면과 전시관 진입 마당의 기준점을 사용해 [Copernicus GLO-30](https://spacedata.copernicus.eu/collections/copernicus-digital-elevation-model) 경사를 완만하게 섞었다.
- 중부 도로의 실제 삼각형에서 뽑은 출입구 인접 표고 3점의 중앙값과 0.18m 접속 여유를 사용했다. 전시관 기준면은 가상 좌표 162.246m에서 183.864739m로 조정했다. 건물·캐노피·현판의 수평 위치와 디자인은 그대로다.
- 교체부는 Blender 지형 메시 12,624면, 진입마당 364면, 대체 포장 221면이다. 기존 중부 도로가 로드됐을 때는 대체 포장만 숨기고 실측에 가까운 별도의 신규 도로라고 주장하지 않는다. 기존 중부 도로가 선택되지 않은 경우에만 OSM 중심선 대체 포장이 보인다. 교량, 터널, 타 지역 도로 표면에는 적용하지 않는다.
- 원본 세트나 결과물 검증이 실패하면 신규 교체부를 적용하지 않는다. 도로 객체 상태와 비행 충돌용 지면은 가시 메시와 같은 선택을 사용한다.

## 수치 및 화면 검증
| 검증 항목 | 결과 |
| --- | --- |
| 새 지역 지형 접합부 80점, 최대 편차 | 0.030m 미만 |
| 정확한 기존 포장과 신규 노반, 31점 | 기존 포장이 0.324~0.390m 위 |
| 대체 포장 중 정확한 기존 도로와 맞닿는 점 | 기존 포장과 0.045m 이내 |
| 기존 중부 도로 | 입력 파일과 메시 그대로 |
| Chromium WebGL 980×660 / 390×844 | 수정 전·후 각각 로드, 페이지 오류 0건. 원본 도로 유지와 대체 포장 조건을 함께 검증 |

같은 검토용 카메라를 사용한 장면이다. 브라우저 캡처는 정확한 지형·도로 파일과 화랑전시관 세 레이어를 격리한 WebGL 검증이며, 전체 운영 사이트의 기기 성능 검증은 아니다.

| WebGL 수정 전 | WebGL 수정 후 |
| --- | --- |
| ![수정 전 데스크톱](../renders/hwarang-grade-web-980-before.jpg) | ![수정 후 데스크톱](../renders/hwarang-grade-web-980-after.jpg) |
| [수정 전 모바일](../renders/hwarang-grade-web-390-before.jpg) | [수정 후 모바일](../renders/hwarang-grade-web-390-after.jpg) |

[Blender 수정 전](../renders/hwarang-grade-blender-before.jpg) · [Blender 수정 후](../renders/hwarang-grade-blender-after.jpg)

## 재현
1. 기준 버전에서 지역 지형·중부 도로 GLB, 전시관 기존 GLB를 보존한다. 지역과 도로의 삼각형을 추출한다: `node scripts/extract-hwarang-published-terrain.ts assets/gyeongju.glb assets/road-network-central.glb /tmp/hwarang-renderer.json`.
2. [도로·DSM 입력 샘플](../../data/hwarang-grade-context.odbl.json)을 사용한다. 데이터 추출을 반복할 때는 `scripts/prepare-hwarang-grade-context.py`에 원본 OSM XML, GLO-30 GeoTIFF, 기존 레이아웃 JSON, 출력 경로를 순서대로 넘긴다. OSM 데이터 © OpenStreetMap contributors, ODbL 1.0.
3. 기존 전시관 Blender 원본에서 `blender -b <기존-전시관.blend> --python scripts/regrade-hwarang-village.py -- data/hwarang-village-layout.odbl.json data/hwarang-grade-context.odbl.json /tmp/hwarang-renderer.json /tmp/hwarang-grade-build`를 실행한다. Blender Python에서 Shapely 2.1 이상이 필요하다. 최종 GLB는 프로젝트 Meshopt 빌드 파이프라인을 사용한다.
4. `HWARANG_FIXTURE_ASSETS=/path/to/baseline-assets node --test tests/hwarang-road-grade.test.mjs`. Blender 비교는 `blender -b <해당-전시관.blend> --python scripts/render-hwarang-grade-proof.py -- before /tmp/hwarang-renderer.json before.jpg`처럼 실행하고, 수정본은 `after`로 실행한다.
5. 브라우저 검증은 `scripts/hwarang-web-proof`의 Vite 장면과 위 3개 원본 GLB 및 새 GLB를 같은 경로에 두고, `CHROMIUM_BIN=/path/to/chromium PROOF_URL=http://localhost:5191/ node scripts/hwarang-web-proof/run-browser.ts`로 실행한다. 필요하면 `PLAYWRIGHT_REQUIRE`에 playwright-core 경로를 지정한다.

## 전역 도로: 다음 확인 순서
지역 폴백 지형, 원본 도로 타일 5종, 차선/시설 도로 상세, 부지 저작 도로를 별개 레이어로 기록한다. 같은 좌표에서 포장 높이·공유 삼각형·도색 도형 출처를 함께 확인해야 육교나 터널을 중복 도로로 잘못 지우지 않는다. 개발용 체크아웃에서 광역 타일 일부와 전체 도로 상세가 빠지면 정확한 전역 교차 검사를 통과한 것으로 보지 않는다. 도로 상세 기존 산출물의 태그 유무와 실제의 도색, 교통표지, 가드레일 설치 여부 역시 별개다. 이번 수정 범위는 근거가 재현된 화랑전시관 주변과 석현로 접속부다.

### 별도로 접수된 근화여중 후면 경계
- 정체 확인: 수정 요청의 두 번째 화면은 `geunhwa-middle-exterior.glb`의 본관 후면과 일치한다. 크림색 후면 외피, 좌우 끝 적벽돌, 두 겹 흰색 지붕과 전면 벽기둥 상단의 배열이 동일하다. 작은 갈색 돌출은 벽기둥 상단이며 옥상 배기구로 수정할 근거가 아니다.
- 해당 자산에는 지역 지형을 교체할 높이 메시가 없고, 작은 평판형 전면 마당(100×28m)만 있다. 반면 현 배치에는 E 1,333~1,517m/N 4,295~4,424m 광역 지형 절개가 등록되어 있다. 실제 배포 광역 DSM과 비교하면 본관 양 끝 E 1,384m와 1,470m (N 4,393m)의 기존 광역 표고는 각각 76.67m와 103.51m이며, 평판 기준은 91.61m다. N 4,400m, 4,410m, 4,423m 및 4,296m의 절개 내부에는 상세 모델 지면이 없다.
- 재현: `node scripts/audit-geunhwa-ground.mts /path/to/baseline-repo`. 이 결과는 후면 장면의 원인을 식별한 것이며 보수 완료가 아니다. 본관을 그대로 두고 임의면을 채우는 대신, 해당 도로의 정확한 표면과 근화여중 부지의 경계 표고를 먼저 결합해야 한다.
