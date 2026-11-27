# 월성 경주 석빙고 · 현존 공개 외관

월성의 보물 제66호 경주 석빙고에서 **남향 외부 석축, 보이는 문살과 이맛돌, 우측으로 낮아지는 석축과 잔디 봉토**만 만들었다. 외부에서 보이는 짧은 부분 뒤는 어두운 불투명 면으로 막혀 있다. 문짝 조작, 실내 공간·계단·동선, 없어져 버린 궁궐, 동쪽 성벽 전 구간, 출입 조건을 재현하지 않는다. 바깥 흙마당 조각은 기존 앱 지형에 맞춘 장식 레이어이지 실측 보행로가 아니다.

![현존 석빙고 닫힌 외부 입면의 Cycles 렌더](../../renders/wolseong-seokbinggo-frontage.jpg)

## 확인한 것 / 근사한 것

- [국가유산 디지털 서비스, 경주 석빙고](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1123700660000&ctptUid=13898859667359200139), [국가유산 지식이음](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=22047&menuIdx=567), [경주시 문화관광 외부 사진과 설명](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4730)는 월성 북쪽 성루에 위치한 석빙고의 등록 사실과 축조 이력을 확인하는 근거다. 실내 실측 원본을 불러오지 않았다.
- [2025년 공개 정면 사진](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE003488141)과 경주시의 공개 외관 사진에서 큰 사각 화강석 층, 대문 오른쪽에서 바깥으로 이어지는 낮은 석축, 비대칭 봉토, 나무 창살의 외부 모습과 앞쪽 제목을 참고했다. 이맛돌의 사진상 앞쪽 제목만 모델링했으며 이동 기록의 별도 역사 비문을 복제하지 않는다. 사진을 텍스처로 포함하지 않는다.
- © [OpenStreetMap 기여자](https://www.openstreetmap.org/copyright), [석빙고 문화유산 위치 4164260490](https://www.openstreetmap.org/node/4164260490) (35.8330832, 129.2238452) 및 [월성지구 42437237](https://www.openstreetmap.org/way/42437237). 문화유산 핀은 전면 왼쪽 부근이어서 문 중앙 좌표로 쓰지 않았다. [Esri 공개 World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 19단계의 외부 윤곽을 비교해 모델 중심을 약 9.3m 동쪽, 약 2.4m 남쪽으로 두고 8.6° 정도 회전했다. 이는 화면상 추정 위치이지 실측이 아니다.
- **2.04×1.74m** 문 주위 프레임과 약 **29m** 봉토 길이는 모델 치수이며 현장 실측값이 아니다. 포장과 울타리 조각도 사진을 바탕으로 단순화했다. 날짜가 다른 사진의 목재나 색 모습이 달라 현재 현장 상태·운영·출입을 의미하지 않는다.

## 파일 / 접합

- [편집 원본의 월성 석빙고 장면](../../../models/gyeongju-night-facilities-07.blend), 월드 좌표 [GLB](../../../assets/wolseong-seokbinggo-exterior-city.glb), 정면 및 봉토의 실제 Blender Cycles 렌더. 로컬 미터 원본에는 별도 렌더 수관·조명·주변 배경이 있고 배포에는 없다.
- 월드 좌표 1단위=1km; GLTF x=동, y=높이, −z=북. 정확한 모델 앵커는 [좌표 JSON](../../../data/wolseong-seokbinggo-placement.json). 모델의 지면 높이는 앱의 지역 DSM 렌더 값으로, 물리적인 현장 표고가 아니다.
- 지역 `gyeongju.glb`의 배포된 DSM을 추출해 잔디 봉토 기슭의 작은 접점과 짧은 전면 흙마당을 기존 표면에 맞췄다. **기존 월성 지형, 조경, 길 또는 프록시에 적용할 절개 창이나 마스크가 없다.** 이 위치는 도시 상세 지형의 기존 동쪽 범위 밖에 있다.
- 재현: `node scripts/extract-wolseong-dsm.ts assets/gyeongju.glb packed-terrain.json`, `blender -b --python-exit-code 1 --python scripts/build-wolseong-seokbinggo.py -- packed-terrain.json out`, `npx --no-install gltfpack -i out/wolseong-seokbinggo-exterior-city-raw.glb -o out/wolseong-seokbinggo-exterior-city.glb -cc -kn -ke -noq`. `SEOK_FONT`로 같은 CJK 글꼴의 로컬 경로를 지정할 수 있다. 로컬 Noto CJK 글꼴을 사용해 바깥 제목 글자 윤곽을 메시로 변환한다.
- 검증: 묘사한 봉토 표면, 기존 DSM 위의 흙마당 덮개 단차와 전면 차폐 단면을 Blender 및 배포 GLB 재로딩으로 검사한다. 레이 검사는 화면 모델이 막혀 있는지 확인하는 테스트이고 현장 출입 기준이 아니다.

![뒤쪽 잔디 봉토와 낮은 석축의 Cycles 렌더](../../renders/wolseong-seokbinggo-mound.jpg)
