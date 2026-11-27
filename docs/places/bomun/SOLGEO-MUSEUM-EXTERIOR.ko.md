# 솔거미술관 외관 | 아평지와 맞닿은 여러 높이

경감로 614 경주엑스포대공원 안의 솔거미술관을 독립된 외부 자산으로 작성했다. [미술관의 연혁과 공식 외관 사진](https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=83)은 아평지 인근에서 2015년에 문을 연 건축을 확인해 준다. 운영기관은 최근 [안내](https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=76)에서 공원을 경주APEC기념공원으로도 표기한다. 두 명칭을 서로 다른 미술관으로 취급하지 않는다.

![아평지 쪽에서 낮은 미술관 외관과 지형을 본 Cycles 렌더](../../renders/solgeo-museum-lakeside.jpg)

## 건축과 지도에서 확인한 범위

- 승효상의 설계사무소 [이로재 설계 경기 기록](https://iroje.com/newsletter/vol-112/)은 서쪽 접근과 동쪽 아평지의 관계를, [설계 진행 기록](https://iroje.com/newsletter/vol-114/)은 경사진 대지와 높이를 나눠 놓은 건축 방식의 배경을 설명한다. 공식 외관 사진에서 보이는 밝은 노출콘크리트, 어두운 낮은 지붕과 큰 유리 띠, 일부의 나무 가리개를 서로 다른 메시로 만들었다. 계획상 대지의 약 12m 높이 차를 완공된 지붕 높이 또는 조성 치수로 그대로 옮기지 않았다.
- OSM에는 해당 건물 전체의 명시적 외곽을 찾지 못했다. [공개 항공영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)의 실제 지붕을 공식 항공 사진과 맞춰 **보이는 지붕 부분 9개를 수동 추적**했다. 이는 9개의 독립 건물 또는 법정 건물 외곽이라는 뜻이 아니다. 지붕 높이, 각 벽의 층간 높이, 유리·루버의 깊이와 줄눈은 추정이다. 미술관 앞의 대표 사진용 지도 핀이 아니라 아평지 서쪽에서 확인한 건물 위치를 좌표 기준으로 썼다.
- [미술관 공개 둘레길 설명](https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=164)과 [OSM 보행 way 1009211879](https://www.openstreetmap.org/way/1009211879), [1009742243](https://www.openstreetmap.org/way/1009742243), [1009633328](https://www.openstreetmap.org/way/1009633328)의 부지 인근 구간을 사용했다. 항공영상에서 분간되는 외부 포장 일부도 붙였지만, 서로 떨어진 구간을 임의로 잇거나 실제 통행 가능 여부와 최적 경로를 안내하지 않는다. [아평지 way 1009742242](https://www.openstreetmap.org/way/1009742242)의 물 윤곽을 사용하고 서쪽 돌기슭은 사진을 참고해 대략적인 노출석만 만들었다. 수심·수위·갤러리 안의 경관은 구현하지 않았다.

![서쪽 공개 접근 방향에서 포장과 각 건축 덩어리를 본 Cycles 렌더](../../renders/solgeo-museum-approach.jpg)

## 통합과 검수

외부 모델의 기준 노드는 `solgeo-museum-focus`, 경위도는 `[129.28918004,35.828848112]`, 프로젝트 동·북 좌표는 `[7055.846,-350.276]`m다. 전역 렌더 지형에 접지를 맞추고 서쪽 접근 구간과 동쪽 물가에서 각각 Cycles 검수 렌더를 만들었다. Three.js에서 실제 GLB를 열어 세계 위치, 9개 지붕 부분, 3개 근거리 산책 구간 및 연못 OSM ID를 확인했다.

모델에는 미술 작품, 실내, 외부 조형물의 복제품, 비공개 시설 또는 실제 운영 정보가 없다. 원본 사진·지도 타일을 텍스처로 재게시하지 않았다. OSM 좌표와 태그 © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). 자료 해시와 추적 범위는 `data/solgeo-museum-exterior.json`에 남겼다.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-solgeo-museum-exterior.py -- \
  --repo . --source data/solgeo-museum-exterior.json --terrain out/world-editable/gyeongju.glb --out out
npx --no-install gltfpack -i out/solgeo-museum-exterior.glb -o assets/solgeo-museum-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/solgeo-museum-exterior-metrics.json data/
node --test tests/solgeo-museum-exterior.test.mts
blender -b out/solgeo-museum-exterior.blend -P scripts/render-solgeo-museum-exterior.py -- \
  --metrics data/solgeo-museum-exterior-metrics.json --terrain out/world-editable/gyeongju.glb --out docs/renders
```
