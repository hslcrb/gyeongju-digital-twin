# 불국유치원 외관 | 위치 표식에서 사진 근거 메시로

다불로 379-25의 기존 위치 표식을 입체 외관으로 보강했다. [교육부 유치원알리미 공시](https://e-childschoolinfo.moe.go.kr/presch/preschSumry.do?pPresch=R100005897)와 [유치원 공식 홈페이지](https://school.gyo6.net/bulgukkids)가 같은 주소를 공개한다. 이 주소는 토함산 불국사나 불국사초등학교병설유치원과 다른 장소다. 공시 화면의 운영 표기와 같은 화면의 시점별 운영 통계가 일치한다고 해석하지 않았고, **현재 운영 여부를 모델에서 표시하지 않는다**.

![Blender에서 확인한 불국유치원 외부 메시](renders/bulguk-kindergarten-exterior.jpg)

## 확인한 외관과 확인하지 못한 부분

- [경주시 민선 7기 공약 실천계획 PDF 136쪽, 인쇄 126쪽](https://www.gyeongju.go.kr/design/mayor/img/sub/7th_plan_down.pdf#page=136)의 2018년 현황 사진에 붉은 벽돌 도로 쪽 벽, 길쭉한 녹색 유리 띠, 짙은 창과 밝은 상부 띠가 보인다. 사진에 보이는 부재는 각기 다른 입체 메시로 작성했다.
- 같은 주소 점과 도로 위치에 맞는 [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)의 보이는 녹색 지붕을 수동으로 외곽 추적했다. 주변 OSM에는 해당 건물로 확인할 수 있는 명시적 발자국이 없었으므로 OSM 건물 폴리곤이라고 부르지 않는다. 지도 영상 취득 시기는 모델에서 확인되지 않았으며 작은 부속 돌출부를 제외한 주 건물만 다룬다. 원본 사진·항공영상은 텍스처로 사용하거나 결과물에 재게시하지 않았다.
- 모델 높이, 현장 지면과 기단 연결, 창의 치수와 프레임 간격, 보이지 않는 벽과 난간 마감은 **가시화 근사**다. 2018년 한 방향에서 확인된 외관이지 현재 실측이 아니다. 실내, 개인, 운영 동선은 모델에 없다.

## 결합과 재현

단독 에셋의 기준 노드 `bulguk-kindergarten-exterior-focus`는 기존 세계 좌표계를 유지한다. GLB가 있는 빌드에서만 상세 모델을 등록하고 없으면 이전 위치 표식을 사용한다. 지형과 맞춘 외부 모델은 경주 전체 Blender 원본에 통합할 수 있다. Blender 렌더 및 Three.js에서 GLB 디코딩, 위치, 명시적 메시 분리, 이미지 의존성 없음까지 검증했다.

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-bulguk-kindergarten-exterior.py -- \
  --repo . --source data/bulguk-kindergarten-exterior.json \
  --terrain out/world-editable/gyeongju.glb --out out
cp out/bulguk-kindergarten-exterior.glb assets/
cp out/bulguk-kindergarten-metrics.json data/
node --test tests/bulguk-kindergarten-exterior.test.mjs
blender -b out/bulguk-kindergarten-exterior.blend --python-exit-code 1 \
  -P scripts/render-bulguk-kindergarten-exterior.py -- \
  --metrics data/bulguk-kindergarten-metrics.json --terrain out/world-editable/gyeongju.glb \
  --out docs/renders/bulguk-kindergarten-exterior.jpg
```

[편집용 Blender 원본](../models/bulguk-kindergarten-exterior.blend) · [같은 장면에서 열기](https://twin.gyeongju.rhee.life/?place=bulguk-kindergarten&light=day)

통합 브라우저 첫 검사에서는 광역 지형의 경사면이 도로 쪽 입면 아래를 잘랐다. 공개 사진의 정밀 표고는 없으므로 현장 포장을 지어내는 대신, 바깥 테두리 표고는 기존 DSM과 같고 건물 근처만 완만한 59 × 64m 접합 지형을 덧붙였다. 새 모델 적재 때 그 안의 지표만 교체하고 도로와 주변은 유지한다.

![불국유치원 지형 접합과 건물의 위치를 확인한 통합 웹 렌더](renders/bulguk-kindergarten-web-grade.jpg)
