# 경주 석굴암 · 현대 목조 보호각 공개 외관

토함산에서 볼 수 있는 **목조 보호각의 바깥 모습**을 제작했다. 석굴암 내부를 재현한 모델은 아니다. 사진에 보이는 곡선 기와지붕과 기와 마구리, 붉은 기둥, 옥색 단청·공포, 밝은 벽체 및 청록색 살창의 외형을 편집 가능한 메시로 분리했다. 정면과 측면은 불투명하고, 실제 문 작동이나 시야·통과 경로를 재현하지 않는다.

## 공개 자료와 표현 범위

- [국가유산청 국가유산포털](https://www.heritage.go.kr/heri/html/HtmlPage.do?pageNo=1_2_2_0&pg=%2Funesco%2FHeritage%2FHeritage_01.jsp)과 [석굴암 공식 페이지](https://www.seokguram.org/)에서 대상 유산을 확인했다. [동국대학교 불교문화재 연구](https://buddhaland.dongguk.edu/article?dataId=KBA0008714)에 따라 바깥 목조 덮개는 신라시대 굴 본체와 구분했다.
- [rinux의 공개 전경](https://commons.wikimedia.org/wiki/File:Rinux1.jpg), [Julien Ambrosiano의 공개 외부 원경](https://commons.wikimedia.org/wiki/File:Korea-Gyeongju-Seokguram_grotto-Outside_view-01.jpg)의 보이는 지붕 곡선·색상·살창을 참고했다. 사진은 재질에 넣지 않았다. 사찰 기록이나 실측을 근거로 기와 수·단청 문양 비례를 고증했다고 주장하지 않는다.
- [OpenStreetMap 외곽 Way 372401044](https://www.openstreetmap.org/way/372401044)의 공개 외부 건물만 사용했다(객체 수정 2023-11-19). [© OSM contributors, ODbL 1.0](https://www.openstreetmap.org/copyright). 계산된 지도 외곽은 약 11.30×7.64m로, 측량 치수가 아니다. 원점은 기존 경주 투영식과 Copernicus DSM(기존 표시 고도 2배)을 따른다. 지형 격자에 걸쳐 약 3.13 장면미터의 높이차가 있으므로 석조 받침은 건물 외곽 안에서만 지형과 맞춘 근사 표현이다. 실제 월대 높이로 해석하면 안 된다.
- 공개 방문 사진에 외부 계단이 보이지만 개별 발판·월대 외곽을 확인할 수 있는 출처를 확보하지 못했다. 따라서 **외부 계단, 별도 월대와 접근 동선, 산 뒤 굴 형상, 통로, 본존불 및 기타 불상, 보호시설/장비**는 포함하지 않았다. 광역 지형을 자르지 않고 기존 지면을 사용한다.

## 산출물과 검증

- [편집용 Blender](../../../models/gyeongju-night-facilities-03.blend) · [외관 Cycles 스틸](../../renders/seokguram-exterior.jpg) · [기와·단청 상세 Cycles 스틸](../../renders/seokguram-exterior-detail.jpg) · [실제 웹 GLB Chromium 캡처](../../renders/seokguram-exterior-browser.jpg). Chromium 캡처는 독립 에셋 검수 화면이다. 실제 사이트의 배포나 딥링크가 완료됐다는 뜻이 아니다.
- `assets/seokguram-exterior.glb`: 원시 2,390,168 B에서 Meshopt 1,047,880 B. 좌표 양자화나 삼각형 간소화는 하지 않았다. Cycles의 미세 표면 요철은 Blender 원본에만 있다. 사진 텍스처는 없다.
- 통합 시 기존 장소 ID `seokguram`을 유지하고, 에셋이 있을 때에만 `src/seokguram-exterior-place.json`을 추가 장소 목록에 넣는다. 에셋은 `seokguram-exterior.glb`, 정면 관측 `frameDirection: [0.88,.26,.46]`, `frameAsset: false`와 장소의 `eyeOffsetMetres` 조합을 사용한다. GLB 좌표는 월드에 이미 맞췄으므로 별도 위치 이동, 지형 컷, 비행 충돌 계층 추가가 필요하지 않다.

```sh
python scripts/extract-seokguram-exterior.py --osm /path/to/public-osm-area.xml
blender -b --python-exit-code 1 --python scripts/seokguram-exterior.blender.py -- /tmp/seokguram --render
node_modules/.bin/gltfpack -i /tmp/seokguram/seokguram-exterior.glb -o assets/seokguram-exterior.glb -cc -noq -kn -km
node --test tests/seokguram-exterior.test.mts
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/seokguram node tests/browser-seokguram-exterior.ts
```
