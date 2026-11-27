# 경주 트윈 성능 관측기

[데스크톱 Chrome 확장 ZIP](https://github.com/hslcrb/gyeongju-digital-twin/releases/download/chrome-observer-v1.3.0/gyeongju-chrome-observer.zip) · [소스](../../tools/chrome-observer/) · [성능 이슈 양식](https://github.com/hslcrb/gyeongju-digital-twin/issues/new?template=03-performance.yml)

1. ZIP을 풀고 Chrome에서 `chrome://extensions`를 엽니다. **개발자 모드 → 압축해제된 확장 프로그램을 로드합니다**에서 `chrome-observer` 폴더를 선택합니다.
2. [경주 트윈](https://twin.gyeongju.rhee.life/)을 평소대로 열고 확장 아이콘에서 **측정 시작**을 누릅니다. 2초 준비 후 5초간 측정합니다. 카메라를 움직일 때는 팝업을 닫고 측정 후 다시 여세요. 측정 중 탭을 바꾸거나 페이지를 새로고침하면 결과를 버립니다.
3. 확장에서 측정을 끝낸 뒤 필요하면 조작을 고르고 **GitHub에서 제보 계속하기**를 누르세요. GitHub에 로그인되어 있으면 지정 양식, 아니면 GitHub 공식 로그인으로 이동합니다. GitHub가 로그인 후 같은 탭을 양식으로 돌려보내며, 측정값과 선택한 동작이 채워집니다. 로그인 중 탭을 닫았다면 확장 메뉴의 **제보 양식 다시 열기**를 사용할 수 있습니다. 숫자와 동작 선택만 이 브라우저의 확장 저장소에 최대 30분 동안 다시 열 수 있게 남고 즉시 지울 수 있습니다. 비밀번호, 인증 코드, 세션과 토큰은 확장이 읽거나 저장하지 않습니다. 공개 이슈의 최종 제출은 GitHub에서 **Create**로 확인합니다.

| 지표 | 무엇을 재나요? |
| --- | --- |
| TTFB / loadEventEnd | 탐색 시작부터 첫 응답 및 페이지 load 이벤트 완료까지. 측정할 수 없으면 표시하지 않습니다. |
| LCP | Chrome이 관측한 가장 큰 화면 요소의 표시 시점. 3D가 준비됐다는 뜻은 아닙니다. |
| 첫 지역 씬 제출 | 지역 GLB를 붙인 이후 렌더러가 첫 그림 그리기 호출을 마친 시점. 화면에 실제 표시된 GPU 프레임의 타임스탬프가 아닙니다. |
| 3D 제출 FPS / p95 | 5초간 뷰어가 제출한 프레임 수 ÷ 5, 프레임 간격의 95번째 백분위수. 뷰어가 멈춘 장면에서 그리기를 생략하면 수치가 낮을 수 있으니 성능 비교는 같은 동작으로 측정하세요. |
| 브라우저 rAF FPS / p95 | 탭의 애니메이션 콜백 간격. 3D 제출 FPS와 별개입니다. |

**제보 예시 (가상 수치):** 첫 방문, 노트북 Chrome, 1920 × 1080 CSS px, DPR 1.0. 경주시 전역 기본 장면에서 5초간 회전. TTFB 280 ms, LCP 1,880 ms, 첫 지역 씬 2,600 ms, 3D 41.8 FPS, p95 31.2 ms. 재방문도 동일 동작으로 별도 기록하면 비교하기 좋습니다.

측정은 직접 시작한 경주 트윈 탭으로 한정됩니다. 상시 사이트 권한, 쿠키·토큰 접근, 브라우저 기록 접근, 분석 서버는 없습니다. 백그라운드에서 하는 일은 공개 GitHub 릴리즈 목록을 익명으로 확인하는 것뿐입니다. 지표·화면 캡처·뷰어 주소는 그 요청에 포함되지 않으며 지표는 이슈 양식을 열 때만 전달합니다. 이슈 양식 링크는 브라우저 기록에 남을 수 있습니다.

Android/iOS용 일반 Chrome은 이 확장을 앱 안에서 실행하지 못합니다. 실제 Android의 동작을 보려면 [USB 원격 DevTools](https://developer.chrome.com/docs/devtools/remote-debugging/)로 접속해 Performance를 녹화하세요. 스크린캐스트는 프레임 측정 시 끄는 게 좋습니다. 실기기 결과와 데스크톱 에뮬레이션을 구분해서 보고해 주세요.

## 화면 캡처와 업데이트

**화면 캡처 (PNG)**를 누르면 현재 보이는 경주 트윈 탭만 Chrome의 다운로드 위치에 저장합니다. 저장 주소나 이슈 양식에는 이미지가 들어가지 않습니다. 화면에 계정·개인정보가 없는지 확인한 뒤 GitHub 양식의 참고 파일 영역에 직접 첨부하세요. 캡처하는 동안 탭이 바뀌면 저장하지 않습니다.

### 스케줄러 없이 새 버전 찾기

Chrome이 열려 있고 확장이 켜져 있으면 Chrome 알람이 약 한 시간마다 [공개 릴리즈 목록](https://github.com/hslcrb/gyeongju-digital-twin/releases)을 확인합니다. ZIP과 SHA-256 파일이 모두 있는 새 정식 버전을 찾으면 아이콘에 **NEW**가 표시되고, 팝업에 두 파일의 직접 링크가 나옵니다. 자동으로 파일을 받거나 코드를 설치하지 않습니다. 절전 모드 등에서는 Chrome이 확인을 늦출 수 있고, 별도 OS 스케줄러는 필요하지 않습니다.

**1.2.0 이하에서 처음 옮길 때:** [1.3.0 릴리즈 ZIP](https://github.com/hslcrb/gyeongju-digital-twin/releases/tag/chrome-observer-v1.3.0)을 한 번 내려받아, 기존에 등록한 같은 위치의 `chrome-observer` 폴더 내용과 옆의 `chrome-observer-updater.py`를 함께 교체하세요. 이전 도우미가 새 `alarms` 권한과 이 백그라운드 파일을 막는 것은 정상입니다. **chrome://extensions → 새로고침**을 누르고 Chrome이 요청하면 권한 변경을 승인합니다. 그 뒤에는 Chrome이 알아서 새 버전 알림을 확인합니다.

이후 같은 위치에 파일을 교체하는 Python 도우미는 선택 사항입니다. Windows에서는 `py -3 chrome-observer-updater.py --check`로 확인하고 `py -3 chrome-observer-updater.py --apply`로 적용합니다. macOS/Linux에서는 `py -3` 대신 `python3`를 사용합니다. 파일을 바꾼 뒤에는 **chrome://extensions → 새로고침**을 누릅니다. 도우미는 태그·매니페스트·경로·ZIP SHA-256을 검증하고 백업을 남기며 ZIP의 프로그램은 실행하지 않습니다.

업데이트 전 버전은 설치 폴더 옆 `.chrome-observer-previous-…/chrome-observer`에 보관됩니다. 강제 종료로 원래 폴더가 비었다면, 업데이터가 멈췄는지 확인하고 백업을 원래 경로로 되돌린 뒤 남은 `.chrome-observer-update.lock` 폴더를 제거합니다. SHA-256은 동일한 HTTPS 릴리즈에서 내려받은 파일의 무결성 확인이며 독립 서명은 아닙니다.
