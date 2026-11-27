# 감포항 남방파제등대 · 공개 외관

감포항 남방파제 끝에 있는 백색 등탑을 복원했다. 송대말등대가 아니다. 감은사지 삼층석탑의 계단식 실루엣을 어두운 그림으로 칠하는 대신, 두 외벽에서 실제로 배경이 비치는 입체 개구부로 만들었다. 원형 기단, 사진에서 보이는 외부 계단과 난간, 비교적 가는 사각 기둥, 쐐기 모양의 탑체, 상단 사각 덱, 원형 청록 반사 유리와 백색 돔을 각각 편집할 수 있다. 다른 두 입면의 양각풍 윤곽, 층별 비례 및 패널 단면은 관찰을 바탕으로 근사했다.

## 근거

- [해양수산부, 2021년 12월 이달의 등대](https://www.mof.go.kr/doc/ko/selectDoc.do?bbsSeq=17&docSeq=43849&menuSeq=381)는 감포항 남방파제에 위치한 등대, 삼층석탑을 음각화한 외관, 주변 해상공원을 소개한다.
- [대한민국 정책브리핑, 등대여권 챙겨 떠나는 등대 여행](https://www.korea.kr/briefing/policyBriefingView.do?newsId=148901392)은 방파제 끝단과 백색 등탑의 사진을 제공하며 높이를 16m로 설명한다. 16m는 지형 높이와 별개인 등탑 모델의 외관 높이 기준이다. 두 공식 자료의 설치 관련 연도 표현에는 차이가 있어 건립 연혁을 이 작업의 근거로 삼지 않았다.
- [경주문화관광, 송대말등대](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=266&mnu_uid=4715)는 두 등대를 명시적으로 구분한다. [감포 해상공원 공개 사진](https://www.gampoya.co.kr/tour/%EA%B0%90%ED%8F%AC%ED%95%AD-%EA%B0%90%ED%8F%AC%ED%95%B4%EC%83%81%EA%B3%B5%EC%9B%90/)은 원통형 등롱과 전체 개구부의 보조 시각 근거다. 광원이나 밝기, 실제 점멸주기는 구현하지 않았다. 참고 사진은 재질이나 텍스처로 배포하지 않는다.
- 좌표: © [OpenStreetMap 기여자](https://www.openstreetmap.org/copyright), [등대 노드 13739109729](https://www.openstreetmap.org/node/13739109729), [방파제 면 1500640502](https://www.openstreetmap.org/way/1500640502), [접근로 1500640503](https://www.openstreetmap.org/way/1500640503). 등대 노드 35.8040522°N, 129.5092362°E. 기존 감포 자산엔 별개인 송대말등대 노드 13729267611의 개념 모델만 있다. 방위각은 접근로의 방향과 공개 사진을 바탕으로 잡았으며 측량값이 아니다.

## 통합/검증

- 기존 `gampo.glb`의 방파제 표면과 산·바다·해안선은 편집하거나 마스킹하지 않았다. 모델 고정 위치는 GLTF `[26.9161873949, 0.0032, 3.1058949096]`; 기존 Blender 방파제 표면 월드 높이 +3.2m에 4.5cm 삽입해 작은 틈을 없앴다. 1 월드 단위는 1km.
- 원본 편집은 로컬 미터 단위 `gampo-south-breakwater-lighthouse.blend`. 지리 위치가 적용된 편집용 `gampo-south-breakwater-lighthouse-city.blend`, 웹용 `gampo-south-breakwater-lighthouse-city.glb`는 공개 외관만 포함한다. 렌더용 방파제, 소파블록, 바다는 로컬 파일의 별도 컬렉션이며 실제 배포 모델에는 없다.
- 감포 근경 그룹의 보기 시작점으로 `cameraWorldExample`/ `glTFWorldFocus`를 쓸 수 있다. 컷은 없다. 사진에 근거한 경관 시뮬레이션으로, 항해 자료·시설 접근 정보·등대 조작·내부 장비·안전/토목 성능 시뮬레이션을 대체하지 않는다.
- 생성: `blender -b --python-exit-code 1 --python build-gampo-south-breakwater.py -- models/gampo.blend out`. `gltfpack -i out/gampo-south-breakwater-lighthouse-city-raw.glb -o out/gampo-south-breakwater-lighthouse-city.glb -cc -kn -ke -noq`로 월드 좌표 정밀도를 보존하여 압축한다.
- 검증: Blender에서 원래 방파제 메시의 기단 투영 7개 지점 및 탑 상·하단, 외관 개구부와 벽체를 각각 검사한다. 웹 뷰어와 동일한 Three.js GLTFLoader/MeshoptDecoder로 GLB 재로딩하고 재질 및 범위를 검증한다.
