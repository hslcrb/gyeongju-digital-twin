# 보문호 물너울교 · 곡선 데크와 달 모양 아치

[경주시 물너울교 안내와 사진](https://www.gyeongju.go.kr/tour/page.do?area_uid=34&cmd=2&code_uid=1011&listType=&mnu_uid=4715&pageNo=4&sortKwd=&srchKwd=), [경주시의 낮·밤 외부](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=4090), [공개 보문호반길 자료](https://gyeongju.go.kr/tour/page.do?mnu_uid=4740)를 맞춰봤다. 경주동궁원 뒤편의 보행 경관교이며 보문교 자동차 도로와 다르다. [OSM way 441854112](https://www.openstreetmap.org/way/441854112)의 여덟 점을 모두 지나도록 곡선을 만들었다. 지도 절선 합은 124.21m로, 교량 준공 도면의 길이로 주장하지 않는다.

![물너울교 하얀 아치와 보문 지형의 Cycles 외관](../../renders/bomun-mulneoul-overview.jpg)
![나무 데크와 푸른 유리 난간을 확인하는 Cycles 근경](../../renders/bomun-mulneoul-deck.jpg)

- 낮에 보이는 한 개의 흰 강철 아치는 내부가 열린 메시다. 옆에서 보이는 사선 케이블과 푸른 유리 난간, 바닥 나뭇결 방향의 이음, 콘크리트 외관을 물리 형상으로 만들었다. 폭 4.1m, 아치 높이·기단·케이블 위치는 공개 사진과 화면 비례에 맞춘 값이지 구조 계산이나 실측이 아니다. 조명의 현재 운영·점멸·미디어파사드 재생은 구현하지 않았다.
- [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)에서 확인되는 아래 콘크리트 노출면의 일부를 원래 지역 지형에 가볍게 드리웠다. 데이터의 원근 크롭 밖까지 설비를 복원하지 않았다. 보문호와 기존 제방·도로·주변 시설을 지우거나 물 흐름을 제어하지 않는다.
- 실제 GLB를 열어 8개 경로·6개 내부 중심점의 데크, 별도의 아치와 케이블, 두 투명 소재, 무텍스처(원본 사진 미배포)를 확인했다. Blender 원본은 넓은 조망과 난간 근경 두 대의 검수 카메라를 갖는다.

좌표와 태그 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 광역 지형 굴곡과 높이는 기존 시각화 기준이며 교량 토목·안전 자료가 아니다.

```sh
python scripts/prepare-bomun-mulneoul.py out/bomun.osm data/gyeongju-scene.json.gz data/bomun-mulneoul.odbl.json
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-bomun-mulneoul.py -- data/bomun-mulneoul.odbl.json out/mulneoul out/world-editable/gyeongju.glb
npx --no-install gltfpack -i out/mulneoul/bomun-mulneoul.raw.glb -o assets/bomun-mulneoul.glb -cc -kn -km -ke -noq
node --test tests/bomun-mulneoul.test.mts
```

Blender Python에서 Shapely 2.1이 필요하다. 참고 영상이나 사진 자체는 배포하지 않는다.
