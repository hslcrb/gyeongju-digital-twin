# 경주 남산 용장사곡 삼층석탑: 공개 외관과 자연암반 접점

내남면 용장리 산1-1에 현존하는 보물 **경주 남산 용장사곡 삼층석탑** 한 기와 석탑 바로 아래의 노출암만 모델링했다. 남산동 동·서 삼층석탑, 용장계 제3사지 탑, 용장사곡 석조여래좌상 및 마애불과 다른 대상이다. 옛 사찰, 계단·등산로·접근 안내, 발굴 부재, 수목 배치, 석탑 내부 및 사리공은 이 작업의 범위 밖이다.

## 공개 자료와 모델의 근사 범위

- [국가유산포털](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=12%2C01860000%2C37&pageNo=1_1_1_0) 및 [국가유산청 해설](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0001860000000&ccbaCpno=1123701860000&ccbaCtcd=37&ccbaKdcd=12): 현존 삼층탑이 별도 하층기단을 쌓지 않고 암반을 받침으로 사용함을 확인했다. 국가유산청 공개 [전경](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=1), [정면](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=2), [암반과 입면](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=3), [맞은편 사진](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=5) 등 여섯 장을 외형·암반 접점의 시각 참조로만 사용했다. 사진, 항공 타일, 타사 텍스처는 이 패키지에 넣지 않았다.
- [한국민족문화대백과사전](https://encykorea.aks.ac.kr/Article/E0002849)의 높이 442cm, 암반 위 6cm 굄, 일단의 상층기단과 7장 면석의 조합, 갑석 위 두 단 몸돌 굄, 몸돌 3기와 각 지붕돌 밑 4단 받침을 모델에 반영했다. 1층 몸돌이 상대적으로 길고 2·3층은 짧으며 처마 끝만 가볍게 들린다. 상륜부와 내부는 만들지 않았다. 최상층 상면의 작은 찰주 흔적은 해설에 있으나 사진의 가시·치수 근거 부족으로 깊이가 있는 홈을 만들지 않았다. 기단 폭과 상세 비례, 향, 암반의 결·외곽은 사진 기반 근사이며 측량이나 스캔이 아니다.
- [OSM N6478262287](https://www.openstreetmap.org/node/6478262287)의 공개 석탑 표식(v4, 35.7811597°N, 129.2228455°E)을 썼다. [Esri 북향 항공 z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103136/225169)에서 그림자와 밝은 암반이 있는 동일 능선 위치를 교차 확인했다. OSM 점은 타일 (52.345,232.314)로 들어간다. 주변 밝은 노출암만 분해 가능하고 탑 외곽이나 정확한 지붕 중심은 불분명해 OSM 점을 임의로 이동하지 않았다. 현 모델의 약 8° 방향은 공개 사진을 참고한 근사다.
- 배포와 같은 assets/gyeongju.glb (Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd) 안 Copernicus DSM을 직접 디코드하여 삼각형 높이를 보간했다. OSM 점의 표시 높이 626.982m, 기단 네 모서리 625.651–628.313m, 노출암 위 탑 기준 약 628.853m이다. 이는 앱의 수직 스케일 좌표이고 현장 표고가 아니다. 거친 DSM의 경사를 그대로 기단 높이로 확대하지 않고 가장 높은 기단 모서리보다 0.54m 높은 작은 수평 암반 접점으로 연결했다. 불규칙 암반 13꼭짓점 바깥 윤곽은 DSM에 60mm 가라앉히고 내부를 부드럽게 연결했다. 반경 4.8m 안, 약 8×7m만 적용하며 주변 DSM과 충돌 지면·도로·숲을 바꾸지 않는다. 큰 지형 덮개나 인공 수직 벽은 없다.
- 실제 로드한 기존 모델들과 투영 삼각형 접촉 없음: 여유 포함 모델 경계에서 삼릉 2,130m, 통일전 2,335m, 불국사 9,756m 이상. 도시 OSM 건물 후보 없이 마스크가 필요 없다. 도시 디코드 검사는 로컬 사본, 지역 DSM은 위 배포 원본과 동일하다. 웹에서 보이는 뒤편 수목은 기존 숲이다. 다른 각도에서는 기존 절차적 수목이 앞을 지나므로 초기 카메라를 노출암과 석탑을 볼 수 있는 쪽에 고정했다.

## 산출물·검수

편집 파일은 models/yongjang-pagoda.blend. 문서용 Cycles 장면만 광역 DSM 프리뷰와 조명을 가진다. 웹용 assets/yongjang-pagoda.glb에는 탑과 국소 노출 암반만 남기며 조명·카메라·사진·지형을 포함하지 않는다. Blender의 절차적 표면 질감은 글TF로 전환하지 않고 파일에 직접 기록한 돌의 기본 팔레트를 사용한다. 61,912B와 5,330개 삼각형을 유지하며, Meshopt 병합으로 41에서 11 draw call로 줄였다. 실제 Cycles 2컷과 1152×800 WebGL 화면의 경로는 docs/renders/yongjang-pagoda-{outcrop,stonework,browser}.jpg. Vite에서는 ?place=yongjang-pagoda가 같은 세계 좌표 자산을 한 번만 요청하고 로딩된 레이어로 표시한다.

```sh
python scripts/derive-yongjang-pagoda.py /path/to/osm-bbox.xml data/yongjang-pagoda.json
node scripts/inspect-yongjang-context.ts assets data/yongjang-context.json
blender -b -t 10 --python-exit-code 1 --python scripts/build-yongjang-pagoda.py -- out/yongjang --render
python scripts/prepare-yongjang-place.py out/yongjang/grade.json src/yongjang-pagoda-place.json
node_modules/.bin/gltfpack -i out/yongjang/yongjang-pagoda.glb -o assets/yongjang-pagoda.glb -cc -vp 16 -vn 10 -km
node --test tests/yongjang-pagoda.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-yongjang-pagoda.ts
```

[18회차 Blender 원본의 삼층석탑·노출 암반](../../../models/gyeongju-night-facilities-18.blend) · [남산의 기존 숲과 함께 본 Chromium](../../renders/yongjang-pagoda-browser.jpg).
