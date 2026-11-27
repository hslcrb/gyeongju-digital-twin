# 근화여중 · 확인된 운동장 흙바닥 일부

[경주시 재난안전 공개 목록](https://www.gyeongju.go.kr/rainfall/page.do?mnu_uid=2232)은 승삼2길 55에 근화여자중학교 운동장이 있음을 확인해 준다. [Esri 공개 항공영상](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206111/450344)의 인접 타일을 같은 좌표계로 이어 북쪽에 보이는 갈색 운동장 바닥 안쪽을 읽었다. 노출 흙 표면과 맞는 색이지만 실측 재질·공사 시점은 알 수 없다. 픽셀 위치와 지도 투영은 데이터에 기록했다. 원본 항공영상이나 학교 운영 데이터는 배포하지 않는다.

기존 본관은 공개 정면의 공유 부지 앵커를 따르며 실제 방위와 치수는 근사다. 항공영상에 보이는 넓은 운동장 후보를 모두 표시하면 현재 모델의 건물·앞마당과 **약 1,458m²** 겹친다. 그래서 겹치지 않는 북쪽 흙색 안쪽 **약 914m²**만 별도 Blender 메시로 보강했다. 운동장 전체, 외곽선, 트랙, 골대, 농구장, 통행 경로는 추가하지 않았다.

현재 지역 및 국지 지형, 학교 모델, 북동 도로 등 9개의 실제 압축 GLB를 검수했다. 가장 가까운 기존 건물 메시까지 **7.72m**, 도로까지 **46.35m**이며 겹친 면적은 양쪽 모두 0m²다. 시뮬레이션 화면에서 검수한 수치이며 실제 시설 경계나 접근 거리가 아니다.

기존 연속 지형 삼각형을 따라 바로 위 17mm에 표면을 붙였고 가장자리는 기존 지형 색으로 전환한다. 지형·학교·도로를 바꾸지 않았다. 이 구간에서 기존 표시 지형의 고도는 약 8.33m 차이가 나므로 실제 운동장의 평탄도나 측량 표고를 재현한 작업은 아니다. 원본 해시가 달라지거나 해당 연속 지형이 표시되지 않으면 이 새 표면은 표시하지 않는다.

![기존 근화여중과 지형](../../renders/geunhwa-earth-field-before.jpg)
![동일 시선으로 검증한 북쪽 흙바닥 일부](../../renders/geunhwa-earth-field-after.jpg)

Cycles 검수는 기존 실제 삼각형으로 만든 같은 시점의 전후 비교다. 실제 압축 GLB는 단일 메시·297개 삼각형이며 텍스처는 없다. GLB 검사에서 3,200개 넘는 표본을 쏴 기존 연속 지형 위 13–21mm 범위를 확인했다.

    python scripts/derive-geunhwa-earth-field.py data/geunhwa-earth-field.json
    node scripts/inspect-geunhwa-earth-field.ts assets out/geunhwa-yard-context.json
    BLENDER_VENDOR=/path/to/shapely blender -b --python-exit-code 1 -P scripts/build-geunhwa-earth-field.py -- data/geunhwa-earth-field.json out/geunhwa-yard-context.json out
    npx --no-install gltfpack -i out/geunhwa-earth-field-raw.glb -o assets/geunhwa-earth-field.glb -cc -kn -km -ke -vpf -vp 16 -vn 12 -vc 12
    node --test tests/geunhwa-earth-field.test.mts
