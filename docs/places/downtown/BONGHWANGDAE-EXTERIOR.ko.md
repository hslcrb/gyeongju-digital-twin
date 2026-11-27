# 개발기: 노동리 봉황대와 공개 광장

경주시 중심상가의 **봉황대(노동리고분군)**를 도심 기본 지형 위에 교체 레이어로 만들었다. 봉황로가 두 고분군 사이를 지나지만 봉황대는 도로 동편 노동리 고분군이다. [경주시 설명과 현장 사진](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4751)과 [국가유산 해설](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0000380000000&ccbaCpno=1333700380000&ccbaCtcd=37&ccbaKdcd=13)을 근거로 표기했다. 황남리 대릉원 16기 GLB에 들어 있지 않고, 그 경내 외곽과 약 140.6m 떨어져 있다.

## 현장 자료에서 모델로

- [OpenStreetMap 봉분 382249600](https://www.openstreetmap.org/way/382249600) (v5, 2026-11-08), [노동리고분군 42435533](https://www.openstreetmap.org/way/42435533), [동쪽 보행 광장 76822319](https://www.openstreetmap.org/way/76822319), 공개 연결산책로 76822321·76822322·76824329의 좌표를 사용했다. 멀리 있는 76822320 및 경외 주거·관광객 등은 넣지 않았다. 동북 외곽 다짐길 한 부분은 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 타일의 판독 선으로 따로 표시했다. © OpenStreetMap 기여자, ODbL 1.0. 사진·항공 타일은 대조만 했으며 결과물에 복제하지 않았다.
- 국가유산청은 높이 22m와 지름 82m, [국립문화유산연구원 지식이음](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=3695&menuIdx=567)은 21.1m와 동서 83.9m를 기록한다. 화면에서는 도시 지형에 맞도록 현재 OSM 외곽을 그대로 사용했다(동서 투영 폭 78.71m, 경계 면적 4,835.26m²). 도심 지형의 2배 표시 고도는 그대로 두고 봉분 높이 21.1m는 추가로 과장하지 않았다. 외부 표면 최댓값은 발치 표본 중앙값 대비 21.25m다. 평면 윤곽과 봉분 모양은 실측 정밀 복원이 아니다.
- 불규칙 외곽선의 모든 정점을 유지한 채 52단으로 비탈과 둥근 어깨를 만든 뒤, 지식이음 자료에 언급된 정상부 함몰을 약 0.66m 파라미터의 얕고 닫힌 지면으로 표현했다. 함몰 깊이 자체는 현장 실측 자료가 아니며, 봉분 경사를 오르는 길·석실·입구 등은 만들지 않았다.
- 경주시 [현장 야경과 안내](https://gyeongju.go.kr/tour/page.do?mnu_uid=4859)는 여러 아름드리 고목을 보여 준다. 항공 수관과 경주시 사진을 대조해 사면 여러 방향에서 보이는 4개의 대표 수형을 뿌리 위치 근사로 만들었다. 측정된 나무의 수나 수종·수령·실제 줄기 중심이라는 뜻은 아니며, 색은 검수용 계절 표현이다. 단순 구 형태 수관은 없고 각각 갈라지는 줄기, 뿌리, 잔가지와 접힌 잎의 실제 면을 편집할 수 있다.

## 지형 접합과 검증

도심 자산의 압축 메시를 실제 Three 디코더로 펼친 좌표에 레이캐스트했다. 기존 terrain/land의 같은 삼각망 위를 공개 잔디·다짐길·광장으로 덮고, 도시는 그대로 보존했다. 자산 활성화 시 city-detail.glb의 mapped-tomb-reliefearth 중 [-.07215,-1.07058,.00708,-.99149] 구간만 클리핑한다. 경계를 교차하는 다른 고분 face 없이 기존 봉황대 142개 face만 잘리는 것을 검증했다.

최적화 GLB는 메쉬 13개, 95,346 삼각형, 1,629,296 B이고 외부 텍스처가 없다. 통합 도심과 GLB 검증 3개, npm run build, 실제 Chromium 소프트웨어 WebGL의 데스크톱과 390px 모바일에서 지도 선택 및 프레임을 검수했다. 웹 검수는 지역 gyeongju와 도심 city-detail, 이 자산을 로드하고 무관한 상세 레이어만 검수 환경에서 생략했다. 실제 배포나 모바일 FPS 측정은 아니다. Blender Cycles 검수 화면은 편집 가능한 메시·지형에서 직접 생성했다.

## 재현

```sh
node scripts/extract-bonghwangdae-city-terrain.ts /path/to/city-detail.glb raw/city-terrain-part.json
PYTHONPATH=/path/to/shapely python scripts/extract-bonghwangdae.py /path/to/osm.xml /path/to/daereungwon-exterior.json data/bonghwangdae-exterior.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-bonghwangdae-exterior.py -- /path/to/repo data/bonghwangdae-exterior.odbl.json models --render
node_modules/.bin/gltfpack -i models/bonghwangdae-exterior.raw.glb -o assets/bonghwangdae-exterior.glb -kn -ke -cc
node --test tests/bonghwangdae-exterior.test.mts
```

항공 원본을 다시 대조하려면 scripts/reference-bonghwangdae-ortho.py로 타일을 로컬에만 읽는다. 추출·렌더 전용 임시 파일과 참조 사진은 웹 자산에 포함하지 않는다.

[편집용 Blender 묶음의 봉황대 장면](../../../models/gyeongju-night-facilities-05.blend)

![봉황대 동쪽 열린 광장과 고목 Blender 렌더](../../renders/bonghwangdae-plaza.jpg)
![닫힌 정상 함몰 표현과 고목 Blender 렌더](../../renders/bonghwangdae-crest.jpg)
