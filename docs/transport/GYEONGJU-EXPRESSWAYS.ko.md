# 경주 고속국도와 나들목

경주시 행정경계 안의 **경부고속도로(1호), 동해고속도로 부산–포항 구간(65호), 북부 대구–포항 고속국도 구간(20호)**의 방향별 본선과 진출입로를 독립 Blender 모델로 제작했다. 경주·서경주·동경주·남경주 나들목 접근부와 북부 본선을 카메라 위치로 등록할 수 있다. 경주시 공지에서 2025년 한국도로공사가 승인한 기존 건천IC의 현재 명칭 **서경주IC**를 적용했다. 이 자산은 본선·램프·교량의 포장 자산이며 요금소 건물/영업소는 별도 레이어다.

## 공개 근거와 모델링 범위

- 원본: © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright). 프로젝트 원본 선형의 OSM way ID를 OSM API의 현재 버전·노드 ID·차로/교량/터널 태그와 맞췄다. 시경계 교차 시에만 새 절단점을 만들고, 나들목의 경로 종류는 좌표상 임의로 연결하지 않고 실제 OSM 공유 좌표로만 이어 붙였다. 반대 방향 차도를 하나의 더 넓은 도로로 합치지 않았다.
- 자료: [경주시 서경주IC 명칭 변경 공지](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=296372&step=258), [국가교통정보센터 고속도로 CCTV 노선](https://www.utic.go.kr/guide/cctvOpenData.do?key=5ZkrPBAt9seZyfWiqj13dCD6C5G0cBvhTZhr1SGQ), [국가법령정보센터 도로 구조·시설 기준](https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=286673).
- `width` 자료가 있으면 우선하고, 없으면 태그 차로 수와 국가 설계기준 최소 폭을 시각적으로 참고했다. 차로 수가 없는 링크에는 수치나 차선 분할을 추정해 데이터에 채워 넣지 않고, 포장 모델에 도로 유형별 기본 폭만 적용했다. 차선 도색 위치·패턴은 별도 측량값이 아니다.
- 노면은 아스팔트, 길어깨, 측벽과 바닥이 닫힌 입체 단면이다. 교량 태그가 확인된 링크는 별도 두께 데크로 분리했다. 표고는 기존 250m Copernicus DSM과 동일한 삼각형 보간 표면을 사용하고, 일반 구간은 경사가 달라질 때 추가 샘플을 넣었다. 교량의 고도는 접속점 간의 근사이며 교각이나 정확한 구조를 덧그리지 않았다.
- OSM 터널 22개 링크는 원본 데이터에는 유지하되 **지상 위에 가짜 길을 그리지 않았다**. 미검증 터널 내부나 출입구 건축, 실제 노면 폭·편경사·요금 장비까지 100% 같다고 할 수 없다. 이 모델은 지형 시각화용이며 주행·시설 운영용이 아니다.

## 검증

실제 프로젝트 경계로 잘라 얻은 257개 링크(지상 본선 92, 지상 램프 57, 교량 태그 86, 터널 22), 차로 태그 194개. 방향별 중심선 길이 합은 본선 87.940km, 램프 19.891km, 교량 13.000km, 데이터에만 남은 터널 30.435km다. 도로의 왕복 길이를 합산한 값이며 행정구역 통과 노선의 공인 연장과는 다르다. 실제 Meshopt GLB 벤딩·구간 형상과 데이터 소스 검사를 2개 통과했고, Blender Cycles에서 경주·서경주·동경주·남경주 주변 실제 나들목 경로를 촬영했다.

자산이 올라오면 기존 지역 개요 GLB의 `motorway`와 `motorway_link`만 대체한다. 구형 세부 도로 타일은 도로 종류가 아닌 재질에 따라 묶여 있어 전체 메시의 표시를 끄면 다른 도로까지 사라진다. 세부 도로 타일 전체 세트를 향후 함께 활성화한다면 원본 생성 단계에서 클래스별 분리를 다시 하고 중복을 확인해야 한다.

```bash
# raw/wayids-*.json은 기존 gyeongju-scene.json.gz의 OSM ID를
# https://api.openstreetmap.org/api/0.6/ways.json?ways=... 에 묶음으로 요청한 응답.
# raw/repair.json은 타일 경계에서 분할된 추적용 원래 ID 확인 응답(시 내 우회 ID 없음).
python scripts/prepare-gyeongju-expressways.py data/gyeongju-scene.json.gz raw data/gyeongju-expressways.odbl.json.gz
blender -b --python-exit-code 1 -P scripts/build-gyeongju-expressways.py -- data/gyeongju-expressways.odbl.json.gz data/gyeongju-scene.json.gz out/expressways --render
npx --no-install gltfpack -i out/expressways/gyeongju-expressways.glb -o assets/gyeongju-expressways.glb -cc -vpf -vp 16 -vn 10 -kn -km -ke
node --test tests/gyeongju-expressways.test.mjs
```

## 운영용 GLB와 장면 품질

고속도로 원시 GLB는 13,917,960바이트, 운영용 Meshopt GLB는 1,790,376바이트(약 87.1% 감소)다. 이전 압축 설정보다 위치 정밀도를 높여 시 전체 좌표에서 얇은 표시·가장자리의 위치 오차가 커지는 것을 줄였다. 원본 메시를 삭제하거나 본선·나들목의 선형을 바꾸지 않았다. 새 파일이 로드된 뒤에만 전역의 예전 고속도로 개요 면 두 개를 숨기고 철도·일반 도로는 유지한다. 포장 재질로 통합된 전역 도로 타일에서는 개별 고속도로만 일괄 제거할 수 없어서 전체 아스팔트를 자르지 않는다.

![경주 네 나들목의 실제 Blender 조감 비교](../renders/gyeongju-express-interchanges.jpg)

![동경주 나들목의 실제 Chromium 화면](../renders/gyeongju-expressway-web.jpg)
