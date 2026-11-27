# 경주 무열왕릉: 봉분과 공개 석물의 현재 외관

서악동에서 사진으로 확인되는 **무열왕릉 봉분 1기**, 주변에 부분적으로 보이는 둥글고 거친 자연석, 가까운 짧은 석재 포장, 북동쪽에 떨어져 있는 능비의 보이는 면과 비각 외관을 만들었다. 잔디 봉분이 중심이며 돌은 연속된 호석벽으로 만들지 않았다. 능비는 살아남은 거북 받침과 이수를 분리하고, 사라진 비신·글자·탁본을 넣지 않았다. 등갑 육각 장식과 이수 가장자리 모양은 형태를 설명하기 위한 간략한 독자 제작 메시다. 장소를 방문하는 동선, 옛 건물, 내부 또는 매장 구조, 인접 서악동 고분들은 모델링하지 않았다.

## 자료

- [국가유산청 경주 무열왕릉](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700200000&pageNo=1_1_2_0), [경주시 공개 사진과 설명](https://www.gyeongju.go.kr/tour/page.do?chaNo=3238&cmd=2&mnu_uid=4798), [한국학중앙연구원 공개 사진·문헌](https://encykorea.aks.ac.kr/Article/E0032815): 둥근 봉분, 드문 자연석, 높이 약 13m·둘레 약 112m 확인. 잔디 표면 굴곡과 돌의 위치·크기는 개별 실측이 아닌 시각적 근사다.
- [국가유산 디지털 서비스: 태종무열왕릉비](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1113700250000&ctptUid=13898859665971200026), [경상북도 능비 설명](https://www.gb.go.kr/Main/page.do?cmd=2&id=000012&mnu_uid=15593), [공개 현장 관람 사진](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0003134188): 본체는 거북에 이수가 얹힌 현재 외관, 받침돌 대략 3.80m×2.49m·높이 1.03m를 참고했다. 개별 조각이나 이수의 원본 명문은 모사하지 않았다. 비각은 돌을 보이는 상부 지붕·붉은 기둥·밖에서 읽히는 면만 표현했다.
- [OSM 유적지 면 477256798](https://www.openstreetmap.org/way/477256798)은 대상 범위를 확인하는 데 썼고 봉분 외곽으로 사용하지 않았다. [한국학중앙연구원 공개 좌표](https://dh.aks.ac.kr/~heritage/wiki/index.php/%EA%B2%BD%EC%A3%BC_%EB%AC%B4%EC%97%B4%EC%99%95%EB%A6%89)의 봉분점과 [공개 국가유산 API 표시](https://www.treasuremap.co.kr/treasures/NK-0025/n-25)의 비점을 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18의 원형 봉분/작은 지붕 위치와 대조했다. 옛 항공 사진에서 지붕과 수관이 겹치므로 축과 치수는 대략적인 추정이다. OSM 기여자에게 감사드리며 원본 이미지와 항공영상은 모델·저장소에 포함하지 않았다.

## 지형과 검증

- 장소 키 `muyeol-royal-tomb`; 초점 `muyeol-royal-tomb-focus`; WGS84 봉분 중심 (35.824965, 129.187725). 경주 원점에서 동쪽 −2098.2375m, 북쪽 −782.2563m. 지형 시각 높이 103.5410m, 2배 시각 고도 정책의 Places 값 51.7705m. 능비는 위도 35.825134, 경도 129.188548(동쪽 −2024.0442m, 북쪽 −763.4644m). 프로젝트 높이는 실측 표고가 아니다.
- 봉분 가장자리는 원래 지역 DSM을 따라가며 살짝 그 안으로 끝난다. 비각 바닥은 수평 석판에 따로 깊이를 준 가장자리 기단으로 지면과 연결했다. 기존 지역 지형이나 도로를 절단하지 않는다. 도시 브라우저 비행 모드에서는 `Muyeol_Royal_Mound_GrassExterior`를 주변 DSM보다 높은 탐색 우선순위로 인덱싱하면 봉분 잔디와 부딪히지 않는다. 기존 시가지·배동 삼릉 등 다른 시설 모델은 여기로 옮기지 않았다.
- Blender 작업 원본 [13회차 편집 원본의 봉분·비각 장면](../../../models/gyeongju-night-facilities-13.blend), 최적화 파일 `assets/muyeol-royal-tomb-exterior.glb`. `node --test tests/muyeol-royal-tomb-exterior.test.mts`에서 Three.js/Meshopt, 위치, 폭과 높이, 귀부 위치, 비문·비신 제외, 실제 배포용 regional DSM의 봉분부 10점과 비각 접합부 4점을 확인한다. 별도 폴더에서 `MUYEOL_PROJECT_TERRAIN` 변수를 해당 원본 GLB에 지정한다. 주변 산림·건물은 작업 렌더에 추가하지 않았다.

| 봉분 | 외부에서 보는 능비 |
|---|---|
| ![봉분 작업 렌더](../../renders/muyeol-royal-mound.jpg) | ![귀부와 이수 작업 렌더](../../renders/muyeol-stele-exterior.jpg) |

뷰어에서는 봉분 외부와 비각 외관을 별도 조망으로 제공한다. 봉분 표면은 비행 높이 계산에 포함하되 기존 지표를 절개하지 않는다. 낮은 비각 지붕이 생성 수관과 겹치지 않도록 상세 GLB가 올라왔을 때만 비각 위 약 10.7m 사각 구역을 제외한다. 주변 원래 숲은 유지한다.
