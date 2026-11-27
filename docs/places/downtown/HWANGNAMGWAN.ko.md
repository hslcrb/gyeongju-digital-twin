# 황남관 포석로 외관 · 2026-11-26

도심의 지도 윤곽을 확대해도 건물의 재료와 가로 입면은 보이지 않았다. 이번 단계는 포석로 1038 황남관의 도로에서 보이는 전면을 사진으로 확인해 별도 Blender 장면으로 만든다. 왼쪽 단층 로비, 중앙 대문, 오른쪽 2층 목조 전면을 한 건물 덩어리로 합쳐버리지 않았다.

| 원자료 | 확인하고 모델에 반영한 내용 |
|---|---|
| [경주시 황리단길 소개](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4722) · [경주시 황남관 항목](https://gyeongju.go.kr/tour/page.do?cmd=2&con_uid=478&listType=list&mnu_uid=4133&pageNo=21) | 황리단길의 포석로 구간과 관광 시설 주소를 확인했다. |
| [2026년 10월 4일 현장 사진](https://perfume700.tistory.com/6679) | 정면 사진의 좌우 순서와 높이 대비, 로비의 어두운 유리 창열, 2층 목제 난간, 주차 마당과 도로선. 대문 안쪽 사진의 양쪽 판문, 철물, 바닥 석판, 마당 조망 및 낮은 화단을 반영했다. |
| [HotelsCombined 제공 정문 사진](https://brunch.co.kr/@hotelscombined/61) | 어두운 녹색 테두리의 皇南館 현판, 노출 목재 서까래의 밝은 끝, 대문 주변 목구조·등 위치를 교차 확인했다. 현판 글자는 서체로 새로 조판했다. |
| [OpenStreetMap 도로 way 638246395](https://www.openstreetmap.org/way/638246395), [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) | 기존 광역 좌표에 입구 앞 연결축을 정렬했다. 지도 선의 끝은 측량된 문턱 위치가 아니다. |

## 구현과 시행착오

- 지도 폴리곤을 높이기만 하지 않았다. 완만한 옆선과 올라간 모서리가 있는 지붕 면에 기와 골을 연속 메시로 만들고 끝기와·용마루·서까래를 분리했다. 단층 로비의 유리와 2층 건물의 창호지는 다른 재질을 사용한다. 계단실이나 내부 영업 공간은 만들지 않았다.
- 대문은 관통하는 빈 공간이다. 판문을 벽 쪽으로 연 상태와 철못·문틀·현판·등을 별도 형상으로 만들었다. 첫 렌더에서는 로비 지붕과 대문 지붕이 겹쳐 보였고 현판 글씨가 너무 작았다. 접점의 돌출을 줄이고 글자 크기와 판문 위치를 다시 맞췄다. 대문 뒤에는 사진에서 보이는 바닥, 낮은 화단과 먼쪽 입면만 근사했다.
- 인접 업소, 실내, 차량, 거리 전체는 범위 밖이다. 치수·기둥 사이 간격·현판 서체·채색과 마당의 원근은 사진 비례에서 추정했다. 원본 사진은 텍스처로 쓰거나 저장소에 복제하지 않았다. 외관 일부를 바탕으로 한 3D 재구성이지 측량이나 실사 스캔이 아니다.
- Blender 파일은 미터 좌표로 편집한다. 웹 GLB는 기존 좌표계의 동쪽 −126.0m·북쪽 +200.7m 부근으로 회전·배치하고, 기존 지형 보간 표고의 2배를 적용한다. 근거리 선택 시 모델을 정면에서 열고, 광역은 기존 초기 진입 그대로다. 맞물리지 않는 광역 건물 윤곽을 실사 전면 위에 중복으로 얹지 않도록 이 선택에서만 별도 확대한다.

## 다시 빌드하기

Blender와 Noto Serif CJK Bold가 필요하다. 서체 파일은 포함하지 않으며 Blender에 저장하는 것은 변환한 글자 메시다. CPU Cycles에서 내장 디노이저 없이 렌더했다.

```sh
blender -b -t 10 --factory-startup --python-exit-code 1 --python scripts/hwangnamgwan.py -- out-hwangnam --render
npx --no-install gltfpack -i out-hwangnam/hwangnamgwan-raw.glb -o assets/hwangnamgwan.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
node tests/browser-smoke.ts
```

![낮은 로비, 중앙 대문, 2층 누각을 함께 놓은 포석로 정면 Blender 렌더](../../renders/hwangnamgwan-street.jpg)

![대문 현판, 처마, 철물이 달린 판문과 안쪽 석판 통로의 Blender 렌더](../../renders/hwangnamgwan-gate.jpg)

## 확인 결과

- 최종 웹 자산: 1,193,680바이트, 메시 67개, 삼각형 115,032개. 기존 지역 모델에 더해 선행 다운로드하지 않고 이 장소를 처음 선택할 때 요청한다.
- 전체 Node 테스트 18/18. 실제 Three.js GLB 디코더로 범위를 확인하고, 지면 위 1.65m에서 정문 앞 5m의 통로가 열려 있고 옆 방향에는 문·벽이 걸리는지 레이캐스트했다.
- TypeScript 및 Vite 프로덕션 빌드 통과. Chromium 1280×850과 390×844에서 지역→실사진 전면→전역 복귀 및 중복 요청 방지를 확인했다. 광역 GLB는 기존 재생성 테스트 자산을 사용했다. 실제 운영 도메인이나 Access 설정은 수정하지 않았다. Vite의 기존 500kB 번들 경고는 그대로다.

