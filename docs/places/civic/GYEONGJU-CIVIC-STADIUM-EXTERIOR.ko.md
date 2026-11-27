# 황성공원 · 경주시민운동장 공개 외관

황성공원에 있는 타원형 **경주시민운동장**의 외벽, 밝은 상부 띠, 외측 보강 리브, 서측 관람동의 어두운 패널과 얕은 녹색 계열 차양, 조명탑의 외부 실루엣을 모델링했다. 경주실내체육관·황성축구공원·예술의전당은 다른 시설이며 이 모델에 포함하지 않는다.

## 공개 자료와 표현 범위

- [경주시 제공 공중 사진이 실린 2026년 경주신문 보도](https://www.gjnews.com/news/view.php?idx=85139)에서 타원형 경기장과 인접 체육시설을 분리하고, 회색·흰색 외곽 조합, 높은 서쪽 부분, 차양 및 조명탑 실루엣을 대조했다. 정비계획이 실제로 완료됐는지 또는 경기장 이전이 확정됐는지는 모델이 나타내지 않는다.
- [홈 구장 안내의 경주한수원축구단 공개 사진](https://www.khnpfc.co.kr/cl/std_01.php)과 [Haena96의 2024년 공개 사진(CC0, Wikimedia)](https://commons.wikimedia.org/wiki/File:Gyeongju_Civic_Stadium.jpg)은 타원형 외곽과 사진에 드러나는 상단 색띠를 비교하는 데만 사용했다. 실내를 만들지 않았고, 외관 사진도 재질이나 결과 파일 안에 넣지 않았다.
- [OpenStreetMap 경주시민운동장 Way 640767501](https://www.openstreetmap.org/way/640767501)의 18개 외곽점(지도 객체 수정 2023-10-28)을 기존 경주 월드 좌표로 투영했다. 지도 외곽 범위 약 147.67×206.07m. 모든 원래 점을 그대로 두고 점 사이만 기준 직선에서 최대 0.65m 휘게 했다. 벽 높이, 콘크리트 리브 간격, 색띠와 조명탑의 외형·위치는 사진을 참고한 근사이며 측량 수치가 아니다. [© OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright).
- **출입구 외형을 특정할 자료가 부족해 생략했다.** 실내, 출입·통행 동선, 운영·보안, 전광판 내용, 개별 관람석, 경기장 내부 설비, 실제 육상 트랙과 필드 라인은 제작하지 않았다. 위에서 보이는 관람동 가장자리 색띠는 외부 실루엣을 표현한 것이며 좌석 배치도가 아니다. 광역 지형과 기존 식생은 변경하지 않았다.

## 결과와 검증

- [편집용 Blender](../../../models/gyeongju-night-facilities-05.blend) · [외곽 전체 Cycles 렌더](../../renders/gyeongju-civic-stadium-exterior.jpg) · [서쪽 외벽 Cycles 상세](../../renders/gyeongju-civic-stadium-exterior-detail.jpg) · [실제 Chromium 지도 캡처](../../renders/gyeongju-civic-stadium-exterior-browser.jpg). Blender 문서의 단색 지면은 외곽을 검토하기 위한 지형 미리보기이며 GLB에 포함되지 않는다.
- Web GLB는 원시 357,620 B에서 Meshopt 167,756 B로 압축했다(좌표 재양자화·삼각형 간소화 없음). Cycles의 절차적 콘크리트 요철은 Blender에만 있고, 웹은 같은 3D 매스와 색상으로 표시된다.
- 실제 로컬 앱에서 `?place=civic-stadium` 딥링크를 열어 전용 외관 GLB가 내려받아지고 지도에 표시되는 것을 확인했다. 배포 완료를 뜻하지 않는다.

```sh
python scripts/extract-gyeongju-civic-stadium.py --osm /path/to/public-osm-area.xml
blender -b --python-exit-code 1 --python scripts/gyeongju-civic-stadium-exterior.blender.py -- /tmp/gyeongju-stadium --render
node_modules/.bin/gltfpack -i /tmp/gyeongju-stadium/gyeongju-civic-stadium-exterior.glb -o assets/gyeongju-civic-stadium-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-civic-stadium-exterior.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/gyeongju-stadium node tests/browser-gyeongju-civic-stadium-exterior.ts
```
