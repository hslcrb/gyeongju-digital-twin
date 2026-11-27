# 경주화백컨벤션센터: 보문로의 현재 공개 외관

보문관광단지 **경주시 보문로 507**의 경주화백컨벤션센터(HICO) 본체다. 공개 사진과 지도에서 확인되는 비대칭 곡면 청색 유리, 은색 입면 핀, 구리색·회백색 상부 띠, 줄무늬 지붕과 정면의 가까운 포장만 제작했다. 실내, 관리 공간, 보안, 행사 배치, 차량·보행 동선, 출입 정보와 실제 운영 내용은 다루지 않았다. 경주타워와 경주월드 등 주변 건물을 합치지 않았다.

## 근거와 모델의 경계

- [HICO 공식 홈페이지](https://www.hico.or.kr/)와 [경주국제회의복합지구 시설 안내](https://www.ggcl.or.kr/web/facility.do?fid=2)에서 운영 시설 명칭과 도로명주소를 확인했다. 행사 정보나 좌석 배치는 쓰지 않았다.
- [한국관광공사 공개 전경](https://access.visitkorea.or.kr/ms/detail.do?cotId=8a983a9b-f580-4a89-95b3-9e62777d08aa)의 건물 외부 사진, [경주시 대표 외관 사진](https://gyeongju.go.kr/programs/apecweb/file.do?section_cd=FIELD_MAJOR&mnu_uid=4920&file_sn=967&size=view), [공개 지도 영상](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103085/225216)을 대조했다. 두 시점에 공통해 보이는 구조만 반영했다. 회의 당시의 장식·설비나 개편 구상은 포함하지 않았다.
- 지도는 [본체 Way 639680027 v5](https://www.openstreetmap.org/way/639680027/history), [남서측 소지붕 Way 1394158960](https://www.openstreetmap.org/way/1394158960), [상부 지붕 Way 1394158961](https://www.openstreetmap.org/way/1394158961)이다. 본체 원 각점 16개와 지붕 윤곽을 기록했다. 지도 표시 위치와 모델 좌표는 공개 위치만 사용했고, 높이·금속 패널·조형 패턴·포장 범위·재질은 공개 사진 비례에 맞춘 근사다. 지적경계/공인 건축 치수가 아니다.
- 원 사진과 지도 이미지는 번들하지 않았고 로고 벡터·이미지·행사 문구를 복제하지 않았다. 한글 시설 식별명은 일반 폰트를 실제 메쉬로 변환한 원본 표기다. OSM 기여자 [ODbL 1.0](https://www.openstreetmap.org/copyright).

## 접지와 주변 자산

로컬 기준 `gyeongju.glb`의 실제 Copernicus DSM 삼각형 8개를 읽었다. 외곽각 바닥과 포장 각 꼭짓점을 삼각형 단위로 맞추고 그 위 6.5cm에 시각 포장만 얹었다. 기존 지면·도로·충돌체를 변경하지 않는다. 기준 바이너리 SHA256은 [검증 메타데이터](../../../data/gyeongju-hico-context.json)에 있고, 실제 서비스의 다른 바이트는 이 테스트로 검증하지 않았다.

동일한 로컬 좌표에서 경주타워 모델 바운딩과 674m 이상, 보문정과 172m 이상, 경주월드 지오리퍼런스 공원 범위와 150m 이상 떨어진다. 도심 프록시 레이어 범위 밖이며 기준 지역 모델에서 이 시설의 동명 프록시가 확인되지 않았다. 전역 다른 시설의 숨김이나 프록시 절단을 추가하지 않았다.

## 산출물·검증

- [편집 가능한 Blender](../../../models/gyeongju-night-facilities-10.blend). 단독 편집은 미터 단위에 로컬 회전을 쓰고, `coordinate_origin_world_metres` 및 `world_rotation_degrees`에 맞춤값을 보존한다. 이미 월드 위치로 내보낸 GLB에는 재회전이나 오프셋 보정을 하지 않는다. 렌더용 배경 지면과 광원은 웹에 내보내지 않았다.
- [Blender Cycles 전체](../../renders/gyeongju-hico-exterior-overview.jpg) · [Blender Cycles 정면](../../renders/gyeongju-hico-exterior-front.jpg) · [실제 Chromium 프로덕션 빌드](../../renders/gyeongju-hico-exterior-browser.jpg).
- `hico` 장소의 상세 GLB는 Vite에서 선택 등록하고, 파일 유무에 따라 기존 장면과 독립적으로 로드한다. Chrome 화면은 실제 로컬 빌드에서 `?place=hico`를 방문한 검증이다. 사이트에 배포한 결과를 뜻하지 않는다.

```sh
node scripts/inspect-hico-context.ts assets data/gyeongju-hico-context.json
blender -b --python-exit-code 1 --python scripts/build-gyeongju-hico-exterior.py -- /tmp/hico --render
npx --no-install gltfpack -i /tmp/hico/gyeongju-hico-exterior.glb -o assets/gyeongju-hico-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-hico-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=/tmp/hico-web node tests/browser-gyeongju-hico-exterior.ts
```
