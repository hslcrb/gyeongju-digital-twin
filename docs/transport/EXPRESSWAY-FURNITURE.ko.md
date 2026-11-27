# 경주를 지나는 고속국도 1·20·65호선: 노면 표식·갓길·가드레일

경주시의 고속도로 본선과 진출입로만 작업했다. 기존의 체적 아스팔트, 물리 갓길, 교량용 포장을 유지하고, 압축 때문에 끊겼던 차선과 갓길 표식을 별도 입체 메시로 복원했다. 정밀 표식과 가드레일은 기존 고속도로 및 동경주 요금소에 대한 원본 바이너리를 수정하지 않는다.

## 범위와 출처

[국토교통부 고속국도 노선 지정 현황](https://www.codil.or.kr/filebank/files/202605/helpdesk/BBS_202605070859314910.pdf?atchFileId=FILE_000000000011066&fileSn=0), 프로젝트에 수록된 ODbL 노선 스냅샷과 정확한 배포 원본을 대조했다. 20호선은 경주 북부 대구–포항 구간이다. 20호선의 시 경계 내 참고 스냅샷에는 램프가 없으므로 존재하지 않는 진출입로를 그리지 않았다. 아래의 수는 **방향별 OSM Way와 경계 절단 조각**이며 실물 시설 수나 법정 연장이 아니다.

| 고속국도 | 지상 본선 | 교량 태그 | 램프 | 터널: 지상에 덧그리지 않음 | 추정 가드레일 양쪽·구간 합 |
|---|---:|---:|---:|---:|---:|
| 1 경부 | 29 | 28 | 32 | 3 | 4.557km |
| 20 대구–포항 | 14 | 12 | 0 | 2 | 2.166km |
| 65 동해 | 49 | 46 | 25 | 17 | 15.790km |
| 합계 | 92 | 86 | 57 | 22 | 약 22.51km |

### 1. 사라졌던 차선 및 가장자리선
- 기존 고속도로 GLB의 장거리 일괄 위치 압축으로 0.15~0.17m급 표식이 평면상 선분으로 눌렸다. 3개 노선, 6개 기호 그룹의 설계 표면을 직접 해독했다. 실제 배포 파일에서 68,390개 중 32,627개만 면적을 유지했다.
- 제작 단계 원시 GLB에서 같은 6개 그룹의 XY 위치를 복구하고, 기존 압축 도로 및 갓길의 삼각형 높이에 **68,390개를 전부 다시 접지**시켰다. 12mm는 시각/정밀 보전을 위한 모델 제작 두께이고 실물의 칠 두께는 아니다. 위·아래와 바깥 둘레가 실제 메시다. 높이와 종류 확인에 실패하는 표식의 무리한 부착을 금지한다.
- 380m 단위의 로컬 좌표로 나눈 이후 압축 GLB를 다시 읽었다. 68,390개 가운데 68,379개(99.984%)가 제대로 된 면적을 유지했다. 11개는 여전히 거의 영면적이며 수치에 포함하지 않았다.
- 현장 라인 개수·점선 길이·진입 방향 표지판의 전체 실측을 뜻하지 않는다. 원래 작성했던 위치와 태그를 보존했고 없어졌던 표현을 복원한 것이다.

### 2. 가드레일과 아스팔트
- 기존 도로가 모델로 보유하는 정확한 갓길 위에서 2,831개 기준점을 검사했으며, 차로를 침범하는 후보를 제외했다. 교량 가장자리, 가까운 갓길 바깥의 낙차가 확인되는 본선·램프 위주로 아연도금 W형 판, 쇠기둥을 별도 체적 메시로 저작했다. 동경주 요금소의 별도 검증 범위에서는 주행로 자산이 우선한다.
- 경주, 남경주, 동경주, 경주 북부 20호선의 좁은 OSM 원본 창 네 곳에서 지도에 입력된 `barrier=guard_rail` 선형은 없었다. **가드레일은 모델에서 확인한 지형·접지 조건을 기준으로 둔 추정 표현**이다. 235개 지상 Way 전부를 현장 검수했다거나 실물에서 이 배치대로 설치됐다는 뜻이 아니다.
- 기존 아스팔트, 교량 아스팔트, 갓길의 실제 재질만 대상으로, 근거리에서 보이는 골재 크기의 색/거칠기 변동을 월드 좌표에서 표현했다. 원경에서는 작은 결을 줄여 반짝임을 피한다. Blender도 비슷한 규모의 두 가지 Noise를 동일 재질명에 적용한다. 외부 사진 텍스처는 반입하지 않았다.

## 검토 제한

세 시점의 동일 카메라로 원본 광역 지형, 정확한 기존 고속도로, 이번 모델을 전·후 비교했다. 실제 배포용 GLB에 포함된 위치와 렌더 형상을 사용하되, 일반도로 타일과 숲을 모두 띄운 운영 장면은 아니다. **기존 본선–교량 접속의 단면 불연속, 일부 광역 지형이 고속도로를 덮는 문제는 표식·가드레일 층만으로 해결되지 않는다.** 특히 20호선 표본에서 기존 접속과 지형 차이가 화면에 남아 있다. 기존 동경주 정합성을 지키기 위해 이 버전은 원본 도로를 강제로 잘라내거나 지형 전체의 경사를 바꾸지 않는다. 터널 내부, 요금소의 운영 설비 추가도 이 작업 범위 밖이다.

| 검토 노선 | Chromium 전·후 | Blender Cycles 전·후 |
|---|---|---|
| 1호선 | [전](../renders/expressway-1-web-before.jpg) · [후](../renders/expressway-1-web-after.jpg) | [전](../renders/expressway-1-blender-before.jpg) · [후](../renders/expressway-1-blender-after.jpg) |
| 20호선 | [전](../renders/expressway-20-web-before.jpg) · [후](../renders/expressway-20-web-after.jpg) | [전](../renders/expressway-20-blender-before.jpg) · [후](../renders/expressway-20-blender-after.jpg) |
| 65호선 | [전](../renders/expressway-65-web-before.jpg) · [후](../renders/expressway-65-web-after.jpg) | [전](../renders/expressway-65-blender-before.jpg) · [후](../renders/expressway-65-blender-after.jpg) |

## 통합과 재현

원본, 지형, 추가 GLB의 SHA-256 및 3개 노선의 6개 모델이 맞는 경우에만 전환한다. 원본 차선만 가리며 기존 아스팔트와 갓길 및 교량의 가시성은 유지한다. 동경주 교정 영역이 활성화되는 경우 신규 65호선 표식과 가드레일에도 동일한 컷을 적용한다. 삼각형 배합, 조건 불일치, 어느 하나가 로드되지 않은 경우는 모두 원본으로 복귀한다. Blender 단일 조립도 원본 확인 후에만 동시 노면 표식을 숨겨야 하며, 월드 단위가 m인 경우 재질 함수의 단위 인자를 1로 둔다.

```bash
# author.glb = 기존 Blender 원본의 고속도로 본선/램프/교량/차선 선택 내보내기
# 이 검증에서는 아래 문서에 기록한 SHA의 기존 제작 단계 원시 GLB 사용
node scripts/extract-expressway-surface-proof.mjs assets/gyeongju-expressways.glb assets/gyeongju.glb author.glb /tmp/expressways-surface.json
blender -b --python-exit-code 1 --python scripts/build-expressway-furniture.py -- /tmp/expressways-surface.json data/gyeongju-expressways.odbl.json.gz /tmp/expressways-furniture
npx gltfpack -i /tmp/expressways-furniture/gyeongju-expressway-furniture-raw.glb -o assets/gyeongju-expressway-furniture.glb -cc -vpf -vp 16 -vn 9 -kn -km -ke
node scripts/finalize-expressway-furniture-proof.mts /tmp/expressways-furniture/gyeongju-expressway-furniture-proof.json assets/gyeongju-expressway-furniture.glb data/gyeongju-expressway-furniture-proof.json
EXPRESSWAY_FIXTURE_ASSETS=assets node --test tests/expressway-furniture.test.mjs
```

[제작 근거 해시와 길이 집계](../../data/gyeongju-expressway-furniture-proof.json) · [비교 카메라](../../data/expressway-sample-views.json) · [편집용 Blender](../../models/gyeongju-expressway-furniture.blend) · © OpenStreetMap contributors, ODbL 1.0.
