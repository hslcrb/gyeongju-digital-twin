# 경주 배동 삼릉 개발기 · 세 봉분과 남산 솔숲


![배동 삼릉과 인접 솔숲의 실제 Blender Cycles](../../renders/samneung-cycles-overview.jpg)

[솔숲 가까이](../../renders/samneung-pines.jpg) · [모바일 실제 화면](../../renders/samneung-browser-mobile.jpg) · [원거리](../../renders/samneung-browser-far.jpg) · [Blender 편집 원본](../../../models/gyeongju-night-facilities-12.blend).

경주 남산 서쪽의 현존 원형 봉분 세 기, 공식 정면 사진에서 보이는 낮은 화강석 상석 세 개, 인접 솔숲 일부를 편집 가능한 Blender 메시로 만들었다. 아달라왕·신덕왕·경명왕은 전승에 따른 이름이며 피장자 확정이 아니다. 인접 경애왕릉, 삼릉계 불상, 내부 고분·석실·발굴 흔적, 접근 운영 및 신규 길은 포함하지 않는다.

## 지리 및 출처

- [국가유산 디지털 서비스 · 배동 삼릉](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333702190000&ctptUid=13898859675637300837)의 국가지정 해설과 현존 정면·전경 사진. [경주문화관광 · 삼릉](https://www.gyeongju.go.kr/tour/page.do?chaNo=3300&cmd=2&mnu_uid=4798)과 [경주시 솔숲·계곡 사진](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=2551)에서 공개 지형의 형태와 숲의 인상을 비교했다.
- [한국관광공사](https://english.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=78399)가 소개한 서·중앙·동 봉분 지름/외부 높이 18/5.4m, 18/5.8m, 16/4.5m를 적용했다. 실세계 측량을 한 것은 아니어서 항공에서 읽은 중심과 둥글기·색의 정도는 시각적 근사다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [배동 삼릉 793392343](https://www.openstreetmap.org/way/793392343) 내부에 배치하고 [경애왕릉 793392344](https://www.openstreetmap.org/way/793392344)는 작업 경계에서 70m 이상 떨어져 제외했다. 삼릉으로 이어지는 기존 OSM 공개 보행선은 나무·봉분과 겹치지 않도록 확인에만 사용했다. 새 경로는 만들지 않았다.
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 (x225158–225160/y103121–103123)와 사진을 대조했다. 모델에 사진이나 타일을 넣지 않았다. 솔숲 모델 영역은 약 5,475m², 약 x -245~-97m, 북방향 y -3884~-3795m. 배동 삼릉의 숲 전체가 아니다.

## 메시와 표시

- 세 봉분의 바깥 고리는 기존 Copernicus DSM에 실제 레이를 쏴 바닥에 연결했다. 풀 표면을 완만하게 잇고 바닥을 닫았다. 제작 문서의 높이는 각 봉분의 현 장면 기단 대비 상대값, 지역 DSM의 높이 체계는 이전과 같다. 별도 지형 전체를 지우거나 이전의 유산 모델을 수정하지 않았다.
- 소나무형 줄기·굽은 가지·실제 입체 바늘잎을 가진 개체 54개, 원근 공간묶음 33개. 개별 나무의 수종과 위치·높이는 현장 조사값이 아니다. 원경 본체는 동일한 뿌리 행렬과 가지 중심에서 사라지지 않는 저비용 수관이며, 불투명 구/사진 빌보드로 나뭇잎을 대신하지 않았다.
- 삼릉 GLB가 성공적으로 들어간 경우에만 해당 작은 숲·잔디 공터 범위의 중복 ESA 레이어를 배제한다. 마스크에 구멍을 보존하며 영역 바깥의 숲을 유지한다. 실패하면 마스크를 적용하지 않는다. 대릉원·오릉·경애왕릉은 별개의 기존 데이터로 남긴다.
- 빠른 이동: “경주 배동 삼릉 · 외부 봉분”, “경주 배동 삼릉 · 솔숲”.

## 재현 및 검수

`extract-samneung.py`(지리 원천), `extract-samneung-terrain.ts`(실제 프로젝트 지역 GLB를 Meshopt까지 디코딩), `build-samneung-exterior.py`(원본 Blender·Cycles), `pack-samneung-keep-instances.mts`(웹 GLB). 파일 배치 데이터는 `data/samneung-exterior.odbl.json`.

`SAMNEUNG_REGIONAL_GLB=assets/gyeongju.glb node --test tests/samneung-exterior.test.mjs`로 실제 GLB 3개 봉분 외곽 126개 지면 광선과 폐합한 바닥, 식생 54개의 뿌리 매칭·접지, ESA 범위를 검증한다. 네이티브 Cycles는 전체·봉분·수관 세 컷. 브라우저는 실제 local release build의 데스크톱, 390px, 가까운 솔숲과 원거리 그리고 전역 복귀를 확인한다. 이 결과는 퍼블릭 Web 서버나 현장 접근 운영을 검증한 것은 아니다.

전역 ESA 개수는 실제 390px 성공/강제 차단에서 38,293으로 동일했다. 이 축척의 듬성한 전역 표본에는 마스크 내 중복이 없었고, 화면에서 마스크 단계만 성공 시 준비된 상태로 확인했다. ESA를 고치거나 과도한 제외 범위를 만들지 않았다. 산책로처럼 보이는 새 밝은 표면도 넣지 않고 원 지형을 보존했다.
