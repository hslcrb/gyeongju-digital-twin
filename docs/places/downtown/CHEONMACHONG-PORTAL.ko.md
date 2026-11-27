# 대릉원 천마총 · 현대 공개 입면

기존 대릉원 GLB에서 천마총은 봉분과 주변 산책로만 있었다. 이번 증분은 1973년 조사 당시의 모습이 아니라 관광객에게 보이는 **현대 전시관의 바깥 돌 입면**을 다룬다. 원래 천마총 봉분·산책로·다른 고분과 공원 자산은 그대로다.

- [한국관광공사 열린관광 천마총의 첫 번째 사진](https://access.visitkorea.or.kr/ms/detail.do?cotId=4d4046c2-28ea-4b82-b110-0ca59fd327a9)에서 평평한 석재 상부, 양쪽 외곽 기둥, 가운데 석주, 두 어두운 개구부, 天·馬·塚 세 판과 진회색 외부 바닥을 확인했다. 기존 [경주시 재개관 기록](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&pageNo=295&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=136831&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258)도 현대 입구 지붕 공사를 확인한다. 관광공사의 접근성 설명은 입구 경사로의 존재를 뒷받침한다.
- [Esri 공개항공영상 z19 타일](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206171/450320)에서 입면 양쪽 꼭짓점을 눈으로 읽었다. 약 5.31m 폭과 방향을 지도 좌표로 환산했다. 높이 2.67m는 첫 사진의 정면 비율 근사다. 해상도·촬영 시기·현장 치수 불확실성 때문에 실측 설계나 현재 운영 안내로 사용할 수 없다.
- Blender 메시로 돌 기둥, 보, 작은 음영 단차, 짧은 외부 문턱과 석재 바닥을 구성했다. 글자 셋은 글꼴 윤곽에서 메시로 바꿨다. 원본 사진은 텍스처나 결과물에 포함하지 않았다. 두 검은 개구부는 깊이 약 1.15m의 **불투명한 외부 음영판**으로 끝난다. 실내, 터널, 전시, 운영 동선, 바닥 화살표 또는 가설 안내 장비는 추정하지 않았다.
- 같은 DSM과 기존 봉분을 놓아 둔 채 입면만 껐다 켠 Cycles 전/후다. 오른쪽 기존 탐방로의 높이 표현은 원본 그대로다. 기존 높이의 도시 타일과 독립 자산을 합쳤으며, 공간 검증은 현재 렌더러 기준이다. 압축 GLB를 직접 읽어 좌·우 후퇴 음영판과 중앙 기둥을 분리하고, 입면 범위의 기존 탐방로 수직 표본에서 겹침 0을 확인했다. 밖으로 넓게 돌출하는 전면 테라스나 인접 탐방로 재시공은 하지 않았다.

![기존 봉분과 주변 탐방로](../../renders/cheonmachong-portal-before.jpg)

![동일 시선에서 입면을 추가한 Blender Cycles 검수](../../renders/cheonmachong-portal-after.jpg)

## 근화여중 운동장 조사

[경주시 재난안전 공개 목록](https://www.gyeongju.go.kr/rainfall/page.do?mnu_uid=2232)에서 승삼2길 55의 근화여중 운동장 존재를 확인했다. [공개 항공 타일](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103055/225172)에 본관 옆 흙색의 넓은 면이 보이지만, 촬영 시기·마감·운동장 전체의 정확한 위치와 현재 모델 앵커의 맞물림은 별도 검증이 필요하다. 이번 묶음에서는 근화여중 운동장 새 모델을 발행하지 않는다. 내부, 이용 경로, 보안, 학생 정보도 다루지 않는다.

## 재현

    python scripts/derive-cheonmachong-portal.py data/cheonmachong-portal.json
    node scripts/unpack-world-glbs.mts out/portal city-detail.glb daereungwon-exterior.glb
    blender -b --python-exit-code 1 -P scripts/build-cheonmachong-portal.py -- \
      data/cheonmachong-portal.json out/portal/city-detail.glb out/portal/daereungwon-exterior.glb out/portal \
      /usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc
    npx --no-install gltfpack -i out/portal/cheonmachong-portal-raw.glb \
      -o assets/cheonmachong-portal.glb -cc -vpf -vn 12 -kn -km -ke
    node --test tests/cheonmachong-portal.test.mts

### 웹에서만 겹쳐 보였던 이전 봉분

첫 브라우저 시도에서는 별도 Blender 렌더와 달리 도심의 옛 봉분 표시 메시가 돌기둥보다 약 0.8m 앞에 있어 정면을 가렸다. 로컬 카메라 중심선에서 세 실제 GLB를 레이로 비교해 발견했다. 새 입면과 검증된 대릉원 봉분이 **둘 다** 로드된 경우에 한해 처음에는 문 앞만 자르려 했지만 브라우저에서 네모난 단면이 보였다. 해시가 고정된 기존 도시 메시를 좌표로 용접해 52개 연결 성분을 비교했고, 이 근사 봉분 하나(약 53.6×53.5m)와 겹치는 주변 성분이 없음을 확인했다. 그 연결 성분의 경계만 가린다. 정식 봉분의 메시, 도시 지형, 다른 길과 고분은 유지한다. 새 레이어를 불러오지 못하면 예전 도시 표시가 그대로 남는다.
