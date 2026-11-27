# 포석로 1083 경주십원빵: 노란 차양과 목재 현판

[이전 입면 대조](GYEONGJU-SIPWONPPANG-FRONTAGE-AUDIT.ko.md)에서는 사진의 글자만 별도 Blender 소품으로 만들고, 위치를 정하지 않았다. 이번에는 포석로 1083 **동쪽을 바라보는 작은 길가 점포**를 지붕·외벽·서비스 창·황색 차양·목재 현판까지 별도 편집 가능한 메시로 재구성했다. 이전 점포를 그대로 북쪽으로 옮기거나, 같은 이름인 포석로 1076-1 또는 포석로1050번길 12-3 사진을 가져오지 않았다.

## 주소, 방향과 어디까지 확인했는가

- [KBS 방송 안내](https://iaudience.kbs.co.kr/broadcast/10652)와 [사업장 명의 공개 모집 글](https://jobs.daangn.com/job-posts/%EC%8B%AD%EC%9B%90%EB%B9%B5-%EC%A0%95%EC%A7%81%EC%9B%90-%EC%95%8C%EB%B0%94-%EB%AA%A8%EC%A7%91-%ED%95%A9%EB%8B%88%EB%8B%A4-xa5zvnkykq7t)의 주소는 포석로 1083이다.
- [2026년 7월 22일 현장 사진](https://m.blog.naver.com/lovim_/224351088737)은 도로 건너에서 이 점포, 왼쪽의 어두운 다른 점포, 오른쪽의 좁은 골목과 바로 건너 벽을 한 화면에 보여준다. [2023년 같은 주소의 방문기](https://tikntok.tistory.com/1817)는 밝은 노란 간판을 쓰던 당시의 배치를 보여 주며, 현재 외관의 색과 글자는 2026년 사진을 따른다.
- [OSM 골목과 포석로](https://www.openstreetmap.org/way/1480372812) 및 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)를 함께 봤다. 지도 핀과 비슷한 위도지만 핀을 벽면 좌표로 사용하지 않았다. 길가의 밝고 가는 차양 후보와 골목 남쪽이라는 상대 위치를 대조하고, 웹 도로의 더 넓은 모델 위에 외벽·차양이 나오지 않게 위치를 서쪽으로 약 1–2m 보정했다. 이전 GLB에 십원빵으로 표시된 점포 원점은 새 모델 원점에서 남쪽 약 14.8m이다.
- 실제 정면의 미터 단위 치수와 지적 경계 내 위치는 확인되지 않았다. 새 모델은 관측된 방향·좌우 관계·형태를 일치시키고 시뮬레이션 도로를 보존한 **측량이 아닌 근사**다. 뒷벽·판넬·평지붕 깊이는 관측이 제한되어 표현을 단순화했다.

## 모델

사진의 작은 ‘경주’와 큰 ‘십원빵’을 분리된 흰 입체 메시로 만들고, 검은 채널과 일곱 가로 목판, 양끝 원형 장식, 돌출 표지대를 올렸다. 대각선으로 접힌 노란 차양에는 아래의 얇은 따뜻한 조명을 넣었다. 사진·화폐 원본 문양·상표 이미지·사람·광고 문구·지불 정보·점포 내부는 넣지 않았다. 원판은 무지 면과 평범한 숫자 ‘10’만 표시했다. 사진 위쪽의 광고판과 안내판은 무지 또는 줄 표현으로 대체했다.

- 편집용: [Blender 원본](../../../models/gyeongju-sipwonppang-frontage.blend)
- 웹: [Meshopt GLB](../../../assets/gyeongju-sipwonppang-frontage.glb)
- 배치: E -120.55m / N 651.05m / H 78.9m, 프로젝트 지면 원점. 회전 +85°, 본체 폭 4.82m·깊이 3.03m. 표지대를 포함한 높이는 약 5.4m의 재현 모델 치수이지 실물 치수가 아니다.
- 교차검사: GLB 전체 꼭짓점의 평면 외곽을 0.45m 확장하고 실제 폴백 도로 및 중앙 도로 타일 삼각형과 SAT로 검사했다. 폴백 31,752개 (근처 12개), 중앙 타일 105,814개 (근처 9개)에서 교차 0개. 시가지 기존 지면의 9개 레이 교차가 기단 안에 들어와 바닥 뜸이나 지면 수정이 없다. 검사는 원격 접근이나 개인 정보 없이 저장소 GLB 데이터만 읽는다.
- 렌더는 편집 원본 메시를 Blender Cycles로 찍은 중립 배경의 외관 안내 이미지다. 실제 거리 사진이 아니며, 배포 화면이나 시야 테스트와 구별한다.

![정면: 노란 차양과 입체 경주십원빵 글자](../../renders/gyeongju-sipwonppang-frontage-front.jpg)

![사선: 실제로 두께가 있는 차양, 목재 현판, 위쪽 돌출 표지와 측벽](../../renders/gyeongju-sipwonppang-frontage-oblique.jpg)

### 다시 생성

    blender -b --python scripts/build-gyeongju-sipwonppang-frontage.py -- --font /usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc --out out/sipwon
    node_modules/.bin/gltfpack -i out/sipwon/gyeongju-sipwonppang-frontage-raw.glb -o assets/gyeongju-sipwonppang-frontage.glb -c -kn -km -ke -vpf -vp 20
    blender -b out/sipwon/gyeongju-sipwonppang-frontage.blend --python scripts/render-gyeongju-sipwonppang-frontage.py -- --out docs/renders
    node --test tests/gyeongju-sipwonppang-frontage.test.mjs

지도 배치 참고: © OpenStreetMap contributors, ODbL. 참고 사진·항공 영상 원본은 저장소에 수록하지 않았다.

기존 도심과 상점 레이어를 불러온 로컬 실제 뷰어에서도 새 점포만 활성화되는 것을 Chromium [390px](../../renders/gyeongju-sipwonppang-web-390.jpg)·[1280px](../../renders/gyeongju-sipwonppang-web-1280.jpg)에서 확인했다. 동일한 지면과 두 점포 레이어를 검증하지 못하는 경우 원래 점포가 남는다.
