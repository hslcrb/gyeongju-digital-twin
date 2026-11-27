# 개발기: 동부사적지 꽃단지와 공개 산책길

꽃단지에서 다른 장소로 이동할 필요 없이, 첨성대 동편의 곡선 야생화정원과 월성 해자 방향의 길가 봄꽃을 별도 보기로 제공한다. **5월~초여름 공개 사진을 참고한 계절 예시이며, 현재 날짜의 개화·정확한 식재 기록이 아니다.** 월성의 수로나 발굴 구역, 첨성대 구조, 계림, 대릉원은 변경하지 않았다.

![북쪽 정원 Cycles 렌더](../../renders/east-historic-garden-north.jpg)

[해자 방향 Cycles](../../renders/east-historic-garden-south.jpg) · [실제로 만든 꽃잎 확대](../../renders/east-historic-garden-petals.jpg) · [Blender 편집용 7회차 원본](../../../models/gyeongju-night-facilities-07.blend)

## 사용한 지리와 계절 자료

- [경주시 동부사적지대 지도](https://gyeongju.go.kr/design/tour2019/file/tourMap/01/tourMap3_front.pdf)와 [경주시 동부사적지 여행 기사](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=601&bbsId=6)를 대조했다. 기사는 첨성대 동편 야생화단지와 월성 해자 탐방로를 구분하고, 경주시 공개 사진은 화단 곁에 난 흙길과 낮은 돌 가장자리를 보여 준다. 많은 시설 가운데 경주시에 공개 안내된 꽃과 경관만 구현했다.
- [경주시 봄꽃 안내](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4711)에서 2023–24년 5월의 꽃양귀비와 금영화를 확인했다. 실제 재식재·품종·밀도는 다르며, 월성 방향에 배치한 적색·오렌지 띠는 설명용 봄 장면이다. 북쪽의 분홍·백색 소화형 초화는 사진에서 보이는 질감을 대표하며 표본만으로 종을 단정하지 않는다. 서편 사파니아 터널, 수국·장미 군락, 별개의 행사와 동궁과 월지 연꽃 단지는 이번 범위가 아니다.
- [OSM 정원 42437451](https://www.openstreetmap.org/way/42437451), [남쪽 시각 구획 382133887](https://www.openstreetmap.org/way/382133887)·[382133888](https://www.openstreetmap.org/way/382133888), 정원 보행선 [372158939](https://www.openstreetmap.org/way/372158939), 월성 방향 [372398306](https://www.openstreetmap.org/way/372398306) 등 길 조각 31개(중심선 합 약 1.44km)를 사용했다. OSM의 예전 작물 태그를 현재 식재로 해석하지 않았다. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) 레벨 18에서 형상을 확인한 화단 안에 식재면을 근사한 후, 보행면/여유 폭을 빼서 30개 뒤틀린 폴리곤 조각, 약 7,118m²가 남았다. © OpenStreetMap 기여자, ODbL 1.0. 참조 사진·정사영상 픽셀을 배포하지 않는다.

## Blender와 웹 구현

도심 GLB 지표의 같은 삼각형을 레이캐스트해 꽃밭 표면과 가까운 산책로를 붙였다. 구획은 첨성대 외곽과 약 54.7m, 계림 경계와 약 75.0m, 대릉원 모델 공원과 약 309.6m 떨어져 있다. 기존 구조물·도시 메시·수역·DSM을 삭제하거나 클리핑하지 않았다. 낮은 자연석 가장자리는 공개 사진 양식의 근사다.

8개 원본 모델에 줄기, 접힌 잎, 기부 초본, 구부린 꽃잎, 꽃 가운데를 삼각면으로 구성했다. 전체 10,557포기는 종별 여러 모양과 비주기적 크기·방향을 가진다. 카메라 쪽을 항상 바라보는 평면 사진 텍스처나 구형 수관이 아니다. 멀리 쓰는 8개 간결한 모델도 줄기·잎·꽃잎 면을 Blender에서 별도로 만들었다. Native Blender에서 포기 배치와 공동 원본 메시를 편집할 수 있고, 웹 GLB에는 81개 45m 공간 묶음으로 10,554포기를 GPU 인스턴싱했다(3포기는 독립 오브젝트). 모든 꽃이 화면에 보인다고 가정한 인스턴스 삼각형 합계 약 143.6만 개로, 이 수치는 실제 화면 매 프레임에서 그리는 삼각형 수가 아니다. 실제 시점은 Three.js의 화면 밖 가지치기와 묶음마다 다른 56–89m 경계, 5m 전후 전환 여유를 적용한다. 먼 묶음은 완전히 같은 포기 행렬로 렌더하는 6~14삼각형짜리 실루엣으로 바뀐다. 650m 이후에는 포기 대신 같은 색상·경계를 유지하는 지표면과 길이 남는다. 원거리에서 가까워질 때 꽃을 다른 위치로 옮기거나 모든 묶음을 동시에 새로 붙이지 않는다. 각 버퍼의 원본/재디코딩 바이트 일치를 검사하는 Meshopt 압축으로 공간 묶음을 보존했다. 텍스처 없이 1,052,204B다.

최종 GLB의 모든 인스턴스 좌표가 식재면 안에 있는지, 81개 공간 묶음의 폭, 재질과 모든 정점, 기존 문화유산 간격, 페이지의 계절 주의 문구를 자동 검사했다. 3개 자동 검증이 통과했다. 로컬 Chromium 소프트웨어 WebGL에서 일반·390px 모바일과 해자 방향 바로가기를 검수했다. 북쪽 근거리에서 10개 상세·71개 실루엣, 남쪽에서 7개 상세·74개 실루엣이 활성화됐다. 같은 북쪽을 휠로 멀어졌을 때 상세 0개·실루엣 81개를 직접 확인했으며, 경주시 전역으로 복귀하면 각각 0개였다. 이 테스트에서는 실제 경주 지형, 도심 GLB, 첨성대, 꽃단지를 함께 요청하되 무관한 원거리 상세 레이어를 빼서 검수했다. 실제 배포·기기 FPS·현장 개화 관측이 아니다.

[실제 WebGL, 북쪽 근거리](../../renders/east-historic-garden-browser-desktop.jpg) · [같은 정원의 원거리](../../renders/east-historic-garden-browser-far.jpg) · [390px 화면](../../renders/east-historic-garden-browser-mobile.jpg) · [해자 방향](../../renders/east-historic-garden-browser-moat.jpg)

## 재현 명령

```sh
node scripts/extract-east-historic-terrain.ts /path/to/city-detail.glb raw/city-terrain-part.json
PYTHONPATH=/path/to/shapely python scripts/extract-east-historic-garden.py /path/to/site.osm data/gyerim-woodland.odbl.json data/daereungwon-exterior.json data/east-historic-garden.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-east-historic-garden.py -- data/east-historic-garden.odbl.json raw/city-terrain-part.json models --render
node scripts/pack-east-historic-keep-instances.mts models/east-historic-garden.raw.glb assets/east-historic-garden.glb
node --test tests/east-historic-garden.test.mjs
```

scripts/reference-ortho.py의 타일은 대조용 임시 파일이다.
