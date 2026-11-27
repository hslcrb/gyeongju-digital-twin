# 황리단길 료미: 남쪽 공개 한옥 정면

경주시가 **료미 외관**으로 공개한 포석로 1058-1의 한옥 남향 정면 한 채를 만든다. 사진에서 보이는 어두운 목재 기둥, 네 칸의 짝 창살과 왼쪽 유리칸, 밝은 서까래 끝과 회색 기와를 기준으로 삼았다. 같은 이름으로 보이는 외곽 대문 사진은 이 정면과 다른 구조이므로 두 장면을 합치지 않았다.

## 참고한 자료와 범위

- [경주문화관광 료미 공식 페이지](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7278&listType=list&mnu_uid=4829&pageNo=13&sortKwd=&srchKwd=)의 주소 및 [경주시 공개 외관 사진](https://www.gyeongju.go.kr/upload/content/thumb/20240102/E3EEF5D4AD4048C8B17C30F04CB20F5E.jpg), [상상황리단길 소개](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=584&bbsId=6)로 대상이 맞는지 확인했다. 별도로 공개된 관광공사 자료의 대문 사진은 범위를 구분할 때만 썼다.
- [OSM 료미 장소점](https://www.openstreetmap.org/node/6788063585), [OSM 실제 한옥 윤곽](https://www.openstreetmap.org/way/1481128754), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)를 함께 봤다. 장소점과 경주시 안내점은 같은 필지 안에서 조금 다르고 경주시 좌표가 긴 한옥 윤곽 안에 있다. 사진에서 보이는 긴 용마루와 한옥의 남쪽 윤곽을 대응시켰다. [OSM 저작자](https://www.openstreetmap.org/copyright).
- 기둥과 들보, 유리칸의 목재 섀시, 겹 기와의 단부와 둥근 윗열, 용마루 주름과 끝의 작은 들림을 메시에 만들었다. 베이지 톤은 화강석 기단과 나뭇결 끝 단면에만 절제했다. 지붕 위 정면 경사면만 있고 기존 호스트 후면 지붕은 그대로 남긴다.
- 박석 길, 앞마당 전체, 대문, 다른 점포, 사람, 메뉴·영업 정보, 가구·실내는 포함하지 않았다. 공식 외관 사진에서 정면 건물에 고정된 대형 상호가 확인되지 않아, 대문의 글자를 건물로 옮기거나 새 현판을 달지 않았다. 유리는 어두운 불투명 표면으로 작업했다.
- OSM 외곽으로 본 정면 폭 약 14.75m. 처마 약 3.11m, 용마루 본체 약 5.24m, 기와 면 형상·목재 색·창살 밀도는 사진 비례 기반 모델 추정치다. 사진이나 업체 그래픽을 재사용하지 않았다.

## 좌표·지표·보존

- 모델 루트 원점 기준 동 `-113.9m`, 북 `402.515m`. 위치 표시용 WGS84 `129.20973599501372, 35.83561724390144`, 월드 포인트 동 `-113.9498475119m`, 북 `402.2191702761m`. Three.js는 km를 쓰고 북쪽이 `-Z`다.
- 실제 도시 DSM 시각 Y `79.2548828125m`, 기존 지도 고도 입력 `39.62744140625`. 포커스 `ryomi-hanok-front` 및 루트 `ryomi-hanok-front-focus`, Three 방향 `[-.16615837,.16,.98609908]`. 얕은 화강석 앞 기단은 동일 지표 샘플에 붙여 놓았다.
- 기존 도시 한옥 벽과 지붕에 마스크를 추가하지 않는다. 월드 GLB의 정면 목조 살은 기존 벽보다 앞에 두고, 새 정면 기와는 기존 도시의 같은 방향 추정 지붕보다 위쪽에 얇게 놓았다. 기존 후면 지붕·측면·인접 건축과 도로·보도·수관을 가리지 않는다. 타일·기단을 별도의 비행 지면 계층으로 등록하지 않는다.
- 기존 황리단길 9개 묶음, 황남빵 본점, 황남샌드 GLB 각각과 겹침을 비교했다. 필지와 각 명소의 씬 객체는 별개의 자산이며 기존 사용자 선택지를 대체하지 않는다.

## 검증 및 재현

실제 도시 패킹 GLB에서 원본 지붕과 새 지붕의 30개 표본 레이, 보존된 후면, 원래 벽과 새 정면의 순서, 기단과 실제 DSM의 접지, 현재 도로 및 기존 입면들과의 비중첩을 검사했다. 창살과 회색 기와는 사진 평면이 아니라 실제 Meshopt에서 디코드된 메시다. 실제 도시 지표를 샘플한 Cycles 그림 두 장을 제작했다. 프리뷰 배경 재질과 카메라는 제작 검토용이며 실제 관람 위치나 동선 안내가 아니다.

![료미 한옥 외관 정면](../../renders/ryomi-hanok-public-front.jpg)

![앞 기와와 목재 창살의 사선 뷰](../../renders/ryomi-hanok-roof-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-ryomi-hanok-front.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --out out/native
gltfpack -i out/native/ryomi-hanok-front.glb -o assets/ryomi-hanok-front.glb -c -kn -km -ke -vpf -vp 20
cp out/native/ryomi-hanok-front-metrics.json data/ 
RYOMI_PROJECT_ASSETS=assets node --test tests/ryomi-hanok-front.test.mjs
blender -b out/native/ryomi-hanok-front.blend -t 5 --python-exit-code 1 --python scripts/render-ryomi-hanok-front.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/ryomi-hanok-front-metrics.json --out docs/renders
```
