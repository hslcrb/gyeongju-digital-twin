# 경주시청 · 공개 본관 정면 외관

이 문서는 본관 정면의 첫 작업 기록이다. 신관·증축관·별관을 추가한 최신 모델은 [청사 외장 후속 개발기](GYEONGJU-CITYHALL-CAMPUS.ko.md)에서 볼 수 있다.

경주시청 기존 위치 표식을, 공개 사진에 보이는 본관 정면과 서쪽 낮은 연결부의 입체 외관으로 보강한다. 세로로 긴 밝은 돌기둥, 그 뒤의 어두운 격자형 유리, 상부의 좁은 창 줄과 밝은 띠, 지붕의 태양광 패널 행, 정면의 얕은 석재 캐노피를 분리 가능한 Blender 메시로 만들었다. 전면 지면은 사진과 기존 경주 지형을 참고한 얇은 시각용 포장·녹지이고, 실제 주차 구획이나 차량 통행을 재현하는 데이터가 아니다.

## 비교 자료와 범위

- [경주시 공식 청사 공중 외관도](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1584)에서 본관을 주변 건물과 구분했다. 제공 자료의 공공누리 제1유형 표기를 따랐으며, 공중 사진의 건물 구분만 참고하고 원본 이미지는 내장하지 않았다. 청사의 부서도나 실제 실내 배치·운영을 사용하지 않았다.
- [2022년 포항CBS 외관 사진](https://ph.nocutnews.co.kr/news/5691175), [2024년 경북신문 외관 사진](https://www.kbsm.net/news/view.php?idx=438956), [2025년 10월 공개 정면 사진](https://v.daum.net/v/20251015175513831)을 비교해 변하지 않는 건축 윤곽을 확인했다. 일시 배너, 전광판 내용, 차량, 차량 배치, 사람, 깃발은 모델링하지 않았다. 유리 면은 불투명하고 내부 공간이 없다.
- [OpenStreetMap Way 1138401440](https://www.openstreetmap.org/way/1138401440)은 청사의 여러 연결부를 포함한다. 공식 공중 사진을 참고해 주요 정면과 서쪽 낮은 날개 외곽을 분리했다. 지도에서 산출한 주요 정면 길이는 약 53.58m, 뒤쪽 깊이는 약 18.56m다. 연결부를 나눈 선, 외장 부재 높이와 세부 치수, 전면 포장과 조경 위치는 실측이 아닌 시각 추정이다. [© OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright). 양정로나 광역 지형을 자르지 않았다.
- 다른 청사 건물·부서·내부 작동·출입 관리·보호 설비는 제외했다. 고정 외부 이름표는 공공 기관 이름만 표시했다.

## 산출물 및 확인

- [편집용 Blender](../../../models/gyeongju-night-facilities-04.blend) · [전체 Cycles 스틸](../../renders/gyeongju-cityhall-exterior.jpg) · [정면 상세 Cycles 스틸](../../renders/gyeongju-cityhall-exterior-detail.jpg) · [실제 지도 Chromium 캡처](../../renders/gyeongju-cityhall-exterior-browser.jpg).
- 웹 `assets/gyeongju-cityhall-exterior.glb`는 좌표 양자화·삼각형 간소화 없이 원시 2,526,700 B에서 Meshopt 1,007,624 B로 압축했다. Blender 원본은 미터 좌표로 편집할 수 있고 GLB는 경주 지도의 기존 좌표와 Copernicus DSM 표면에 바로 맞는다. Blender의 절차적 벽·돌 미세 요철은 웹에 내장하지 않으며 참조 사진도 넣지 않았다.
- `?place=cityhall`로 열린 실제 Chromium의 로컬 빌드가 전용 모델을 불러오는지 확인했다. 배포 완료를 뜻하지 않는다.

```sh
python scripts/extract-cityhall-exterior.py --osm /path/to/public-osm-area.xml
blender -b --python-exit-code 1 --python scripts/gyeongju-cityhall-exterior.blender.py -- /tmp/cityhall --render
node_modules/.bin/gltfpack -i /tmp/cityhall/gyeongju-cityhall-exterior.glb -o assets/gyeongju-cityhall-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-cityhall-exterior.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/cityhall node tests/browser-gyeongju-cityhall-exterior.ts
```

이름표는 로컬 시스템의 Noto Sans CJK를 사용해 글자를 메시로 변환했다(OFL 1.1). 폰트 바이너리는 결과에 포함되지 않는다. 필요한 경우 `--font`로 같은 계열 설치 경로를 지정할 수 있다.
