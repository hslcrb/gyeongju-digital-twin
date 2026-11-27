# v0.2.0: 엄격한 TypeScript 전환 및 성능 검수

앱 원본과 Pages 함수에는 자체 JavaScript가 없다. `v0.2.0`은 여기에 더해 빌드 검증, 오프라인 지형·GLB 도구, 테스트까지 검수하면서 옮긴 릴리즈다. 이미 검증하지 않은 레거시 코드를 단순히 확장자만 바꾸거나 `@ts-nocheck`로 숨기지 않았다.

| 기준 커밋에서 옮긴 프로젝트 자체 JavaScript 원본 | 수 |
| --- | ---: |
| Vite 빌드 조건 20, 지형 추출 28, 나머지 오프라인 도구 76 | 124 |
| Node 실행 테스트 파일 | 98 |
| 브라우저 실행·측정 도구 | 55 |
| WebGL 비교 장면 JavaScript | 4 |
| **전환된 JavaScript 원본** | **281** |

별도로 HTML 인라인 모듈 7개를 타입이 있는 모듈로 분리했다. 기존 호환 코드 중 아직 전환하지 않은 것은 **스크립트 22개·테스트/보조 도구 108개**이며, 남은 테스트도 실행한다. Basis Transcoder 배포본과 Vite가 생성한 브라우저 JavaScript는 프로젝트가 편집하는 원본이 아니어서 변환 대상이 아니다. 관련 원본과 재사용 조건은 [데이터 출처](../data/DATA-PROVENANCE.ko.md)에 있다.

```mermaid
flowchart LR
  A["앱 · Pages 함수"] --> E["strict 타입 검사"]
  B["Vite · 지오메트리 도구"] --> E
  C["Node 테스트 · 브라우저 계측"] --> E
  E --> F["실제 GLB 및 원본 출력과 회귀 대조"]
  F --> G["Vite 생산 빌드와 릴리즈"]
  D["남아 있는 .mjs 테스트"] --> F
```

## 실행과 검증 범위

Node.js **22.18 이상**과 잠긴 npm 의존성을 사용한다. Node가 타입 표기를 제거해 실행하는 것과 TypeScript가 타입을 검사하는 것은 별개다. 프로젝트는 `npm run typecheck`로 먼저 검사한다. 테스트와 오프라인 도구는 런타임 변환 없이도 해석되는 TypeScript 문법으로 제한한다.

```bash
npm ci
npm run typecheck
npm test
npm run build
```

- Vite 검증 도구만 바꾼 격리 빌드에서는 공통 산출물 **196개**의 바이트가 같았다. 이 결과는 이후 최적화 때문에 달라지는 최종 메인 번들까지 같다는 뜻이 아니다.
- 28개 지형 추출, 37개 검사/표본 도구, 다른 추출기 5개의 결과를 기존 도구와 비교했다. Meshopt 포장법 20개는 유형별 고정 검증 입력과 일부 실제 자산에 적용했다. 공개 시설·검수용 GLB 또는 Blender 메시를 이번 릴리즈에서 교체하지 않았다.
- 브라우저 전환은 선택형 안티앨리어싱과 모바일 메뉴를 실제 Chromium에서 각각 다시 확인했다. 모든 선택형 브라우저 하네스를 한꺼번에 재실행한 것은 아니다.
- 최적화의 비교는 [식생 LOD](PAIRED-LOD-DISTANCES.ko.md)와 [장소 메뉴](PLACE-MENU-PERFORMANCE.ko.md)에 분리했다. 화면이 같은지, 어느 연산이 줄었는지, 측정으로 주장할 수 없는 범위를 각 문서에서 확인할 수 있다.

[개발기](../devlog/DEVLOG.ko.md) · [브라우저 검수 코드를 옮긴 방법](BROWSER-TYPESCRIPT.ko.md) · [오프라인 도구](STANDALONE-TOOLS-TYPESCRIPT.ko.md) · [스틸컷 사진첩](../photo-gallery/STILL-PHOTO-GALLERY.ko.md)

## 2026-11-27★ · 후속 전환 40개
위 표는 v0.2.0 공개 당시의 기준이다. 그 뒤 [Blender 재조립 7개](https://github.com/hslcrb/gyeongju-digital-twin/pull/133), [계측·증빙 9개](https://github.com/hslcrb/gyeongju-digital-twin/pull/134), [지형·시설·열차 검증 24개](https://github.com/hslcrb/gyeongju-digital-twin/pull/135)를 현재 프로젝트의 엄격 타입 검사에 추가했다. 같은 비교 기준에서 누적 **321/411개**를 전환했다. 남은 자체 JavaScript는 **90개**(스크립트 6개와 테스트·도우미 84개)다. 외부 Basis 트랜스코더는 이 수치와 별도로 원본을 유지한다. [남은 파일 목록](measurements/remaining-javascript.tsv).

Node 통합 테스트 **561/561**과 기존 설정으로 Vite 생산 번들을 검증했다. 형상이 같은지 확인한 5개 성능 PR의 수치와 실험 범위는 [개발기](../devlog/DEVLOG.ko.md)에 기록했다. 전체 사이트 속도나 실기기 FPS 수치로 환산하지 않는다.
