# 경주 보문정: 공개 정자와 바로 인접한 연못

보문호 전체가 아니라, 신평동 보문정의 팔각 목조 정자와 정자에 바로 접한 주 연못 외관을 제작했다. 정자의 기단, 기둥, 난간, 공포 장식, 여덟 곡면 처마와 개별 기와열을 편집 가능한 Blender 메쉬로 나눴다. 봄의 벚꽃은 꽃잎 다섯 장, 단풍은 다엽 윤곽의 실제 면으로 제작했다. 12그루에 가지·줄기·잔가지를 별도 메쉬로 두고, Blender의 봄·가을 잎 컬렉션을 각각 표시할 수 있다. 웹 GLB는 봄 풍경을 사용한다. 벚꽃을 중심으로 단풍나무가 초록 잎을 표현하며 실제 접속일의 개화·단풍 정보를 뜻하지 않는다.

## 근거와 한계

- [경주시 문화관광: 보문정 소개·사계 사진](https://www.gyeongju.go.kr/tour/page.do?area_uid=27&cmd=2&code_uid=1011&listType=thumb&mnu_uid=4715&pageNo=1&sortKwd=&srchKwd=%EB%B3%B4%EB%AC%B8%EC%A0%95)에서 팔각 정자, 두 연못, 수양벚꽃, 단풍나무 및 눈/봄/가을/여름 사진을 확인했다. 같은 페이지의 관광 안내 핀은 WGS84 35.84096222°N, 129.28959634°E이다.
- 경주시 관광자원 영상이미지 [보문정 항공사진](https://www.gyeongju.go.kr/gyeongjuimage/page.do?mnu_uid=2440&con_uid=5367&cmd=2&pageNo=1)과 [보문정2 항공사진](https://www.gyeongju.go.kr/gyeongjuimage/page.do?mnu_uid=2440&con_uid=5368&cmd=2&pageNo=1), [Esri World Imagery, 18/103083/225217](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103083/225217)을 비교했다. 정자 지붕 영상 추정 중심은 35.84105567°N, 129.28941786°E로 관광핀과 약 19m 차이가 난다. 연못은 사진과 지도에서 확인되는 정자에 붙은 주 연못 한 곳만 해석했다. 착생 식물과 수관에 가린 물가에는 오차가 있다. 좌표 소수점은 재현을 위한 저장값이지 측량 정밀도를 의미하지 않는다. 원본 지도/항공/관광 사진은 배포하지 않으며 모델 표면에 사용하지 않았다.
- [OSM 현장 범위](https://www.openstreetmap.org/#map=19/35.84106/129.28942)에는 이 정자 및 주 연못의 폐합 외곽이 확인되지 않았다. 같은 이름의 [버스정류장 노드](https://www.openstreetmap.org/node/4166653389)는 정자 위치 소스가 아니다. 현장 실측, 각 나무의 실제 위치·정확한 치수·수령, 최신 항공 촬영일, 식재·정원 평면 등의 근거는 확보하지 못했다. 주 연못 외에 그 밖의 연못과 출입 정보, 가려진 보행로는 이 에셋에서 생략한다.
- 현재 전역 표시면은 250m 간격 DSM이고 높이 표시 2배라 주 연못 영역에 시각적인 불필요 경사가 생긴다. 선택한 모델이 성공적으로 마운트될 때에만 88×54m 연속 지표의 정확한 격자 경계로 연결하는 시각용 패치가 표시된다. 현장의 조경 지형이나 수심을 측량한 것은 아니다. 물 및 표시용 마스크에 충돌체를 넣거나 자유 비행의 기존 높이 규칙, 레일이나 도로를 바꾸지 않는다.
- 배경 둔덕과 경관 수형 묶음은 Blender 단독 렌더의 참고 연출, 웹 GLB에는 포함하지 않는다. 외부 수목·텍스처를 번들하지 않았다. 이 작업의 줄기, 가지, 잎, 꽃잎 메쉬는 생성 스크립트에서 원본으로 제작했다.

## 산출물과 검증

- [편집용 Blender 봄](../../../models/gyeongju-night-facilities-06.blend) · [가을을 포함한 전체 편집 보관본](../../../models/night06-full/README.md), [봄 Cycles](../../renders/bomun-pavilion-exterior-spring.jpg), [가을 Cycles](../../renders/bomun-pavilion-exterior-autumn.jpg), [실제 WebGL](../../renders/bomun-pavilion-exterior-browser.jpg).
- 기본 파일은 미터 단위 로컬 원점이다. `coordinate_origin_world_metres`에 기존 프로젝트 오프셋을 숫자로 남겼다. 통합 시 월드 좌표 GLB의 원점·스케일을 다시 적용하지 않는다.
- 웹 자산은 GLB의 메시옵트 압축과 16비트 위치/10비트 법선 저장을 사용하며, 삼각형 간략화를 하지 않았다. Viewer가 이미 사용하는 Meshopt 경로다.
- Vite의 신규 장소 키는 `bomun-pavilion`이다. `?place=bomun-pavilion`을 Chromium에서 열어 요청 및 마운트를 검사했다. 공개 배포 확인이 아니라 로컬 프로덕션 빌드 테스트다.

```sh
blender -b --python-exit-code 1 --python scripts/build-bomun-pavilion.py -- /tmp/bomun --render
npx --no-install gltfpack -i /tmp/bomun/bomun-pavilion-exterior.glb \
  -o assets/bomun-pavilion-exterior.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/bomun-pavilion-exterior.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=/tmp/bomun-web node tests/browser-bomun-pavilion-exterior.ts
```
