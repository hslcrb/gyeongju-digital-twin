# 문무대왕릉 대왕암 · 보이는 암초와 쇄파

[경주문화관광 문무대왕릉](https://www.gyeongju.go.kr/tour/page.do?chaNo=3274&cmd=2&mnu_uid=4798)은 봉길리 앞바다 대왕암의 수면 위 노출부를 약 동서 35m, 남북 36m, 높이 5.3m로 설명한다. 사진 각도에 따라 여러 암괴가 겹쳐 보이므로 [시 매거진의 공개 사진](https://www.gyeongju.go.kr/webzine/GJstory/vol166/html/post/5081.html), [공개 항공영상 Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)와 [OSM 위치점 1503595843](https://www.openstreetmap.org/node/1503595843)을 대조했다. OSM 표시는 관광 위치점이지 암초 전수 외곽이나 꼭짓점 실측은 아니다. 사진과 항공영상은 저작 참고용이고 텍스처로 포함하지 않았다. © OpenStreetMap contributors / [ODbL](https://www.openstreetmap.org/copyright).

![Blender에서 다시 만든 대왕암과 깨진 포말](../../renders/munmu-daewangam.jpg)

- OSM 위치에서 확인한 암초의 상대 배치와 주 암괴 치수를 기준으로, 원형 구체나 편평한 표식 대신 균열·돌출부·오목한 단면을 가진 일곱 개 Blender 메시를 만들었다. 바위 사이의 네 방향 빈 물길을 실제 형상에 남겼다. 낱개 층리·위치·표고·수중 구조는 측량값이 아니며, 물밑 석판이나 유골 위치·수심을 재현하지 않았다.
- Blender 스틸의 포말은 바위 경계 가까이에 저작한 끊긴 작은 쇄파 면이다. 웹은 같은 암초 경계의 거리와 테두리 음영만 GLB 컬러로 내보내고, 기존 동해 파도 프로그램이 파군과 포말을 표시한다. 이 색은 깊이·조석·파고를 실측했다는 뜻이 아니다. 가장자리에서는 거리 색이 0으로 감쇠되어 기존 동해 수면이 남는다.
- 기존 동해·봉길리 지형과 전체 도로는 지우지 않았다. GLB 614,188B. Three GLTFLoader에서 암초 꼭대기·열린 물길·거리 마스크를 각각 확인했다.

```sh
blender -b --python-exit-code 1 -P scripts/build-munmu-daewangam.py -- data/munmu-daewangam-layout.json out/munmu
npx --no-install gltfpack -i out/munmu/munmu-daewangam.raw.glb -o assets/munmu-daewangam.glb -cc -kn -km -ke -vp 20 -vpf
node --test tests/munmu-daewangam.test.mts
```

생성에 Blender Python의 Shapely 2.1이 필요하다. 음영용 형상과 간격이 근사이므로 출입·보트 항로·문화유산 조사에 사용하지 않는다.
