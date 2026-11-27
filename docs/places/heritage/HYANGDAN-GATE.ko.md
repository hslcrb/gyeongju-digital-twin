# 경주 양동 향단: 바깥대문 외관의 높은 한 칸

양동마을의 보물 **향단**에서 **동쪽 바깥에서 보이는, 현재 외부 대문채의 한 칸**만 제작했다. 본채에 붙은 옛 중문과 다른 대상이며, 양동 관가정도 아니다. 여기서는 실내, 마당, 다른 건물·부속 공간, 현 이용·점유, 별도 담장·계단·접근 동선, 출입 장치 및 내부에서 보는 쪽의 세부를 재현하지 않았다. 목재 전면은 닫힌 불투명 메시다.

## 공개 근거, 범위와 위치

- [국가유산청 국가유산포털: 경주 양동 향단](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=12%2C04120000%2C37&pageNo=1_1_1_1)으로 정식 명칭과 유산을 확인했다. [국가유산 디지털 서비스의 대문 정면](https://digital.khs.go.kr/record/imageViewObjectStorageFile.do?ichDataUid=13921658968036306359&type=T)과 1999 정밀실측의 [대문채 동측면 사진](https://digital.khs.go.kr/record/imageViewObjectStorageFile.do?ichDataUid=13984451452613786500&type=T)에서 현재 외부에 보이는 우드 색, 솟은 한 칸의 높이와 외부 서까래·기단을 확인했다. [서측면 기록](https://digital.khs.go.kr/record/imageViewObjectStorageFile.do?ichDataUid=13984451453908786854&type=T)은 어느 쪽에 높은 기와면이 있는지 교차 대조에만 사용했다. 원본 사진, 항공 타일, 내부 도면은 패키지에 포함하지 않았다.
- [한국민족문화대백과사전](https://encykorea.aks.ac.kr/Article/E0062889)에서 해당 바깥대문채가 1995년에 지어졌고 동향 3칸임을 확인했다. [Korea Journal 57(3), 2017, 표 6](https://www.accesson.kr/kj/assets/pdf/8431/journal-57-3-112.pdf)에는 두 시설의 현재 외문과 옛 대문이 서로 구분되어 있다. 국가유산청 기록과 항공에 함께 들어맞는 **남쪽의 높은 한 칸**만 모델링했고 옆 두 칸은 제외했다.
- [OSM 향단 관계](https://www.openstreetmap.org/relation/10954658)는 장소 구분에 썼다. [OSM way 787561507](https://www.openstreetmap.org/way/787561507)의 남쪽 끝과 [북향 Esri 항공 z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/102940/225191)에서 그 남단에 드리운 지붕 흔적을 맞췄다. 세계 좌표 변환의 입력은 타일 (40.3, 73.7), 계산 결과 35.99990971°N, 129.25299329°E. 수치 자릿수는 측량 정확도를 의미하지 않는다. 범위는 단일 베이이고, 항공에서 처마 끝 픽셀이 명확하지 않아 폭·높이와 방향(88.2°)은 외관 사진 비례를 포함한 근사다. OSM 전체 폴리곤이나 기존 지붕 둘레는 배포 파일에 저장하지 않았다.
- 지역 배포와 같은 Copernicus DSM(assets/gyeongju.glb Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd)을 디코드한 삼각형에서 기둥 자리 근처 네 모서리의 높이 54.140–55.334 표시 m를 확인했다. 기단 범위 약 2.76×2.54m 안에서만 그 높이에 돌 하부를 맞추어 단차를 연결했다. 네 시작점은 DSM보다 55mm 들어가고, 상면 기준은 55.459 표시 m이다. 현장 표고나 기존 배수·지형 개조가 아니다.
- 기존 **관가정** 메시까지 모델링 범위와 4m 여유를 포함해 44.62m 이상 이격. 양동·옥산서원·지역 로드된 도로 및 로컬 도시 파일과 투영 삼각형 교차 0. 도시 소스 후보 0. 기존 마을·길·숲에 마스크 또는 삭제가 없으며 배포와 동일한 지역 원본 지형을 제외한 도시 비교는 해당 로컬 미러에 한정한다.

## 형상과 검수

밝은 화강암 주초, 석재 기단 연결부, 낡은 목재 기둥·띠장·판문, 처마의 서까래 끝, 굽은 기와면과 낱개 둥근 기와 끝, 측면의 얕은 목재 박공은 실제 Blender 메시다. GLB 검사에서 용마루 기와 끝은 상면 위 약 4.257m로, 사진 비례 모델값이다. 문 뒤 공간이나 외부 통과를 유도하는 투명한 틈을 만들지 않았다. 공개 사진에 있었던 임시 종이나 불확실한 패턴은 생략했다.

- models/hyangdan-gate.blend: 편집할 수 있는 외부 메시 13개와 별도 Cycles 스튜디오. Cycles 미리보기 지형·빛·카메라는 GLB에서 제외.
- assets/hyangdan-gate.glb: 151,932 B, world-space Meshopt, 11,598개 삼각형, 16개 재료, 35 → 16 draw call. 사진·카메라·지형·외부 참조 없음.
- docs/renders/hyangdan-gate-{front,tiles,browser}.jpg: 바깥쪽의 두 실제 Cycles 렌더와 공개 정면 쪽 데스크톱 WebGL.
- ?place=yangdong-hyangdan-gate: 모델 요청 1회, 지정 레이어 로드, 실제 Chromium 런타임 검사. Node에서 항공 역투영, 원본 DSM의 모서리 접지, 기와 메시에 대한 양측 샘플, 세 전면 레이의 불투명 접촉을 확인.

```sh
python scripts/derive-hyangdan-gate.py /path/to/osm-bbox.xml data/hyangdan-gate.json
node scripts/inspect-hyangdan-context.ts assets data/hyangdan-context.json
blender -b -t 10 --python-exit-code 1 --python scripts/build-hyangdan-gate.py -- out/hyangdan --render
python scripts/prepare-hyangdan-place.py out/hyangdan/grade.json src/hyangdan-gate-place.json
node_modules/.bin/gltfpack -i out/hyangdan/hyangdan-gate.glb -o assets/hyangdan-gate.glb -cc -vp 16 -vn 10 -km
node --test tests/hyangdan-gate.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-hyangdan-gate.ts
```

[19회차 Blender 편집 원본의 향단 장면](../../../models/gyeongju-night-facilities-19.blend) · [실제 Chromium](../../renders/hyangdan-gate-browser.jpg).
