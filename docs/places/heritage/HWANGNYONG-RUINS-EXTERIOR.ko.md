# 경주 황룡사지: 잔디 위에 보이는 옛 터

현대의 황룡사 역사문화관과 분리해, 그 남동쪽 구황동에 보이는 목탑지와 중금당지 두 곳을 추가했다. 중심축 남쪽의 거의 정방형인 목탑터와 북쪽의 동서로 긴 중금당터를 구별했다. 낮은 둔덕과 닳은 잔디·흙의 경계는 이어진 하나의 지형 메시로 만들고, 지상에 보이는 회갈색 초석과 가장자리의 일부 돌은 분리된 메시로 만들었다. 주변 잔디는 터 가까운 세 구역만 구현했다. 없어진 구층목탑이나 금당을 다시 세우지 않았으며, 매장·발굴 구조, 공사 구간, 접근 경로는 표현하지 않았다.

- [국립문화유산연구원 국가유산 지식이음](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=11302&menuIdx=792): 두 자리의 남북 순서와 정방형 목탑지·동서로 긴 중금당지 확인.
- [국가유산청 국가유산포털](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700060000&pageNo=1_1_2_0), [국가유산 해설](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0000060000000&ccbaCpno=1333700060000&ccbaCtcd=37&ccbaKdcd=13), [한국관광공사 현장 사진](https://english.visitkorea.or.kr/svc/whereToGo/locIntrdn/rgnContentsView.do?menuSn=351&vcontsId=92378): 공개 외관에서 낮은 흙둔덕, 노출된 돌, 잔디가 어떻게 보이는지 참고했다.
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 약 0.48m/px 화면에서 두 터의 시각적인 윤곽을 손으로 읽었다. [OSM 유적 표기](https://www.openstreetmap.org/way/477218487)와 [문화관 건물](https://www.openstreetmap.org/way/1421035189)을 비교해 서로 다른 위치임을 확인했다. 유적지 OSM 경계는 터의 도면으로 사용하지 않았다. © OpenStreetMap contributors. 배포 자산에 원본 항공영상과 사진은 없다.
- 크기·높이·돌의 개수와 배치·표면 색은 근사다. 이는 정밀 측량, 실제 금당·목탑 복원, 법정 문화유산 경계, 출입 가능 여부를 나타내지 않는다.

## 좌표, 편집과 테스트

장소 키는 `hwangnyong-ruins`, 초점 노드는 `hwangnyong-ruins-focus`이다. 중심 WGS84 위도 35.83732011, 경도 129.23310578, 프로젝트 원점에서 동쪽 1992.83m·북쪽 591.57m, 시각 지면 고도 약 113.02m. 고도 배율 2를 적용하는 앱 Places 필드에는 `visualBaseM/2`를 쓰며, 프로젝트 렌더 고도는 실제 측량값이 아니다. 기존 역사문화관과 기본 DSM은 그대로 둔다.

편집 원본은 `out/native/hwangnyong-ruins-exterior.blend`, 최적화 뷰어 메시 파일은 `assets/hwangnyong-ruins-exterior.glb`에 있다. 렌더의 주변 지형은 기존 DSM을 다시 샘플한 검증 배경이고 GLB에 중복으로 넣지 않았다. `node --test tests/hwangnyong-ruins-exterior.test.mts`는 Meshopt 로더, 이름과 위치, 실제 배포용 지역 DSM의 중앙 및 가장자리 접지 여부를 확인한다.

| 두 유구의 배치 | 목탑지 노출석 |
|---|---|
| ![남쪽 목탑지와 북쪽 중금당지의 작업 렌더](../../renders/hwangnyong-ruins-layout.jpg) | ![목탑지 둔덕과 노출석의 작업 렌더](../../renders/hwangnyong-ruins-pagoda-stones.jpg) |
