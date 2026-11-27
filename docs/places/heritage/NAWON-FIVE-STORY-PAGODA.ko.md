# 경주 나원리 오층석탑: 현재 보이는 외형

현곡면의 국보 나원리 오층석탑, 일명 나원백탑만 만들었다. 감은사지·고선사지 삼층석탑이나 장항리 오층석탑과는 별개다. 현존하는 두 단의 기단, 5층 탑신·옥개석, 꼭대기에 남은 낮은 노반 석재와 짧은 흔적을 따로 편집할 수 있다. 기단 면마다 하층에 세 개, 상층에 두 개의 중간 기둥 모양을 넣었다. 옥개석 아래는 모두 다섯 단의 받침을 두고 귀퉁이를 살짝 들었다. 1층 몸돌은 상층보다 높고 위로 갈수록 폭·층 높이가 줄어드는 비례를 따라 만들었다. 화강석 밝기와 풍화는 재질과 정점 색으로 표현했다. 내부, 없어진 상륜, 옛 절, 매장 구조와 동선은 구현하지 않았다.

## 근거와 한계

- [국가유산청 디지털 서비스](https://digital.khs.go.kr/heri/heriDetail.do?ctptUid=13898859666068200034), [국가유산포털](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1113700390000), [국립문화유산연구원 지식이음](https://portal.nrich.go.kr/kor/stoneUserView.do?menuIdx=738&stone_idx=10): 순백 화강암, 두 기단과 다섯 몸돌, 층급받침 수와 옥개석 귀퉁이·노반의 근거. 연구원 공개 정면 사진에서 세로 비례를 육안으로 대조했다. [한국학중앙연구원 자료](https://encykorea.aks.ac.kr/Article/E0041006)에서 보이는 석재의 구분도 참고했다.
- 디지털 서비스 크기 표의 높이 10000과 세로 5500을 각각 약 10m와 5.5m로 읽어 설계 기준으로 삼았다. [국립문화유산연구원 보존관리 공개 페이지](https://portal.nrich.go.kr/kor/stoneUserView.do?menuIdx=738&stone_idx=10)의 13.4m 및 [국립국어원 용어 자료](https://kli.korean.go.kr/term/trgtWord/indexTrgtWord.do?trgtWordNo=2085861)의 8.8m와는 값이 다르다. 수치 차이의 이유는 확인되지 않았으므로 현장 실측치로 단정하지 않는다. 상세 층별 치수, 방향, 재료 색은 자료에서 추정한 작업값이다.
- [OSM node 10690523546](https://www.openstreetmap.org/node/10690523546)은 명칭 확인에 사용했다. 모델 중심은 약 6.9m 떨어진 [국가유산청 Open API 출처 표기 위치](https://www.treasuremap.co.kr/treasures/NK-0039/n-39) 위도 35.893608, 경도 129.212255를 사용했다. [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18의 밝은 기단 흔적과 일치하는지 확인했다. 영상 오차·각도·시기 차이는 있을 수 있다. © OpenStreetMap contributors. 원본 사진과 항공영상은 모델·저장소에 포함하지 않았다.

## 지형, 편집, 테스트

- 프로젝트 원점 기준 동쪽 113.1380m, 북쪽 6850.4970m. 지역 DSM의 시각 고도 157.8191m이며 2배 시각 지형 배율을 사용하는 Places 고도값은 78.9095m다. 현장 표고가 아니다.
- 지역 DSM은 기단 아래에 비스듬한 경사를 만든다. `Nawon_DSM_PhysicalInset` 보정 메시로 사진에서 보이는 작은 마당을 근사해 기단 아래 경사를 줄이고, 네 변에서 기존 DSM 높이로 이어진다. 이 GLB가 로드됐을 때만 지역 지형의 `terrainCutKm` 범위를 가려 두 지형이 겹치지 않게 한다. 비행 지면 확인에는 보정 메시를 우선한다. 마을·도로·산림 지형을 새로 만들지 않았다.
- 장소 키 `nawon-five-story-pagoda`, 초점 `nawon-five-story-pagoda-focus`, 브라우저 자산 `assets/nawon-five-story-pagoda.glb`, 편집 원본 `out/native/nawon-five-story-pagoda.blend`. 두 렌더에는 프로젝트 DSM을 검증 배경으로 사용했으나 GLB에는 가까운 마당만 들어간다.
- `node --test tests/nawon-five-story-pagoda.test.mts`: Three.js/Meshopt 로딩, 두 기단, 5층 옥개석과 너비 변화, 남은 노반, 배포 DSM 접지 4변 및 기단 표본 4곳을 검증한다. 별도 폴더에서는 `NAWON_PROJECT_TERRAIN`에 배포용 `gyeongju.glb`를 지정한다.

| 석탑 정면 측각 | 산자락과 가까운 지면 |
|---|---|
| ![나원리 오층석탑 현재 외형 작업 렌더](../../renders/nawon-five-story-pagoda-face.jpg) | ![나원리 오층석탑 지면 작업 렌더](../../renders/nawon-five-story-pagoda-slope.jpg) |
