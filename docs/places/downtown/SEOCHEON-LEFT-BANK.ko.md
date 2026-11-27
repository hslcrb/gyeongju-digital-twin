# 서천 좌안 · 흥무공원 앞 공개 둔치 개발기

현재 웹은 [남쪽 159m를 실제로 연결한 후속 장면](SEOCHEON-SOUTH-CORRIDOR.ko.md)을 사용한다. 아래는 최초 작업의 기록이며 그 당시의 렌더와 범위를 보존한다.
흥무공원 앞 형산강의 한 공개 경관을 편집 가능한 Blender 메시로 만들었다. 강 표면, 항공에서 드러난 모래톱, 기존 지형과 접합하는 둔치 표면, 가을 억새·갈대형 식생과 수면 쪽으로 처진 수목을 구분했다. 서천 전체, 실제 수심·수위·홍수·수문/보 운영, 새 산책로나 현재 계절·식생을 재현하지 않았다. 모래톱도 참고 항공영상의 한 시점이다.

## 자료와 범위

- 경주시 [서천 억새 현장 사진](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=86616&parm_mnu_uid=1334&step=258), [좌안 둔치 관련 공개 자료](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=86547&parm_mnu_uid=1334&step=258), [2020년 현장 사진](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0002681815): 자연군락 형태 및 색을 참고. 사진은 배포 파일에 포함하지 않았다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [흥무공원 1334116510](https://www.openstreetmap.org/way/1334116510), [형산강 가시 수면 42432304](https://www.openstreetmap.org/way/42432304) 및 [수계 관계 18648119](https://www.openstreetmap.org/relation/18648119)에서 외곽을 발췌한 최소 데이터와 원본 SHA는 `data/seocheon-left-bank.odbl.json`. 건너편 공개 보행선은 교차 확인에만 쓰고 어떤 새 보행선도 생성하지 않았다.
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18로 노출 모래톱·군락 위치를 대조했다. 개별 나무의 품종, 위치와 수관의 세부는 실측치가 아니다. 지도 타일 자체는 포함하지 않는다.
- 프로젝트 로컬 x -1,305.345 ~ -940.784m, 북 y 1,401.683 ~ 1,587.733m. 좌안 둔치 16,853m², 가시 수면 폴리곤 약 29,707m², 노출 모래톱 5,821m², 자연군락 4구역 약 8,498m². 좌안 7.70m·우안 4.15m의 좁은 접합대 바깥 기존 지형을 수정하지 않는다. 양 끝 30m의 색과 높이 감쇠는 연속 지형을 부드럽게 이어 주는 시각적 전이이며, 상·하류의 물높이나 제방을 나타내지 않는다.

## 구현과 호환

- 원본 Copernicus DSM의 삼각형과 보간 정점색을 실제 지형에서 추출해서, 드러나는 둔치와 기존 패치 바깥이 접속하도록 편집했다. 원본 지역 GLB 자체는 수정하지 않았다. 56.48m는 해당 장면의 시각 배치값이고 물의 실제 측량 표고가 아니다. 유역·갈수·홍수 모델이 아니다.
- 새 GLB가 성공적으로 로드되었을 때만 기존 지역 지표의 적용 직사각형을 제외한다. 실패, 초기 로딩, 해당 세부 모델을 닫은 경우 기존 지역 지표를 유지한다. 월정교와 남천, 도로 모델, 기존 보행선을 수정하지 않았다. 자유비행이 이전 DSM을 잘못 따라 들어가지 않게 둔치·시각수면·모래톱 표면 3개를 지역 DSM보다 우선하는 작은 변경을 `flight-only.patch`로 분리했다.
- 갈대형 개체 1,912개와 버드나무형 수관 5개의 줄기·가지·잎·이삭은 메시이다. GPU 인스턴스 63개 묶음의 위치·회전·뿌리는 원근 LOD 간 동일하다. 근경/원경에 식재 면을 지우는 식으로 구현하지 않았으며 부드러운 기존 지면색이 함께 남는다. 가까운 카메라에서만 잎 단위 상세를 사용한다. 이미지 빌보드는 사용하지 않았다.
- 사용자가 고르는 곳: “경주 서천 · 흥무공원 앞 둔치”, “경주 서천 · 가을 억새 둔치”. 촬영 날짜나 현장 운영 안내는 아니다.

## 재현·검증

`extract-seocheon.py`(OSM·검증 범위) → `extract-seocheon-terrain.ts`(실제 지역 GLB) → `build-seocheon-left-bank.py`(Blender 장면·원시 GLB·Cycles) → `pack-seocheon.mts`(웹 GLB·Meshopt 및 인스턴스 LOD). 원본 Blender와 웹 GLB는 따로 보관한다.

`node --test tests/seocheon-left-bank.test.mts`는 실제 지역 GLB 및 새 GLB에서 수직으로 raycast해 경계에 새 겹침이 없는지 확인하며, 내부 수면과 모래톱의 투영 중복 및 63 짝의 일치도 확인한다. Chromium에서 실 사이트 코드에 모형을 통합해 데스크톱, 390px 화면, 근거리/원거리와 전역 복귀를 검증한다. 이 테스트 중 요청을 차단하는 경우를 제외하고 물과 식생은 실제 GLB에서 로드된다.

실검수 결과: 지역 직사각형 외곽 396점에서 새 모델의 침범 0, 바로 안쪽에서도 지면 누락 0. 원 DSM 대비 육지 293쌍 최대 0.001199m, 양 끝 전이부 103쌍 최대 0.055749m(장면의 수학적 대조값이지 지도 정확도가 아니다). 중앙 수면 749개 점과 노출 모래 231개 점을 포함한 내부 샘플에서 투영 중복 0. Chromium 실제 근경 15/48(near/far), 데스크톱과 390px 모델 로드, 전역 복귀 시 0/0, 390px에 GLB 요청을 고의로 실패시켰을 때 기존 지역 표시 유지. 사진형 증거 대신 직접 렌더링한 3개 Cycles 및 브라우저 캡처를 남긴다.

[Blender 전체 Cycles](../../renders/seocheon-cycles-overview.jpg) · [가을 식생 확대](../../renders/seocheon-reeds.jpg) · [실제 Chromium](../../renders/seocheon-browser-desktop.jpg) · [390px](../../renders/seocheon-browser-mobile.jpg) · [레이어 실패 시 기존 지형](../../renders/seocheon-browser-failed.jpg). 멀리서 전체 서천을 내려다보면 이 작은 모형의 끝이 보일 수 있다. 다룬 수면 좌우 밖은 아직 같은 정밀도로 이어서 모델링하지 않았다.

도시 편집용 Blender에서는 원거리 식생 배치와 원형을 빼지 않고 그림에서만 끈다. 실제 지역·도심·서천 세 레이어를 합친 편집본을 재개봉해, 같은 뿌리의 먼거리 객체 1,917개와 원형 4개가 두 겹으로 렌더되지 않음을 확인했다.
