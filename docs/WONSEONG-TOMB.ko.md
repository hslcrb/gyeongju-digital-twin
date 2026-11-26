# 외동 원성왕릉(괘릉) 현존 봉분과 외부 석조

사적 **경주 원성왕릉(괘릉)**의 현재 봉분 외부에 한정한 3D 메시다. 김유신묘·태종무열왕릉과는 대상·위치가 다르다. 봉분, 바로 붙은 원형 호석과 갑석, 얇은 부채꼴 석판 띠, 원형 난간, 바로 앞 조금 동쪽 사각 석상만 들어 있다. 무덤 내부·지하·발굴 유구·전설의 옛 연못·새 접근로나 산책로는 만들지 않았다. 봉분 중심에서 약 80m 밖에 별도로 놓인 사자상·인물석·석주군도 포함하지 않았다.

## 자료와 위치 검증

- [국가유산청 국가유산포털](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700260000&pageNo=1_1_1_1), [경주시 해설](https://www.gyeongju.go.kr/tour/page.do?chaNo=3244&cmd=2&mnu_uid=4798), 국가유산청 공개 [항공](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=1), [앞 정면](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=2), [가까운 사각 석상](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=3), [난간 근경](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=4), [호석 부조 근경](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=5)을 대조했다. 사진·항공 원본과 문양 이미지는 결과 파일에 넣지 않았다.
- [한국민족문화대백과사전](https://encykorea.aks.ac.kr/Article/E0002826)의 23m 지름·높이 6m, 약 95cm 호석, 두 면석 사이의 십이지 부조 탱석, 약 1.1m 폭의 석판 띠, 남아 있는 25개 돌기둥과 현재 복원 난간살 2단을 모델 기준으로 삼았다. 공식 사진에서 무복의 낮은 부조가 보인다. 공개 말상은 남쪽 면에 별도 낮은 새김 형태로 나타냈고, 나머지 열한 몸·모자 윤곽은 부조의 존재와 위치만 보여 주도록 근사했다. 전부의 세부 동물머리·자세·마모를 확인한 복제품이 아니다.
- 위치에는 [OSM 괘릉 노드](https://www.openstreetmap.org/node/5923867886)와 [Wonseong 표식](https://www.openstreetmap.org/node/5923867786)을 이름 확인에만 썼다. 두 노드는 실제 봉분 중심보다 각각 약 54.82m, 27.68m 남쪽이다. [Esri 북향 항공 z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103156/225240)과 [북쪽 인접 타일](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103155/225240)에서 원형 테두리의 보이는 호와 공식 항공을 맞췄다. 타일 (39.5, 22.1)을 중심으로 정했고 계산 좌표는 35.75978985°N, 129.32028025°E다. 작은 사각 석상의 타일 좌표 (46.2, 52.5)는 봉분에서 동쪽 약 3.24m·남쪽 약 14.71m. 항공 판독과 좌표는 측량이 아니며 북쪽은 일부 수림에 가려 있다.
- 배포와 같은 assets/gyeongju.glb Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd의 Copernicus DSM을 실제 디코드했다. 중심 237.755, 난간주 주변 접점 235.804–239.794, 바로 앞 석상의 중앙 235.402는 앱 표시 높이이며 지역 고도나 현장 측량이 아니다. 약 4m의 앱 DSM 높이차에 맞춰 돌기단·난간·석판 띠를 각 위치의 삼각형에 맞췄다. 문헌처럼 실제 현장의 수평·세부 석재 높이를 재현했다고 말하지 않는다. 봉분 정상은 중심 원본 DSM +6m에 두고, 완만한 곡면 가장자리만 돌기단 높이로 이었다. DSM을 잘라 나눠 놓거나 외부에 큰 평면을 깔지 않았다.
- 기존 모델과 투영 삼각형 겹침 없음: 보수적인 4m 주변 포함 기준 김유신묘 약 15.04km, 무열왕릉 13.90km, 오릉 12.14km, 불국사 3.39km. 도시 건물 마스크 후보 없음. 도시 모델은 당시 로컬 파일로 검증했고 배포 동일성은 지역 DSM만 검증했다. 주변 지면·길·숲의 원 자료에는 손대지 않았다. 통합 시 실제 원형 봉분에 나무가 자라 보이는 오류를 수정한다. 재구성 메시가 붙은 경우에만 봉분 반경 13m 윤곽에 들어온 기존 ESA 기반 가상 하층 수관 9개를 제외하고, 같은 표본에서 37m 이내의 바깥 뿌리 43개 및 더 먼 숲을 그대로 둔다. 메시 로드 실패 시 이 예외도 적용하지 않는다.

## 편집 및 검수

- models/wonseong-tomb.blend: 11개 편집 가능한 메시와 Cycles 비교 카메라. 원본 DSM 프리뷰는 별도 컬렉션에 있고 마운드 GLB에는 없다. 봉분은 단색이 아닌 원형 곡면과 자체 꼭짓점 잔디 톤을 사용한다. 외부 돌의 이음새·부조·두 줄 난간·앞 사각 석상은 실제 메시다.
- assets/wonseong-tomb.glb: 156,680B world-space Meshopt, 26,292개 삼각형과 8개 재료, draw call 24 → 8. GLB에 사진·카메라·외부 URI·독립 지면 없음. 실제 메시 범위는 봉분 중심 반경 17m 미만이다.
- docs/renders/wonseong-tomb-{mound,stonework,browser}.jpg. 실제 Cycles 전경 및 호석 근경, Chromium에서 ?place=wonseong-tomb의 로딩/요청 1회/레이어 상태. Node에서 OSM 오프셋, 항공 좌표 역투영, 두 난간 높이와 25개의 실제 끝돌, 봉분 높이와 꼭짓점 색, 석상 접지를 확인했다.

```sh
python scripts/derive-wonseong-tomb.py /path/to/osm-bbox.xml data/wonseong-tomb.json
node scripts/inspect-wonseong-context.mjs assets data/wonseong-context.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-wonseong-tomb.py -- out/wonseong --render
python scripts/prepare-wonseong-place.py out/wonseong/grade.json src/wonseong-tomb-place.json
node_modules/.bin/gltfpack -i out/wonseong/wonseong-tomb.glb -o assets/wonseong-tomb.glb -cc -vp 16 -vn 10 -km
node --test tests/wonseong-{tomb,forest}.test.mjs
npm run build
CHROMIUM=/path/to/chromium GYEONGJU_NIGHT_WONSEONG_AND_CHEOKSA_ONLY=1 node tests/browser-smoke.mjs
```
