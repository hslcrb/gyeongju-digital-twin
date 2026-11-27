# Chromium 검수 코드의 TypeScript 이관

브라우저 러너·측정 코드 55개를 TypeScript로 옮겼다. WebGL 검수 HTML 7개는 페이지 이름과 기존 쿼리를 유지하고 안의 인라인 모듈을 각각 TypeScript로 분리했다. 뷰어에 표시되는 모델과 UI는 이 변경의 대상이 아니다. 문서에 있는 실행 경로는 이관 후 .ts를 쓴다.

- Playwright는 playwright-core의 Browser/Page/CDPSession 계약으로 타이핑했다. 기존 환경 변수로 브라우저 패키지 구현을 바꿀 수 있다. Chromium은 CHROMIUM 또는 러너별 기존 CHROMIUM_BIN을 지정한다.
- Chromium DevTools를 직접 쓰는 검수에는 공통 WebSocket 전송 모듈을 만들었다. JSON 경계의 이벤트와 스크린샷 구조를 확인한다. 평가 결과 계약은 호출 지점에서 지정하며, 자신이 소유하는 WebGL fixture의 결과는 해당 TypeScript 함수의 반환 형식에서 가져온다. 수치 비교와 브라우저 클릭 조건, 로컬 모델 조건은 유지했다.
- TypeScript는 Node.js 24 이상에서 직접 실행한다. 브라우저 HTML은 외부 파일의 TypeScript를 변환할 수 있는 Vite로 서빙한다. 브라우저 검수용 설정은 앱 타입 검사와 별도로 실행한다.
- 브라우저 안에서 실행할 DevTools 평가식은 프로토콜에 전달하는 문자열이다. HTML에 실행 가능한 인라인 JS 모듈을 숨기거나 타입 검사를 끈 것이 아니다. GLSL과 import map도 JavaScript 소스 이관의 대상이 아니다.
- 숲 비교의 과거 릴리스 소스·일부 증명용 데이터는 검수자 입력이라 운영 빌드에 넣지 않았다. 모든 하네스를 실기기 또는 운영 Cloudflare에서 다시 실행했다는 뜻은 아니다.

## 재현 및 확인

    npx tsc -p tsconfig.browser.json
    CHROMIUM=/path/to/chromium node tests/measure-spatial-aa.ts
    GJ_DOCK_URL=http://127.0.0.1:5202/ CHROMIUM=/path/to/chromium node scripts/smoke-mobile-dock.ts

- TypeScript 5.9 strict/noEmit 검사가 오류 없이 완료됐다. 타입 검사 제외 주석으로 문제를 숨기지 않았다.
- Chromium SwiftShader에서 분리된 공간 AA TypeScript fixture를 DPR 1과 2로 실제 실행했다. 평면 복사, 크로마 에지, 크기 변경, WebGL 컨텍스트 복구 검사를 통과했다.
- 로컬 프로덕션 빌드로 동작한 모바일 도크 테스트는 세로 390×844, 가로 844×390에서 실제 터치 스와이프 및 장소·비행·보행 전환, Chrome safe-area, 데스크톱 1280×800 사이드바를 통과했다.
