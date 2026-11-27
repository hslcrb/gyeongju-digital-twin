# 송대말등대 외부 | 감포항 북쪽 곶의 두 등대와 갯바위

[경주시 안내](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4862)는 송대말에 백색 원형 구등대를 남기고 감은사지 삼층석탑을 형상화한 신등대를 2001년에 건립했다고 설명한다. [감포 주변 안내](https://www.gyeongju.go.kr/tour/page.do?area_uid=165&cmd=2&code_uid=1016&mnu_uid=4718&pageNo=2) 또한 **감포항 남방파제등대**와 송대말등대를 서로 구분한다. 이 자산의 두 등대는 같은 곶에 서 있지만, 이미 작업한 남방파제나 전촌 용굴에는 같은 메시를 놓지 않았다.

![송대말 곶과 가까운 암반을 함께 본 Blender 렌더](../../renders/songdaemal-lighthouse-shore.jpg)

## 사진의 차이를 입체 형상으로 구분

- **구등대.** [최근 공개 사진](https://www.gjnews.com/news/view.php?idx=83586)과 [경주시 공개 안내](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4862)에서 볼 수 있는 테이퍼 백색 원통, 아래의 몰딩 띠, 원형 상부 발코니와 검은 난간, 어두운 유리와 밝은 모자, 작은 둥근 개구부, 계단이 있는 외부 출입 쪽만 다뤘다.
- **신등대.** [해양교육포털 해설](https://www.ilovesea.or.kr/culture/culturemap/detail.do?ca01code=160417200049)이 구분하는 한옥형 밑동과 석탑에서 가져온 상부를 구현했다. 밑동의 어두운 기와·회랑 외관, 세 단의 밝은 사각 벽과 벌어진 처마, 유리로 보이는 맨 위 구조를 별개 메시로 나눴다. 등명기의 특성이나 점등 동작은 구현하지 않았다.
- **지오리퍼런스.** [OSM 송대말등대 노드 13729267611](https://www.openstreetmap.org/node/13729267611)을 자산 기준점으로 썼다. 노드는 건물 전체의 항법·지도 위치 참조이고 꼭대기 중앙을 실측한 점이 아니므로, 실제 가시 외관은 [공개 항공영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)에서 구·신 구조의 상대 위치와 지붕 범위를 대조했다. 모델 외관 높이 약 15.13m와 16.56m는 사진 비례에 따른 표현치로 초점고·해발·공식 등탑 높이가 아니다.
- **바로 아래의 자연 암반.** [OSM 해안선 way 576409430](https://www.openstreetmap.org/way/576409430), 공개 항공영상의 드러난 암반, 사진에서 확인되는 낮은 층과 노출석을 참고했다. 직접 확인한 곶 근처만 4개 분리 메시로 표현했다. 물보라·수심·밀물과 썰물의 영역이나 먼 암초를 추정하여 추가하지 않았다.

![백색 원통 구등대와 석탑형 신등대를 비교한 Blender 렌더](../../renders/songdaemal-lighthouse-towers.jpg)

## 감포 상세 지형에 붙이는 방법

감포 상세 GLB의 렌더 지형에 광선을 쏴 각 등대 기단 높이를 표본화했다. 기단 아랫면은 경사 일부에 묻히게 하고, 신등대 주변에는 가파르게 근사된 DSM과 기단 사이의 좁은 시각화용 경사면을 더했다. 추가 경사면은 별도의 지도 지물이나 실제 접근 경로가 아니다. 기준점은 `[129.5114167, 35.8072778]`, 프로젝트 동·북 좌표 `[27112.980, -2747.427]`m, 시각화 바닥 Y `15.9016`m다. 기준 노드는 `songdaemal-lighthouse-focus`다.

기존 자산 중 이름이 `송대말등대`로 시작하는 감포 기본 GLB의 근사 구조 열 조각과 `RockShelf_Songdaemal`만 새 에셋이 실제로 로드될 때 숨긴다. 나머지 감포 지형, 해안, 전촌 용굴·남방파제, 해송은 유지한다. 원본 사진 또는 항공영상 타일은 GLB 텍스처나 문서에 포함하지 않았다.

Cycles에서 등대 및 해안 메시를 렌더링했고, Three.js에서 실제 두 GLB를 디코딩해 좌표·서로 다른 구조 및 기단이 감포 지형과 접하는지 검사했다. 이 모델은 공개 외관 근사이며 현장 측량, 수로 도면, 실내 모델 또는 항해용 자료가 아니다.

OSM 좌표·해안선 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 원본 범위와 해시는 `data/songdaemal-lighthouse-exterior.json`에 적었다.

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-songdaemal-lighthouse-exterior.py -- \
  --repo . --source data/songdaemal-lighthouse-exterior.json --terrain out/world-editable/gampo.glb --out out
npx --no-install gltfpack -i out/songdaemal-lighthouse-exterior.glb -o assets/songdaemal-lighthouse-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/songdaemal-lighthouse-exterior-metrics.json data/
node --test tests/songdaemal-lighthouse-exterior.test.mts
blender -b out/songdaemal-lighthouse-exterior.blend -P scripts/render-songdaemal-lighthouse-exterior.py -- \
  --metrics data/songdaemal-lighthouse-exterior-metrics.json --terrain out/world-editable/gampo.glb --out docs/renders
```
