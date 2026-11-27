# 경주 김유신묘: 봉분·십이지신상 호석 외관

경주 충효동 송화산 자락에 **현재 보이는 김유신묘의 봉분 하나**를 모델링했다. 둥근 잔디 봉분 아래로 면석과 탱석이 놓이고, 외면의 얕은 십이지상, 박석, 두 줄 돌난간이 서로 다른 깊이로 보이도록 했다. 기존 태종무열왕릉이나 배동 삼릉 모델을 이동하거나 복제한 것이 아니다. 묘비·상석·다른 시설·옛 모습은 추가하지 않았고, 내부·매장 구조·지하·접근 동선은 파일에 없다.

## 출처와 재현 범위

| 항목 | 확인한 자료 | 적용 |
|---|---|---|
| 지정 명칭·원형 봉분·외부 석물 | [국가유산청 지정 정보](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700210000&pageNo=1_1_1_0), [국가유산 디지털 서비스](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333700210000&ctptUid=13898859673697200668), [경주시 문화관광](https://www.gyeongju.go.kr/tour/page.do?chaNo=3239&cmd=2&mnu_uid=4798) | 공개 사진과 설명에서 잔디 둔덕, 조각 유무가 반복되는 호석, 별도의 돌난간을 확인했다. |
| 치수와 석재 반복 | [국립문화유산연구원 한국고고학 전문사전](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=4920&menuIdx=797) | 이 자료는 지름 15.80m, 높이 5.32m, 면석·탱석 각 24개, 난간 기둥 38개를 제시한다. 모델은 이 자료의 수치를 채택했다. [한국관광공사 영문 안내](https://english.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=92241)의 경계 기둥 수치는 달라, 현장 전체 기둥을 직접 세었다고 주장하지 않는다. |
| 외곽과 근접 기복 | [지역N문화 사진·설명](https://ncms.nculture.org/stonecraft/story/5041), [국가유산진흥원 공개 사진](https://kh.or.kr/brd/board/741/L/menu/740?bbIdx=111408&brdType=R&searchField=&searchText=&thisPage=1) | 공개 사진의 수평단, 두 줄 난간, 근접 용상의 오른쪽 동물 머리와 옷주름·막대형 소지물·얕은 돌 조각을 참고했다. 원본 이미지와 탁본·스캔은 포함하지 않았다. |
| 위치 | [OpenStreetMap 봉분 노드](https://www.openstreetmap.org/node/4706090139), [OSM 묘역 영역](https://www.openstreetmap.org/way/525069070), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | 노드와 항공 사진의 원형 물체 중심을 교차 확인했다. 묘역 폴리곤은 대략적인 경계 검토에만 사용했다. 사진은 검토용으로만 썼다. [OSM 저작자](https://www.openstreetmap.org/copyright). |

국가유산청과 경주시는 약 **30m**, 국립문화유산연구원은 **15.80m**라고 기재한다. 서로 다른 수치가 어떤 기준의 직경인지 출처가 직접 설명하지 않는다. 30m를 봉분 메시에 강제하지 않고 사진에서 구분되는 둥근 잔디 본체와 돌난간을 분리했다. 잔디 밑단 지름은 약 15.8m, 호석 최대 반경은 약 8.41m, 난간 중심 반경은 9.69m다. 잔디 곡률, 호석과 난간의 개별 단면, 돌색, 열두 동물 머리와 옷주름은 근사다. 용상 외 개별 조각의 실제 훼손이나 방향 오차까지 대조하지는 않았다. 십이지 배치는 공개 설명과 통상적인 방위 순서를 따른 모델이며, 12개 현장 석재를 개별 측량한 결과는 아니다.

## 위치와 접지

- WGS84 앵커 `129.1909762 E, 35.8457494 N`. 기존 프로젝트 기준 원점 `(129.211, 35.832)`에서 동 `-1805.1423699589m`, 북 `1528.8635244069m`. Three.js 씬 단위는 km이며 북쪽은 `-Z`.
- 실제 패킹 지형을 쏘면 중앙 광역 지표 `Y=134.008544921875m`. 지도 기존 2배 수직 배율과 맞추는 장소 고도는 `67.0042724609375`. 새 봉분과 석물은 그 지표 위에 실제 미터 단위로 만들었다.
- 공개 사진과 달리 광역 DSM은 돌난간 양쪽을 수 m 내려가는 형상으로 표현해 호석을 그대로 놓으면 가린다. `Yusin_DSM_PhysicalInset`은 봉분 바로 아래 **22.70m 정사각형**만 대체한다. 중앙 지표를 평탄화하고 가장자리는 기존 지표 높이로 이어진다. 실제 그리드 경계 16점을 비교했다.
- 지표 교체 영역 `[-1.8164923699588973,-1.5402135244068995,-1.7937923699588973,-1.5175135244068998]`. GLB 로딩 성공 후 `gyeongju.glb`의 DSM 메시에서만 교체하고, 로드 실패 시 원래 지표를 보존한다. OSM 묘역 내부이며 인접 지도상의 길 중심선과도 교차하지 않는다. 도로·수관·숲과 시가지 모델은 가리지 않는다.
- 런타임 식생에 새 예외를 추가하지 않았다. 중앙 24m ESA 셀은 수관 미분류이며 가장 가까운 프로시저럴 나무 표본의 줄기는 약 10.74m 바깥이다. 이는 실제 개별 나무 관측 좌표가 아니다. 프리뷰 렌더에만 동일 ESA 수관 분포를 참고한 숲 실루엣을 배치했고, 월드 GLB에는 주변 나무가 포함되지 않는다.
- 포커스 `kim-yusin-tomb`, GLB 루트 `kim-yusin-tomb-focus`, 카메라 방향 Three `[.366,.11,.931]` 권장. 비행 지면 입력은 `Yusin_DSM_PhysicalInset` 우선순위 2, `Yusin_GrassMound_Exterior` 우선순위 5를 사용한다. 석물은 비행 지면 입력에 넣지 않는다.

## 검증

Meshopt 패킹 후 Three.js에서 앵커·높이와 돌난간 기둥·레일을 확인했다. 조각 12개 각각의 외부 레이, 모델 30° 간격과 얕은 표면 굴곡까지 검사했다. 실제 프로젝트 패킹 DSM을 대상으로 교체 윤곽 16점의 접지 오차가 4cm 미만이고 상부 충돌 프록시가 없음을 확인했다. 분리된 빌드 디렉터리에서 다시 생성한 비압축 GLB와 메트릭 JSON도 바이트 단위로 일치했다. 두 컷은 같은 편집용 Blender 원본을 Cycles로 렌더링했다. 첫 번째는 봉분·난간, 두 번째는 용상 호석 외면이다. 근접 컷은 재현 수준을 확인하는 모델 뷰이며 관람 위치 안내가 아니다.

![Blender Cycles로 렌더링한 봉분과 돌난간](../../renders/kim-yusin-tomb-precinct.jpg)

![Blender Cycles로 렌더링한 호석 외면의 얕은 용상](../../renders/kim-yusin-tomb-hoseok.jpg)

재생성에는 프로젝트 지형 GLB의 디코딩본과 `scripts/road-ground.py`가 필요하다. 웹 검증에는 그대로 패킹된 지형을 사용한다.

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-kim-yusin-tomb-exterior.py -- --terrain "$DECODED_TERRAIN" --ground-script scripts/road-ground.py --out out/native
gltfpack -i out/native/kim-yusin-tomb-exterior.glb -o assets/kim-yusin-tomb-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/native/kim-yusin-tomb-exterior-metrics.json data/
YUSIN_PROJECT_TERRAIN=assets/gyeongju.glb node --test tests/kim-yusin-tomb-exterior.test.mjs
blender -b out/native/kim-yusin-tomb-exterior.blend -t 5 --python-exit-code 1 --python scripts/render-kim-yusin-tomb-exterior.py -- --metrics data/kim-yusin-tomb-exterior-metrics.json --terrain "$DECODED_TERRAIN" --ground-script scripts/road-ground.py --forest assets/gyeongju-forest.bin --out docs/renders
```

[16회차 Blender 편집 원본](../../../models/gyeongju-night-facilities-16.blend). 지면이 이어져도 잔디색이 사각형으로 다르면 이질적이다. 새 메시에는 같은 지역 GLB 삼각형의 실제 선형 RGB를 읽어 경계 약 2.45m에 점진적으로 섞었다. 16곳의 기존 높이와 실제 자산에서 안쪽 가장자리 색을 별개로 검사했다. 회귀 검사 최대 RGB 벡터 차는 약 0.189에서 0.0025로 줄었다. 봉분·호석과 기존 수목·도로를 수정하지 않는 경계색 개선이다.

![기존 바깥 지형과 이어진 외부 봉분, 실제 앱](../../renders/kim-yusin-tomb-browser.jpg)

색만 맞춘 직후에도 가파른 조각과 원 지형이 같은 빛을 다른 방향으로 받아 경계를 남겼다. 동일한 원본 삼각형으로부터 표면 방향도 점진적으로 섞었다. 최종 최대 방향 차이는 앞의 59.16°에서 1.04°로 줄었다. 최종 편집 파일에서 사용자 지정 표면 방향이 보존되는지 직접 열어 확인하고, Cycles와 웹을 한 번 더 찍었다.
