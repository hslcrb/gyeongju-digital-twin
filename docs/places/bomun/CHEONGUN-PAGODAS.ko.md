# 경주 천군동 동·서 삼층석탑: 공개 외관 메시

대상은 보물 **경주 천군동 동·서 삼층석탑**(천군동 550-2·550-3)의 현존 두 기다. 감은사지 동·서 삼층석탑과는 별도다. 절터 전역·사라진 건물·보행로·주변 시설·지하·석탑 내부는 복원하지 않았다. 사진에 함께 보이는 울타리, 안내판 및 주변 농경지는 GLB에 포함하지 않았다.

## 근거 및 지오리퍼런스

- [국가유산청 국가유산포털](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1123701680000&pageNo=1_1_1_1): 정식 명칭, 지번, 두 기의 공개 전경 및 이중기단 위 삼층 구조. [국가유산 디지털 서비스](https://digital.khs.go.kr/heri/heriDetail.do?ctptUid=13898859668190200209)의 [전경](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701680000&type=O&sn=1), [동탑 입면](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701680000&type=O&sn=2), [쌍탑과 서탑 잔존 꼭대기 비교](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701680000&type=O&sn=6)를 확인했다. [도 문화유산 자료](https://www.gb.go.kr/Main/open_contents/section/chis/page.do?cmd=2&id=000095&mnu_uid=15594)의 옥개석 5단, 우주 설명과도 맞췄다.
- 높이는 공개 현장 안내문을 재인용한 [현장 답사 기록](https://dapsa.kr/blog/?p=33929)의 서 7.7m·동 6.7m를 모델 기준으로 삼았다. 6.15m·6.18m 기단 폭, 탑신 세부 치수·휨·표면은 항공·사진 기반 근사다. 공식 3D 모델이나 사진 파일을 자산에 재배포하지 않았다.
- [OSM node 5450638273](https://www.openstreetmap.org/node/5450638273)은 단일 사적 위치 이름으로만 사용한다. 북향 [Esri World Imagery z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103091/225211)에서 서로 떨어진 밝은 기단 사각형을 확대해 판독했다. 어두운 지붕 그림자 및 주변 밝은 길은 제외했다. 서 (151.8,155.5; 35.83161205, 129.28105724), 동 (204.0,164.3; 35.83157377, 129.28133726)의 역투영 중심은 25.628m 떨어진다. 향은 항공에서 읽은 약 −11°이며 좌표·각도의 자릿수는 측량 정확도를 뜻하지 않는다.
- 배포 Git의 지역 DSM, assets/gyeongju.glb blob 936fec0a7e2bb40502693912f4f647e30812f7dd와 동일한 파일을 실제 Meshopt 디코드했다. 탑 네 모서리 DSM 삼각형을 각각 보간하고, 가장 높은 모서리 +22mm에서 날석을 시작한다. 지형차는 서 0.310m, 동 0.311m이다. 기단 기준의 표시 단위는 서 210.037m·동 210.221m이고 현장 표고가 아니다. 모델 기단 안에서만 높이차를 맞추는 돌색 수직 끝선을 두었다. 그 아래가 DSM보다 60mm 물리고, 독립 지면·평면·기단 외측의 추가 레이어는 없다.
- 경주타워·솔거에서 보수적인 좌표 박스 간 최소 하한이 676.48m와 687.77m, 화백컨벤션센터 879.04m, 중도타워 947.99m이다. 비교 대상에 투영 삼각형 중첩 없음, 도시 OSM 건물 후보 없음. 미러에 경주월드 전체 GLB가 없어 그 바이너리를 디코드했다고 하지 않는다. 대신 공원의 소스 경계 사각형과 실제 드라켄 런타임 3D 커브를 각각 그대로 대조했다(완충 포함 범위에서 최소 238.51m와 591.08m). 지역 DSM은 배포와 동일하지만 도시 GLB 디코드 검사는 로컬 미러에 한정한다. 기존 지면·도로·숲·공원 및 기능의 변경이나 마스크는 없다.

## 모델·빌드

- 탑마다 낮은 하층기단과 큰 상층기단, 면의 얕은 네 기둥 새김, 세 몸돌 모퉁이선과 처마 모서리 반전이 실제 메시다. 옥개석은 다섯 받침단을 직접 형상화했다. 서탑에만 사진에서 보이는 작은 상륜 잔존 부재가 있으며, 동탑은 세 번째 옥개석에서 끝난다. 둘 모두 미확인 장식이나 온전한 상륜을 추가하지 않았다.
- models/cheongun-pagodas.blend: 동·서의 22개 편집 가능 메시, 재료, Cycles 카메라와 자연광을 포함한다. 렌더용 주변 DSM은 별도 컬렉션이며 땅 재질은 항공 텍스처나 현장 지형 실측이 아니다.
- assets/cheongun-pagodas.glb: 도시 단위 world-space Meshopt, 112,144B, 10,038개 삼각형·7개 재료. 동일 삼각형으로 93 → 7 draw calls. 지면·조명·카메라·사진·외부 URI가 없다. Cycles의 절차적 돌 질감 대신 자체 팔레트만 glTF에 전달한다.
- 실제 Cycles 두 시점과 Chromium WebGL 화면은 docs/renders/cheongun-pagodas-{pair,west-detail,browser}.jpg. 두 탑을 함께 보는 ?place=cheongun-pagodas 딥링크에서 GLB 1회 요청·현재 선택·레이어 등록·런타임 오류 없음을 검증했다.

재현과 검수:

```sh
python scripts/derive-cheongun-pagodas.py /path/to/osm-bbox.xml data/cheongun-pagodas.json
node scripts/inspect-cheongun-context.ts assets data/cheongun-context.json
blender -b -t 10 --python-exit-code 1 --python scripts/build-cheongun-pagodas.py -- out/cheongun --render
python scripts/prepare-cheongun-places.py out/cheongun/grade.json src/cheongun-pagodas-place.json
node_modules/.bin/gltfpack -i out/cheongun/cheongun-pagodas.glb -o assets/cheongun-pagodas.glb -cc -vp 16 -vn 10 -km
node --test tests/cheongun-pagodas.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-cheongun-pagodas.ts
```

[17회차 Blender 편집 원본](../../../models/gyeongju-night-facilities-17.blend) · [같은 도시에서 연 실제 Chromium](../../renders/cheongun-pagodas-browser.jpg).
