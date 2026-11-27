# 관성솔밭해변 · 바다를 바라보는 해송과 모래 경계

양남면 관성솔밭해변 북쪽의 해안에서 보이는 해송 수관 일부와 기존 모래사장의 육지 쪽 얇은 지면을 Blender 메시로 만들었다. 동해를 재작성한 작업이 아니며, 새 길·시설·캠핑 운영·출입 자격을 구현하지 않았다. 관성의 전체 솔숲이나 조사한 나무 개체 목록이 아니다.

## 공식·지도·항공 근거

- [경주문화관광 관성솔밭해변](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=264&mnu_uid=4715)의 공식 측면·해안 사진 및 현장 위치 정보, [경주시 관성솔밭해변 해송 테마길 게시물](https://search.gyeongju.go.kr/news/page.do?mnu_uid=1340&parm_bod_uid=133130&step=258)에서 해송과 모래·몽돌 경관을 확인했다. 공개된 옛 테마길 개통 게시물이 해당 모델에 만든 보행로나 현재 시설 접근을 의미하지 않는다. 인근 캠핑·사유 시설의 이용 안내는 본 결과와 별개다.
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [관성솔밭해변 568437409](https://www.openstreetmap.org/way/568437409), [기존 본토 해안선 1322778692](https://www.openstreetmap.org/way/1322778692), [인접 지도 도로 1515184239](https://www.openstreetmap.org/way/1515184239)와 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 (x225335–225337/y103242–103244)을 대조했다. 영상의 사구 뒤 교목 무리를 기준 삼고, 눈에 보이는 차도·진입선·지붕도 제외 마스크로 따로 발췌했다. 자료 사진/타일은 배포하지 않는다.
- 해당 참고 범위 x 21,749.66–21,843.10m, 북쪽 y -18,832.48~-18,725.43m(프로젝트 원점). 항공 수관 외곽 1,964.98m², 기존 내륙쪽 모래 범위 1,605.59m². 지도 해안선과 모래 메시 외곽 최소 11.72m, 수관 배치 후보 폴리곤 최소 34.40m. 실제 해변 폭·사구의 모양과 높이·바람을 측량한 것은 아니다.

## 모델 방법 및 보존

- 원래 지역 GLB의 Copernicus DSM 위에서 삼각형을 교차시켜 매우 얇은 마른 모래·자갈 표면을 만들었다. 경계 색은 원 DSM과 연결하고, 닿지 않는 원래 물/파도나 해안선은 삭제·재생성하지 않았다. 86개 작은 자갈은 개별 닫힌 셸이며, 모래 높이의 미세 차는 화면용이다. Blender의 같은 원 DSM 및 국소 동해 견본은 검수용이며 웹 GLB로 내보내지 않는다.
- 실제 분포를 참고한 해송형 월드 위치 35개, 근·원경 16쌍. 낮은 비대칭 수관, 굽은 줄기, 분리한 가지, 근경의 개별 굽은 바늘잎은 메시다. 원경은 같은 뿌리와 큰 가지 위치의 저비용 실루엣. 기존 대지면을 지우지 않는다. 잎 수량과 나무별 좌표·방향·높이는 실측이 아니다.
- 묶음 치수와 회전을 적용한 수관 투영이 새 제외 경계(차도·지붕·주차 등)에 침범하지 않도록 가장자리 수관을 줄이거나 생략했다. 원래 자산 `oryu-pine-strips-city.glb` / 감포자연 / 양남주상절리 전망대 / 대왕암에 영향을 주지 않는다. ESA 지역 마스크는 이 장소 GLB와 지역 수관 레이어 모두가 정상 준비한 경우에만 해당 좁은 외곽에 적용된다.

## 재현과 검수

`extract-gwanseong.py` → `extract-gwanseong-terrain.ts` → `build-gwanseong.py` → `pack-gwanseong.mts`. 공식 위치 메타와 최소 도형은 `data/gwanseong-canopy.odbl.json`; 장소 데이터와 LOD는 `src/gwanseong-*`. 산책로/공유 권한 및 다른 배포 설정에는 변경이 없다.

`GWANSEONG_REGIONAL_ASSETS=assets node --test tests/gwanseong-pine-edge.test.mjs`는 원 지역 지형·동해 두 실 GLB와 새 모래 메시의 레이 993쌍, 각 수관 뿌리 행렬과 차도/상가/가드 이격을 검증한다. 기존면 대비 모래 가장 높은 추가부 +0.05284m, 기존 물면과 수직 거리 최소 7.2183m, 샘플에서 지도 해안선과 수평 최소 11.904m, 최대 수관 반경을 대입해도 제외 경계의 모델 이격 최소 0.3487m. 모두 장면 정합성 검사로, 실제 안전거리·수위·사구의 측량값이 아니다. 실제 Cycles 두 컷과 Chromium 데스크톱·390px/근원경 및 강제 실패 검수를 별도로 남겼다.

Chromium 결과: 데스크톱과 390px의 해송+모래 뷰 4/12(near/far), 숲 세부 장소 15/1, 뿌리는 다른 좌표로 옮기지 않고 원경 0/16, 전역 복귀 0/0. 390px의 정상 로드는 ESA 마스크 준비, 새 GLB 차단은 원래 지역 레이어 유지. 이 좁은 위치의 전역 원경 표본 수는 두 경우 모두 38,293개라 기존 수목 일부가 실제로 사라졌다고 주장하지 않는다.

[15회차 Blender 편집 원본](../../../models/gyeongju-night-facilities-15.blend)

![현재 공개 해변과 숲 가장자리 중 검증한 범위, Blender Cycles](../../renders/gwanseong-cycles-overview.jpg)

[근거리 잎과 가지의 실제 웹 화면](../../renders/gwanseong-pines-browser.jpg) · [원거리 같은 수관 모델](../../renders/gwanseong-browser-far.jpg). 주변 지역 지형과 물결은 기존 상태를 사용한다.
