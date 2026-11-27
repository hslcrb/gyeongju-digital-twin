# 오프라인 포장·검수 도구의 TypeScript 전환

장소 GLB나 원자료를 바꾸지 않고 오프라인 도구 28개를 Node에서 자체 실행되는 .mts로 옮겼다. 색·법선 양자화, 포장 원점, 합성 조건, 검수 문턱 및 보고서 형태는 그대로다. Blender용 Python 스크립트는 변경하지 않았다.

- **GLB 포장 20개:** 보문의 세 도구, 봉길·북천·척사·전촌·하서·용오름, 감포시장, 동궁 동편 정원, 관성, 계림, 단석산, 황성공원, 오릉·삼릉, 서천, 횡단보도 도색, 토함산.
- **검수 5개:** 불국사 접합, 대릉원 돌담, 황성현대1차, 나정 캠핑장 바닥, 나정 안내 시설 도로 겹침.
- **불국사 지원 2개:** 원본 메시 표본과 기존 정점의 법선·색만 바꾸는 패치 도구. 기존 메시 바이트 비교 유지.
- **시설 화보 실행기 1개:** 기존 TypeScript 렌더러를 localhost에서 실행. HTTP 제공 범위와 외부 요청 차단 유지. 기본 모듈은 이미 선언된 playwright-core이며 PLAYWRIGHT_REQUIRE 재지정도 지원.

Node의 타입 제거만으로 실행한다. 트랜스파일과 패킹 알고리즘 재작성은 하지 않았다. glb-pack-types.ts는 도구가 쓰는 glTF 필드를 선언하며, 읽지 않는 필드의 파싱·재직렬화 방식은 그대로다. 검수에서 사용한 Meshopt 개발 의존성은 meshoptimizer 0.22.0이다.

## 검수

- erasableSyntaxOnly가 포함된 strict TypeScript 검사 통과. 공식 체크섬으로 확인한 **Node 22.18.0**에서 20개 포장 도구와 나정 안내 시설 검수를 실행했다. Node 24에서도 같은 포장 테스트가 통과했다.
- 근·원경 메시, 인스턴스, 계림 재질 묶음과 일반 삼각형을 포함한 도구별 입력을 이전 JS와 비교했다. **포장 도구 20개의 출력 GLB가 바이트 단위로 일치**했으며 Meshopt 버퍼를 다시 복호화했다.
- 동궁 동편 정원과 감포공설시장의 실제 Blender 작업 원본을 다시 포장해 1,052,204B와 220,520B 결과가 각각 일치했다.
- 불국사 실제 입력의 3,506,596B 패치 GLB와 메타데이터가 일치했다. 접합 검수 보고서와 대릉원·황성현대·나정 두 도구의 실제 검수 출력도 각각 이전과 바이트 단위로 일치했다.
- 실제 Chromium에서 첨성대 낮·밤 화보를 다시 만들어 두 JPG와 JSON 보고서가 모두 바이트 단위로 일치함을 확인했다. 전 시설 일괄 렌더는 하지 않았다.

```sh
npm ci
npm run typecheck
node --test tests/standalone-glb-packs.test.mts
# 비교할 이전 체크아웃에는 기존 scripts와 의존성이 있어야 한다.
LEGACY_PACK_ROOT=/path/to/old/checkout node --test tests/standalone-glb-packs.test.mts
CHROMIUM=/path/to/chromium SHOT_FILTER='^cheomseongdae$' \
  node scripts/render-facility-gallery.mts . /tmp/gallery-preview
```
