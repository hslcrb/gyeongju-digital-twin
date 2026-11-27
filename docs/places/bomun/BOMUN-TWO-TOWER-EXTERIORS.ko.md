# 보문 두 탑 외장 손보기 · 비운 경주타워와 채운 중도타워

보문에는 황룡사 구층목탑에서 각각 다른 방식으로 출발한 **두 현대 건축물**이 있다. 엑스포대공원의 **경주타워**는 청록 유리 상자 한가운데에서 탑 모양을 뚫어 반대편이 보인다. 황룡원의 **중도타워**는 현대 구조의 탑에 아홉 겹 지붕, 금빛 난간, 상륜을 쌓아 올렸다. 황룡사지의 사라진 실물 목탑을 새로 복원한 작업이 아니며 두 시설의 내부·운영·실제 출입이나 외부 전체 부지를 추가하지 않았다.

## 경주타워: 음각의 깊이를 더 잘 읽히게

[경주시 문화관광의 전경 사진](https://www.gyeongju.go.kr/design/tour2019/img/sub/course/view5.jpg)에서는 사선에서 본 안쪽 절개면의 어두운 자줏빛·청동 계열, 청록색 외피, 상부 일부 따뜻한 빛이 서로 분리되어 보인다. 기존 렌더는 밝은 회색 안쪽 패널 및 띠 때문에 층층이 접힌 절개 안쪽이 외피와 비슷하게 읽혔다. 절개 메시의 각 점에 외부 반사, 중앙부 음영, 위로 젖힌 처마의 밑면 명도 차이를 부여했다. 기존 양쪽 절개면 경계를 살리고 가느다란 접합선을 측면에만 추가했다. 상부 바깥 창 일부에는 사진의 색 대비만 반영했고, 안쪽 방·가구·실내광은 만들지 않았다. [경주시 건물 안내](https://www.gyeongju.go.kr/tour/page.do?area_uid=40&cmd=2&code_uid=1011&listType=&mnu_uid=4715&pageNo=4&sortKwd=&srchKwd=)의 **82m**와 기존 위치·지형 접합을 유지했다. 색은 시각 근사이고 실제 마감 재료나 도료 지정은 아니다.

기존 버전과 같은 구도: [주간 이전](../../renders/bomun-gyeongju-tower-city-base-day.jpg) · [주간 수정](../../renders/bomun-gyeongju-tower-city-revised-day.jpg) · [야간 이전](../../renders/bomun-gyeongju-tower-city-base-night.jpg) · [야간 수정](../../renders/bomun-gyeongju-tower-city-revised-night.jpg).

![청록색 외피와 어두운 청동 톤 관통부, 수정본 주간](../../renders/bomun-gyeongju-tower-city-revised-day.jpg)

## 황룡원 중도타워: 양각 지붕과 금빛 가로 띠

[경주시 포토갤러리 ‘중도탑’](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1650&pageNo=1&pageOrder=0&pagePrvNxt=1&parm_bod_uid=317405&searchEdep=&searchWrd=&srchBgpUid=-1&srchColumn=&srchEDate=&srchSDate=&srchVoteType=&step=258), [황룡원 스테이](https://www.staykorea24.com/), [한국관광공사](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=8f73bbe8-db0f-4dfc-8abd-1a5ea0bb0c5b)에서 현대 탑의 명칭 및 외관을 확인했다. 경주시 사진에 또렷한 금빛 띠와 어두운 청회색 기와 대비에 맞춰, 각 층 밝은 띠의 바탕과 정면 난간·선을 분리 조색했다. 기존 점토색에 가까웠던 금빛을 따뜻한 노란색 계열로, 지붕은 차분한 청회색으로 유지하되 더 어둡게 보정했다. 기존 아홉 지붕의 크기, 굽은 처마, 화강석 기단, 상륜 형상은 유지했다. 사진의 벚꽃은 이번 탑 외피 패치에 포함하지 않았다.

기존 버전과 같은 구도: [주간 이전](../../renders/bomun-gyeongju-jungdo-tower-exterior-base-day.jpg) · [주간 수정](../../renders/bomun-gyeongju-jungdo-tower-exterior-revised-day.jpg) · [야간 이전](../../renders/bomun-gyeongju-jungdo-tower-exterior-base-night.jpg) · [야간 수정](../../renders/bomun-gyeongju-jungdo-tower-exterior-revised-night.jpg).

![중도타워의 양각 처마와 금빛 가로 띠, 수정본 주간](../../renders/bomun-gyeongju-jungdo-tower-exterior-revised-day.jpg)

## 두 탑의 위치와 연출

![경주타워와 중도타워, 약 541m 중심 간격의 Blender 비교 컷](../../renders/bomun-two-towers-project-spacing.jpg)

두 편집 원본을 같은 Blender 장면에 배치하고 프로젝트의 중심 좌표와 고도를 유지한 실제 Cycles 렌더다. 경주타워를 앞으로, 중도타워를 뒤로 임의 배치하지 않았다. 중심 수평 거리 약 541m. 비교를 위해 지역 지형·전경 등을 넣지 않았고 합성 하늘과 가상 카메라를 썼다. 실제 호숫가 전경, 드론 촬영, 또는 운용 화면을 재현한 것은 아니다.

## Blender 및 웹 검증

| 항목 | 경주타워 | 중도타워 |
| --- | --- | --- |
| Meshopt GLB | 930,784 → 967,336바이트 | 3,032,352 → 3,032,356바이트 |
| GLB 모델 삼각형 | 53,684 → 55,060 | 265,842 유지 |
| WebGL 격리 검증 메시 | 44 → 49 | 24 유지 |
| 배포 위치 | 기존 x·높이·z 및 DSM 절개 창 유지 | 기존 x·높이·z 및 접지 유지 |

- 처음엔 접합선을 직육면체 보로 만들었다. 재질 차이만으로도 검은 골이 읽혀 다량의 숨은 면이 불필요했다. 측면에만 낮은 단면 띠를 두는 방식으로 바꿔 시제품의 61,464 삼각형을 Blender 55,064(웹 55,060)으로 낮췄다. 앞뒤에 이어지는 면은 생성하지 않았다.
- 경주타워 편집 원본을 Blender에서 재개봉해 중심 관통 30개, 아홉 처마의 외측과 그 아래 36개, 지형 가장자리 272개를 검사했다. 웹 배포본도 Three.js로 다시 열어 아홉 처마가 양방향 모두 실제로 투과하는지, 상단 높이가 82.000006m인지, 기존 DSM과 경계 80쌍의 최대 높이 차이가 0.25mm 이하인지 확인했다. 지형 측량 오차가 아니라 두 프로젝트 에셋끼리의 심(seam) 차이다.
- 중도타워는 공급 모델의 같은 OSM 기단 좌표, 지형 접지, 9개 층 처마, 기존 상륜 꼭대기와 Meshopt 묶음을 유지했다. 기존 모델 테스트 2건 통과. 탑의 색을 바꿀 때 높이 또는 층 구조를 편집하지 않았다.
- Chromium WebGL에서 구도와 시간대 조명을 고정하고 이전/수정 GLB를 각각 불러와 총 8장 렌더했다. 스튜디오 배경과 시간 조명은 비교용이며 현장 사진 또는 실제 야간 운영 모습이 아니다. [에셋 해시·프레임·드로우 로그](../../../data/bomun-two-tower-render-report.json). 출처 사진은 참조만 하고 에셋에 포함하지 않았다.

### 재생성

```sh
blender -b --python-exit-code 1 --python scripts/build-gyeongju-tower.py -- data/gyeongju-tower-reference-dsm.json build-tower --no-render
gltfpack -i build-tower/gyeongju-tower-city-raw.glb -o assets/gyeongju-tower-city.glb -cc -kn -ke -noq
blender -b --python-exit-code 1 --python scripts/build-jungdo-tower.py -- build-jungdo
gltfpack -i build-jungdo/gyeongju-jungdo-tower-exterior.glb -o assets/gyeongju-jungdo-tower-exterior.glb -cc -vp 16 -vn 10 -km
node tests/gyeongju-tower.test.mts
node --test tests/gyeongju-jungdo-tower-exterior.test.mts tests/bomun-two-tower-appearance.test.mts
blender -b --python-exit-code 1 --python scripts/render-bomun-two-towers.py -- build-tower/gyeongju-tower-city.blend build-jungdo/gyeongju-jungdo-tower-exterior.blend docs/renders/bomun-two-towers-project-spacing.jpg
```
