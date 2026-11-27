# 불국유치원 외관 | 위치 표식에서 사진 근거 메시로

다불로 379-25의 기존 위치 표식을 입체 외관으로 보강했다. [교육부 유치원알리미 공시](https://e-childschoolinfo.moe.go.kr/presch/preschSumry.do?pPresch=R100005897)와 [유치원 공식 홈페이지](https://school.gyo6.net/bulgukkids)가 같은 주소를 공개한다. 이 주소는 토함산 불국사나 불국사초등학교병설유치원과 다른 장소다. 공시 화면의 운영 표기와 같은 화면의 시점별 운영 통계가 일치한다고 해석하지 않았고, **현재 운영 여부를 모델에서 표시하지 않는다**.

![Blender에서 확인한 불국유치원 외부 메시](../../renders/bulguk-kindergarten-exterior.jpg)

## 확인한 외관과 확인하지 못한 부분

- [경주시 민선 7기 공약 실천계획 PDF 136쪽, 인쇄 126쪽](https://www.gyeongju.go.kr/design/mayor/img/sub/7th_plan_down.pdf#page=136)의 2018년 현황 사진에 붉은 벽돌 도로 쪽 벽, 길쭉한 녹색 유리 띠, 짙은 창과 밝은 상부 띠가 보인다. 사진에 보이는 부재는 각기 다른 입체 메시로 작성했다.
- 같은 주소 점과 도로 위치에 맞는 [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)의 보이는 녹색 지붕을 수동으로 외곽 추적했다. 주변 OSM에는 해당 건물로 확인할 수 있는 명시적 발자국이 없었으므로 OSM 건물 폴리곤이라고 부르지 않는다. 기존 외곽을 작성할 때는 지도 영상 취득 시기를 확인하지 못했으며 작은 부속 돌출부를 제외한 주 건물만 다룬다. 원본 사진·항공영상은 텍스처로 사용하거나 결과물에 재게시하지 않았다.
- 모델 높이, 현장 지면과 기단 연결, 창의 치수와 프레임 간격, 보이지 않는 벽과 난간 마감은 **가시화 근사**다. 2018년 한 방향에서 확인된 외관이지 현재 실측이 아니다. 실내, 개인, 운영 동선은 모델에 없다.

## 결합과 재현

단독 에셋의 기준 노드 `bulguk-kindergarten-exterior-focus`는 기존 세계 좌표계를 유지한다. GLB가 있는 빌드에서만 상세 모델을 등록하고 없으면 이전 위치 표식을 사용한다. 지형과 맞춘 외부 모델은 경주 전체 Blender 원본에 통합할 수 있다. Blender 렌더 및 Three.js에서 GLB 디코딩, 위치, 명시적 메시 분리, 이미지 의존성 없음까지 검증했다.

```sh
node scripts/unpack-world-glbs.mts out/world-editable gyeongju.glb
blender -b --python-exit-code 1 -P scripts/build-bulguk-kindergarten-exterior.py -- \
  --repo . --source data/bulguk-kindergarten-exterior.json \
  --terrain out/world-editable/gyeongju.glb --out out
npx --no-install gltfpack -i out/bulguk-kindergarten-exterior.glb \
  -o assets/bulguk-kindergarten-exterior.glb -cc -vpf -vp 16 -vc 16 -vn 12 -kn -km -ke
cp out/bulguk-kindergarten-metrics.json data/
node --test tests/bulguk-kindergarten-exterior.test.mjs
blender -b out/bulguk-kindergarten-exterior.blend --python-exit-code 1 \
  -P scripts/render-bulguk-kindergarten-exterior.py -- \
  --metrics data/bulguk-kindergarten-metrics.json --terrain out/world-editable/gyeongju.glb \
  --out docs/renders/bulguk-kindergarten-exterior.jpg
```

[편집용 Blender 원본](../../../models/bulguk-kindergarten-exterior.blend) · [같은 장면에서 열기](https://twin.gyeongju.rhee.life/?place=bulguk-kindergarten&light=day)

통합 브라우저 첫 검사에서는 광역 지형의 경사면이 도로 쪽 입면 아래를 잘랐다. 공개 사진의 정밀 표고는 없으므로 현장 포장을 지어내는 대신, 바깥 테두리 표고는 기존 DSM과 같고 건물 근처만 완만한 59 × 64m 접합 지형을 덧붙였다. 새 모델 적재 때 그 안의 지표만 교체하고 도로와 주변은 유지한다.

![불국유치원 지형 접합과 건물의 위치를 확인한 통합 웹 렌더](../../renders/bulguk-kindergarten-web-grade.jpg)

## 2026년 11월 외관 재검토

[유치원 공식 누리집](https://school.gyo6.net/bulgukkids/main.do)의 [대표 외관 이미지](https://school.gyo6.net/upload/ad/schl/bulgukkids/widg/img_5991vb10e=38veb=4fvca=b2v51=a80dv9e35v26c2_v3028.png)에서 2018년 시 자료와 **다른 방향의 입면**을 찾았다. 공식 [주소 안내](https://school.gyo6.net/bulgukkids/lm/location/locationMapView.do?mi=500834) 및 [교육부 주소 공시](https://e-childschoolinfo.moe.go.kr/kinderMt/kinderSummary.do?ittId=1ecec08c-eed9-b044-e053-0a32095ab044)는 모두 다불로 379-25다. [Esri World Imagery, z19/206149/450362](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206149/450362)에서 기존 지붕 외곽의 둥근 모서리와 사진의 청록 곡면을 대조했다. 항공 영상 공급원 메타데이터는 2024-02-10 취득, 해상도 0.46m로 표시되지만, 외장색이나 현판을 확인할 수 있는 방향은 아니다.

외관 사진의 서버 수정일은 2023-11-07이고 촬영일은 공개하지 않았다. 최신 공시의 주소는 외관이나 건물 사용 상태를 증명하지 않으며, 최근 촬영일과 같은 건물임이 함께 확인되는 독립 정면 사진은 찾지 못했다. 2018년 도로 쪽 적벽돌이 나중에 흰 벽으로 바뀌었다고 볼 근거도 없다. 도로 쪽 2018년 외관과 건물 좌표는 그대로 두고, 이 자료가 보여 주는 **서남쪽의 청록색 곡면 상부 1구간**만 당시 공개 겉모습으로 추가했다. 기존 20점 외곽 중 13→9번 지붕 모서리 안에서 기존 벽 바깥에 불투명 반사색 유리와 얕은 창틀을 겹쳤다. 사진에서 가려진 아래층, 다른 면의 흰 외장, 현판, 외부 부지·동선·시설은 손대지 않았다. 공식 배너와 항공 사진을 에셋에 복제하지 않는다.

### 변경 검증

- 바뀐 것은 얇은 외피 5개 메시(76개 삼각형)뿐이다. 엔진 반사색은 표현용 근사이며 재질 자체나 2026년 상태를 뜻하지 않는다. 19개 메시/4,192개 삼각형, Meshopt GLB 41,376바이트다(종전 비압축 자산 125,180바이트). 압축 전 원본과 기존 14개 메시의 재질명·좌표·삼각형 토폴로지를 대조했다. 압축 뒤 기존 위치 델타 최댓값은 모델 좌표 기준 0.6677mm이고, 기존 접합 지형의 RGB 오차 최댓값은 0.0000076이다.
- 앱의 기존 DSM과 그대로인 59×64m 접합 지형에 각각 광선을 쏘아 네 지점에서 청록 창틀 하단이 두 지면보다 표시 높이 4.315m 이상 높고, 바깥에서 접근한 수평 광선이 원래 벽보다 새 창에 먼저 닿는 것을 검증했다. 도로·기존 지면·뷰 위치를 재조형하지 않았다.
- 새 외관 검증용 [서남쪽 전경](../../renders/bulguk-kindergarten-southwest-facade.jpg)과 [유리 근경](../../renders/bulguk-kindergarten-southwest-detail.jpg)은 실제 Blender Cycles 렌더다. [회전한 웹 장면](../../renders/bulguk-kindergarten-southwest-web.jpg)은 기존 장소 링크로 열고 회전한 Chromium에서 캡처했다.
- 기존 모델과 비교하려면 테스트 실행 시 BULGUK_BASELINE에 2018년 사진을 바탕으로 제작한 종전 모델 GLB의 절대 경로를 넘긴다(sha256 770804c12b9b6674cb20dfb1da15a2f067a72335503c4823127384e64eede690).

    blender -b models/bulguk-kindergarten-exterior.blend --python-exit-code 1 \
      -P scripts/render-bulguk-kindergarten-southwest.py -- \
      --metrics data/bulguk-kindergarten-metrics.json --out out/southwest
