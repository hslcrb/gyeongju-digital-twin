# 경주 이견대 · 복원 이견정 외관과 공개 조망

감포읍 대본리 661에서 보이는 **1970년대 복원 이견정의 외관**을 만들었다. 신라 건물을 그대로 복원했다고 주장하지 않는다. 회색 팔작 기와지붕, 바깥으로 휜 끝 추녀, 기단, 붉은 기둥과 난간, 공개 현판을 저작했다. 누각 앞에서 열린 기둥 사이 멀리 문무대왕릉 대왕암 방향을 보는 고정 감상 시점도 제공한다. 별도 묘역인 대왕암과 감은사지, 바다와 교통 시설은 수정하지 않았다.

![공개 누각 외관, Blender Cycles](../../renders/igyeondae-pavilion-exterior.jpg)

## 근거 / 근사

- [국가유산포털 사적 경주 이견대](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333701590000&pageNo=1_1_1_1), [국가유산 디지털 서비스의 정면과 1978~79년 정비 이력](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333701590000&ctptUid=13898859674979300780), [경주시 문화관광의 외관 및 항공 사진 목록](https://www.gyeongju.go.kr/tour/page.do?chaNo=3275&cmd=2&mnu_uid=2517). 지붕과 열린 목재 기둥, 바깥 기단은 [한국관광공사 공개 외관 정면](https://tong.visitkorea.or.kr/cms/resource/73/2493173_image2_1.jpg)과 [측면](https://tong.visitkorea.or.kr/cms/resource/76/2493176_image2_1.jpg) 사진에서 교차 확인했다. 현판은 사진에서 확인한 오른쪽부터 利見亭을 문자 윤곽으로 옮겼으며 참고 사진은 텍스처나 배포 파일에 넣지 않았다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [실제 건물 폴리곤 1509828599](https://www.openstreetmap.org/way/1509828599)과 [전망 지점 1503595844](https://www.openstreetmap.org/node/1503595844)를 구분했다. [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 18단계에서 현존 팔작지붕의 위치를 대조했다. OSM 외곽의 13.76×9.39m는 모델 범위의 근사이고 실측 도면은 아니다. 처마의 레이어·돌재질·단청 무늬는 원본 사진에 바탕을 둔 단순화다.
- 개방형 누각 바깥에서 보이는 마루와 난간만 있으며, 새 보행 경로·지형 접근점·교통 시설이나 위험 안내를 제공하지 않는다. 가까운 다른 유적을 추가로 모델링하지 않았다. 뷰에 보이는 대왕암은 기존 앱 자산이며, 장면상의 거리와 각도는 프로젝트 화면 수치다. 바다 쪽 Cycles 대조 지형은 일부 개요 DSM이 덮던 물에서 OSM 해안선 22493499로 마스킹했으며, 이는 원본 렌더 배경에만 적용하고 앱에는 내보내지 않는다. 해안선·파도·포말·수심은 건드리지 않고 렌더 배경의 기존 바다는 정적인 대조 자료로만 사용했다.

## 접합과 검증

- 월드 1단위는 1km, x=동·y=높이·−z=북. 앵커 [24.6091693584, .0243985733, 9.7529137587], 모델 장축 방위 약 24.06°(OSM 외곽으로 추정한 장축 약 24.89°와 약 0.83° 차이). 기단은 앱에서 실제 배포된 gyeongju.glb Copernicus DSM에 높이를 맞추고 경사 방향에 따라 기단 노출량만 다르게 했다. 영상과 바깥 누각만 맞췄으며 해당 높이는 실제 지리 표고가 아니다.
- 기단 아래를 92개 샘플에서 약 0.178~0.219m 묻었고, 사업상 기단 주변 지형 마스크/절개는 없다. 외부에서 기둥 사이 열려 있는 9개 광선, 지붕 열두 위치의 높은 중앙과 낮은 처마, 기존 대왕암 방향까지의 장면 내 가림 및 감은사지/대왕암과 위치 겹침 없음도 확인했다.
- 월드 편집형 igyeondae-pavilion-exterior-city.blend와 최적화 igyeondae-pavilion-exterior-city.glb는 누각만 포함한다. 로컬 편집형 원본에는 실제 렌더의 지형·해상 대조와 조명/시점이 있으며 배포 모델에는 넣지 않았다. 위치는 igyeondae-pavilion-placement.json.
- 재현: 공개 OSM으로 derive.py를 실행하고 배포 기준 메시를 sample.mjs로 추출, Blender build.py로 렌더와 원본을 만든 뒤 gltfpack -cc -kn -ke -vpf -vn 12로 압축. Blender verify.py와 Three.js verify.mjs의 재로딩 로그를 제공한다.

![공개 누각에서 기둥 너머로 보는 기존 동해 배경, Blender Cycles](../../renders/igyeondae-pavilion-vista.jpg)

[12회차 Blender 원본](../../../models/gyeongju-night-facilities-12.blend). 도시 뷰어에는 외관과 대왕암 조망을 별도로 넣었다. 멀리 약 735m의 대왕암을 보더라도 가까운 기둥을 잘라내지 않도록 이 조망 카메라만 가까운 클립면을 0.22m로 설정한다. 기존 가까운 외관과 나머지 도시 카메라는 원래 범위를 유지한다. 원본에 사용할 지표 샘플은 `node scripts/sample-igyeondae-ground.ts`로 만든다.
