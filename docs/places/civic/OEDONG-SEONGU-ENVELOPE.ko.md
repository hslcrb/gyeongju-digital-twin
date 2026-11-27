# 외동읍 입실리 성우빌라 · GIS 외곽 파일럿

경주시 외동읍 외남로 1894-3의 단일 건물이다. [도로명 색인](https://juso.zzxxccvv.com/a/%EA%B2%BD%EB%B6%81/%EA%B2%BD%EC%A3%BC%EC%8B%9C/%EC%99%B8%EB%82%A8%EB%A1%9C/1894-3)과 [별도 주소·층수 색인](https://cdn.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EB%B6%81-%EA%B2%BD%EC%A3%BC%EC%8B%9C-%EC%99%B8%EB%8F%99%EC%9D%8D-%EC%84%B1%EC%9A%B0%EB%B9%8C%EB%9D%BC/aeid69)은 신원과 지상 4층을 교차검토하는 데에만 썼다. 두 색인은 도면·외관·건축물대장의 대체가 아니다.

[OpenStreetMap w845876438](https://www.openstreetmap.org/way/845876438)의 2026-11-24T21:21:23Z 캐시 스냅샷에서 위치, 22개 고유 꼭짓점, 4층·15m·시멘트 블록·녹색 지붕 **태그**를 읽었다. 면적 581.475m²는 이 윤곽의 프로젝트 좌표 투영 면적이며 대장 면적·실측 높이가 아니다. © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 별도 측량 좌표는 사용하지 않았으며, 원시 경위도 노드와 태그를 소스 JSON에 함께 남겼다.

## 견본의 범위

- 윤곽선을 그대로 높인 닫힌 Blender 메시 한 개다. 녹색은 매핑 태그의 시각화이고, 중립 회색은 실제 도장색 추정이 아니다. 평탄한 상단은 외곽의 중립 표현으로 실제 지붕 형태를 단정하지 않는다.
- 창호, 문, 간판, 발코니, 세대별 정보, 실내 구조는 만들지 않았다. 공개 자료에 맞춘 상세 외장 검증이 되면 GIS 원본과 별도로 교체할 수 있다.
- 4,068바이트 Meshopt GLB에 84개 삼각형과 두 재질만 있다. 국지 도로·지형은 검수 이미지에만 포함하며 GLB에 중복으로 넣지 않았다. 원래 지형이나 도로를 자르거나 기존 건물을 숨기지 않는다. 이 파일럿은 별도 확대 진입에만 연결할 수 있도록 장소 데이터를 준비했으며 전역 자동 표출·교체는 하지 않는다.

## 기존 세계와 접합

지역 DSM·시가지 GLB, 도로 5개 렌더 타일과 도로 상세, 외동공설시장 등 모델을 실제 삼각형으로 검사했다. 이 좌표에서 주변 검수창을 실제로 관통한 지형·도로 입력의 표면을 사용해 143개 내부점, 경계 912점에서 확인했다. 쓸 수 있는 휴리스틱상 137개 GLB를 스캔했고 계림 숲과 황리단길 포켓 모델은 Node 이미지 디코더 제한으로 읽지 못했다. 두 에셋은 각각 명시된 다른 장소의 로컬 모델이며, 여기서 검사한 외동의 대체 대상으로 취급하지 않았다. 필수 검수 자산과 본 삼각형의 SHA-256을 측정 JSON에 남겼다.

| 측정 | 결과 |
|---|---:|
| 기존 표시 지형 모델 높이 범위 | 173.304–175.359 m |
| 지붕 기준 | 지형 중앙값 174.312 m + 높이 태그 15 m |
| 지표 아래의 최소 외곽 접지 여유 | 0.181 m |
| 가장 가까운 기존 도로 삼각형까지 평면 거리 | 4.831 m |
| 도로와 윤곽의 겹친 면적 | 0 m² |
| 기존 인접 시설 메시와 겹친 면적 | 0 m² (확인한 검수창) |

지형 높이는 디지털 트윈의 표시 좌표계이며 실제 측량 고도가 아니다. 같은 카메라·빛·지형·도로에서 새 건물만 껐다 켠 Cycles 컷이다. 주변 전체의 실사 장면은 아니다.

![기존 지역 모델: 같은 위치에 건물 외곽 없음](../../renders/oedong-seongu-envelope-before.jpg)

![GIS 견본: 원래 도로를 침범하지 않는 독립 외곽](../../renders/oedong-seongu-envelope-after.jpg)

## 재현

```bash
PYTHONPATH=/path/to/pyosmium python scripts/derive-oedong-envelope.py \
  /path/to/south-korea.osm.pbf data/gyeongju-buildings-20261124.odbl.json.gz data/oedong-seongu-envelope.odbl.json
node scripts/inspect-oedong-envelope.ts assets data/oedong-seongu-envelope.odbl.json out/context.json
BLENDER_VENDOR=/path/to/blender-python-shapely blender -b --python-exit-code 1 \
  -P scripts/build-oedong-envelope.py -- data/oedong-seongu-envelope.odbl.json out/context.json out
npx --no-install gltfpack -i out/oedong-seongu-envelope-raw.glb \
  -o assets/oedong-seongu-envelope.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/oedong-seongu-envelope.test.mts
```
