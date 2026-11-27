# 화랑마을 · 화랑전시관 외관

경주시의 [시설 배치도](https://www.gyeongju.go.kr/hwarang/page.do?mnu_uid=2010) 가운데 **5번 화랑전시관**만 구현했다. [경주시 소개에 실린 외관 사진](https://www.gyeongju.go.kr/hwarang/page.do?mnu_uid=1946)과 [한국관광공사 공개 외관 사진](https://tong.visitkorea.or.kr/cms/resource/86/3501286_image2_1.jpg)에서 확인되는 특징을 재현했다. 출입문 너머의 공간, 전시실·공연장, 숙박동, 관람객, 주변 민가는 모델링하지 않았다. 문이 보인다고 실제 또는 가상 출입을 제공하는 것은 아니다.

## 무엇으로 위치와 크기를 맞췄나

- © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright). 화랑전시관 장소점 [8198918389](https://www.openstreetmap.org/node/8198918389), 화랑마을 구역 1167349086, 방문객 접근 구간 [971088526](https://www.openstreetmap.org/way/971088526)을 대조했다. OSM에 이 건물의 외곽 링은 없었다. Overture 2026-11-18 건물 레이어에서도 해당 작은 영역에 등록된 폴리곤을 찾지 못했다.
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) 확대 18 타일의 지리좌표를 사용해, OSM 표식 주변에 실제로 보이는 후면 직사각 부분, 곡면 동측의 지붕, 옥상 보행 패턴과 동쪽 포장광장 경계를 디지타이즈했다. 원본 영상과 사진은 내려받아 검수에만 사용했으며, 웹과 Blender에 넣지 않았다. 계산상의 지붕 투영 면적은 3,170.85m²다. 구조 실측 면적, 높이, 시설 도면이 아니다. 옥상 한옥과 외벽 높이·두께는 사진에 맞춘 시각 근사다.
- [Copernicus DEM GLO-30](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif)을 기존 경주 지형의 원점·높이 배율과 맞췄다. 30m 표고로 분해되지 않는 공개 광장은 사진의 평탄한 형태를 좁게 근사했다. 지형 교체 범위는 웹 좌표 **[-2.981,-3.248,-2.863,-3.143]**이고 바깥 테두리는 광역 DSM과 연결된다. 기존 시내 도로나 다른 시설을 숨기지 않는다.

## 직접 제작한 메시

원형 석벽을 한 평면이나 이미지로 덮지 않고, 입체 석재를 줄눈이 엇갈리도록 둘렀다. 상단 성가퀴, 외벽의 작은 어두운 개구부, 붉은 원기둥, 나무 보와 서까래, 곡면 기와 차양, 불투명 유리와 외부 표지, 옥상 정원 보행판과 두 정자 지붕을 각각 편집할 수 있게 나눴다. 개구부는 사진에 보이는 외부 표현이며 내부 공간을 제공하지 않는다. 처음 검수에서 한 카메라가 광역 지형 아래에 들어가 화면이 가려졌고, 같은 장면의 실제 공개 광장 고도를 검사해 카메라를 위로 바로잡았다.

## 재현과 확인

저장된 축소 자료의 픽셀 좌표·타일 원점·항공 영상 해시에서 원래 경계를 확인할 수 있다. 건물 외곽과 광장은 약도 삽화의 치수를 그대로 사용하지 않았다.

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.172,35.854,129.185,35.867' -o raw/hwarang.osm
curl -fL 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif' -o raw/copernicus-N35.tif
python scripts/reference-ortho.py
python scripts/prepare-hwarang-village.py raw/hwarang.osm raw/copernicus-N35.tif data/gyeongju-scene.json.gz raw/esri-18.jpg data/hwarang-village-layout.odbl.json
blender -b --python-exit-code 1 -P scripts/build-hwarang-village-hall.py -- data/hwarang-village-layout.odbl.json data/gyeongju-scene.json.gz out/hwarang --render
npx --no-install gltfpack -i out/hwarang/hwarang-village-hall-raw.glb -o assets/hwarang-village-hall.glb -cc -vpf -vp 22 -vn 12 -kn -km -ke
node --test tests/hwarang-village.test.mts
```

Shapely 2.1 및 Pillow를 사용한다. Blender의 Python에서 Shapely 패키지를 가져오는 위치는 BLENDER_VENDOR로 지정할 수 있다. Noto Sans CJK가 설치된 환경에서는 외부 글자를 읽어 별도 메시로 변환하며, 글꼴 파일을 전송하지 않는다. 실제 Meshopt GLB에서 정밀 지형 시작과 끝, 포장광장과 상부 덮개의 분리 및 별도 기둥·기와·석벽을 확인했다. Cycles로 입구, 지형과 건물의 관계, 기와 차양의 세 장면을 렌더했다.

[편집 원본의 화랑전시관 장면](../../../models/gyeongju-night-facilities-04.blend)

![전시관 공개 입구의 Blender Cycles 외관](../../renders/hwarang-hall-entrance.jpg)
![항공 지형과 전시관을 함께 본 Blender Cycles 외관](../../renders/hwarang-hall-context.jpg)
![기와 차양과 정면 기둥의 Blender Cycles 상세](../../renders/hwarang-hall-canopy.jpg)

[별도 모바일 Chromium 검사](../../renders/hwarang-browser-mobile.jpg)는 실제 웹 뷰어와 지역 DSM으로 화면을 비교했다. 캡처의 다른 배경 시설은 제한했으며 운영 기기 성능을 나타내지 않는다.
