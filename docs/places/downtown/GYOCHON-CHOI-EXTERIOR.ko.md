# 교촌마을 경주 최부자댁: 사랑채와 마당에서 보이는 현재 외관

국가민속문화유산 **경주 최부자댁**이다. 독립기념관 자료에서 독립운동가 최준의 생가로 설명하는 곳이다. 주변의 최씨 고택들을 동일 시설로 묶지 않았다. 지금 사진에서 확인되는 사랑채, 서쪽으로 이어지는 외관, 솟을대문 쪽 지붕, 마당 동쪽 곳간 외관을 제작했다. 사진에 보이는 작은 돌담·낮은 화단·흙마당도 포함했다. 실내, 안채와 사당 안쪽, 이웃 사유 건물, 출입·관리 동선, 원래 99칸 모습이나 요석궁을 재현하지 않았다.

## 출처와 정확도

- [국가유산청 공식 지정 정보](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1483700270000)와 [국가유산 디지털 서비스 항공 전경](https://digital.khs.go.kr/heri/heriDetail.do?ctptUid=13898859685422301676)으로 명칭과 지붕 방향, 사랑채–공개 마당–곳간의 관계를 확인했다. [독립기념관 자료](https://i815.or.kr/images/2023/2023%20%ED%98%84%EC%B6%A9%EC%8B%9C%EC%84%A4%20%EC%8B%A4%EB%AC%B4%EC%9E%90%20%EC%97%AD%EB%9F%89%EA%B0%95%ED%99%94%20%EC%84%B8%EB%AF%B8%EB%82%98.pdf)는 최준의 생가를 이 국가유산으로 식별한다.
- [경주시 공개 현장 사진](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=697&mnu_uid=4715)과 [경주시 교촌 관광 지도](https://www.gyeongju.go.kr/design/tour2019/file/tourMap/tourMap2_250821.pdf)는 사랑채 정면, 솟을대문과 담장, 노출된 창고 목재, 작은 식재 마당의 시각 근거다. 현장 이미지나 사람 사진을 번들하지 않았다. 모호한 현판 글씨는 추측해 쓰지 않았다.
- 이름 없는 현장 OSM Way [1483493689](https://www.openstreetmap.org/way/1483493689), [1483493690](https://www.openstreetmap.org/way/1483493690), [1483493691](https://www.openstreetmap.org/way/1483493691), [1483493692](https://www.openstreetmap.org/way/1483493692)의 지붕 윤곽을 [공개 지도 영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206184/450329)·국가유산 항공사진과 교차 확인했다. 경주시 관광용 핀은 시설 안내 좌표라 실제 건물 배치 원점과 동일하지 않다. 날개 외곽은 원 지도 유지, 처마 높이와 장식·개별 기와·마당/식재 크기는 사진 근사다. OSM 기여자 [ODbL 1.0](https://www.openstreetmap.org/copyright).
- 지역 지면이 아닌 **실제 `city-detail.glb` 지표 삼각형 12개**를 읽어 흙마당을 원 지면 삼각형에 맞춰 분할하고 6.5cm 시각 오프셋을 두었다. 기단도 같은 지형에 붙였다. 해당 기준 지형/하천/도로/교량은 교체하지 않는다. [월정교 OSM 면](https://www.openstreetmap.org/way/712570832)과 기준 지역 GLB의 교량 노드도 범위 교차 없음. 단독 Cycles 갈무리에는 이 지형과 연출용 배경면만 넣으며 이웃 건축을 재현하지 않는다.

## 정확히 겹치는 저폴리 건물 면만 제거

최부자댁의 검증된 네 외곽과 범위 안 이웃의 벽·지붕 근거는 `data/gyochon-proxy-source.json`에 있다. 빌드 때 현재 체크아웃의 `city-detail.glb`를 실제로 풀어 그 파일의 SHA-256과 삼각형 목록을 함께 생성한다. 각 위치는 Three.js `GLTFLoader`가 푼 한 메쉬의 삼각형 순번(인덱스 배열 오프셋÷3)이다. 이전 미러에서 만든 `data/gyochon-choi-proxy-triangles.json`은 당시 비교를 위한 기록으로만 둔다. 재질 선택 공식과 원 OSM 꼭짓점, DSM·층수 높이 공식으로 소유자를 확인했다. 위치 허용오차 0.15m, 높이 허용오차 0.02m는 기존 압축 GLB의 정밀도를 위한 비교 오차다. 동일 모서리는 정확한 하부/상부 높이로 구분했고, 한 삼각형을 두 후보가 소유하는 경우 0건이었다.

| OSM 소유자 | 벽 | 지붕 |
| --- | ---: | ---: |
| 1483493689 | 18 | 7 |
| 1483493690 | 26 | 11 |
| 1483493691 | 8 | 2 |
| 1483493692 | 8 | 2 |

5개 노드에서 **82개 면만** 판별하고 웹에서 숨긴다. 인접 건물 전체, 재질 노드, 큰 직사각형을 자르지 않는다. 각 노드의 삼각/정점 개수와 원본 및 나머지 인덱스의 UInt32 LE SHA256도 기록했다. 현재 바이너리에서 정확한 네 외곽과 각 벽·지붕 면 수를 다시 입증하지 못하면 예전 순번을 사용하거나 값을 맞추려고 SHA만 바꾸지 않는다. 상세 레이어 실패 시 기존 건물 보존이 원칙이다. 웹 뷰어는 저장소와 브라우저에서 원본 SHA-256을 확인한 뒤, 새 모델까지 장착됐을 때만 82개 면을 메모리에서 제외한다. 배열 검증에 실패하거나 새 모델이 없으면 원래 도시의 면을 그대로 그린다. 다운로드되는 기존 도시 GLB는 바뀌지 않는다. 아래 비교용 WebGL 캡처는 원래 형태의 지형 위에 정확한 삭제를 적용한 별도 로컬 화면이다. 도시 Blender를 조립할 때는 `scripts/unpack-world-glbs.mts`가 두 모델을 같이 준비할 때만 검증된 원본 GLB 인덱스에서 같은 82개를 가린다. 준비 표시가 없는 도심 원본을 사용하면 두 모델을 겹치는 대신 상세 외관을 숨긴다.

## 검증과 재생성

- [편집 가능한 Blender](../../../models/night08-full/README.md), [실제 Cycles 전체](../../renders/gyochon-choi-exterior-compound.jpg), [실제 Cycles 마당](../../renders/gyochon-choi-exterior-yard.jpg), [실제 Chromium 비교용 WebGL](../../renders/gyochon-choi-exterior-browser.jpg).
- Blender 원본은 로컬 미터 단위이고 `coordinate_origin_world_metres` 및 회전 속성을 보존한다. 웹 GLB는 그대로 경주 좌표에 합성하며 재이동/재회전하지 않는다. 기와·목재·석재의 실제 메쉬를 사용하며 gltfpack 삼각형 낮추기 옵션을 적용하지 않는다.
- Vite의 `gyochon-choi` 선택은 이번 빌드에서 입증한 바이너리에만 등록된다. 첨부 비교용 브라우저는 새 GLB와 기존 도시 GLB를 함께 사용한 **로컬 검수 화면**이며, 운영 도메인 확인이 아니다.

```sh
node scripts/inspect-gyochon-choi-context.ts assets /tmp/gyochon-context.json
python scripts/derive-gyochon-proxy-candidates.py data/city-detail.json.gz data/gyeongju-scene.json.gz /tmp/gyochon-owners.json
node scripts/derive-gyochon-proxy-triangles.ts assets/city-detail.glb /tmp/gyochon-owners.json /tmp/gyochon-mask.json
blender -b --python-exit-code 1 --python scripts/build-gyochon-choi-exterior.py -- /tmp/gyochon --render
npx --no-install gltfpack -i /tmp/gyochon/gyochon-choi-exterior.glb -o assets/gyochon-choi-exterior.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/gyochon-choi-exterior.test.mjs
CHROMIUM=chromium SHOT_DIR=/tmp/gyochon-web node tests/browser-gyochon-choi-exterior.ts
```
