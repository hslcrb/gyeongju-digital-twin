# 자주 묻는 질문

한국어 · [English](FAQ.en.md) · [日本語](FAQ.ja.md) · [문서 길잡이](../README.md)

## 누가, 어떻게 만들었나요?

이호세가 기획하고 ChatGPT의 Dots를 활용해 만들었습니다. Dots를 코드 작성, 자료 정리, 모델 검수와 스틸컷 촬영 등에 활용했습니다. OpenAI의 공식 프로젝트나 경주시와의 협업은 아닙니다. 작업 과정과 검증 범위는 [개발기](../devlog/DEVLOG.ko.md)에 남깁니다.

## 이건 경주시 공식 서비스인가요?

아닙니다. 공개 지도와 지형 자료에 Blender 모델을 얹은 비공식 프로젝트입니다. 장면은 경주의 장소를 기억하고 둘러보기 위한 것으로, 현장 안내·측량 자료가 아닙니다. 경주시, 리센느(RESCENE), 소속사 및 공식 팬클럽과 무관합니다.

## 로그인이나 설치가 필요한가요?

[웹 뷰어](https://twin.gyeongju.rhee.life/)와 [GitHub 저장소](https://github.com/hslcrb/gyeongju-digital-twin)는 로그인 없이 열립니다. 뷰어를 보는 데 별도 앱은 필요 없습니다. GitHub에 이슈를 등록하려면 GitHub 계정이 필요합니다.

## 첫 방문이라면 어디부터 보면 좋을까요?

[황리단길](https://twin.gyeongju.rhee.life/?place=hwangridan)에서 낮은 지붕이 이어지는 골목을 보고, [대릉원](https://twin.gyeongju.rhee.life/?place=daereungwon)을 거쳐 [송대말 갯바위](https://twin.gyeongju.rhee.life/?place=songdaemal-rock-shore)로 가보세요. 3D가 느리거나 사진만 보고 싶다면 [스틸컷 모음](../photo-gallery/STILL-PHOTO-GALLERY.ko.md)이 더 편합니다.

## 컴퓨터와 휴대폰에서 어떻게 움직이나요?

PC는 드래그로 회전하고, 휠로 확대합니다. `G`는 보행, `F`는 자유비행, `W/A/S/D`는 이동, 비행 중 `Q/E`는 고도 조절입니다. `I`는 **장면만 보기**입니다. 휴대폰은 하단 장소 목록을 좌우로 밀고, 지도 위의 보행·비행 버튼과 이동 패드를 씁니다. 경계나 시각 옵션은 **도구**에서 찾을 수 있습니다. 모든 건물 안을 걸을 수 있는 것은 아닙니다. [보행·비행](WALK-AND-FLIGHT.ko.md) · [모바일 조작](MOBILE-PLACE-DOCK.ko.md)

## 낮, 밤, 날씨를 바꿀 수 있나요?

**자료와 모델 범위 → 하늘 미리보기**에서 밤, 매직아워 또는 경주 기준 날짜와 시각을 선택합니다. 모바일에서는 먼저 **도구**를 엽니다. 예보에 맞는 하늘을 고르지만 관측 카메라 실시간 영상은 아닙니다. 사진첩의 낮·밤 비교는 같은 카메라에서 찍은 렌더입니다. [날씨·조명 기법](../engineering/TECHNIQUES.ko.md)

## 건축물대장을 내려받아 전수 반영했나요?

아닙니다. 공식 건축물대장 원자료와 경북 통합 건물 SHP는 아직 대조해 반영하지 못했습니다. OpenStreetMap 외곽, 공개 목록, 지형, 별도 현장 참고 자료는 각각 다른 근거입니다. 모델에서 세부 외관·높이·시설 여부가 실제와 다를 수 있습니다. [파일별 출처와 미확보 자료](../data/DATA-PROVENANCE.ko.md)

## 화면이 느리거나 어떤 모델이 아직 안 보이면요?

처음에는 3D 자산을 내려받으니 잠시 기다려 보세요. 같은 장소에서 반복되면 다른 브라우저에서도 열어 보고, 기기·브라우저·장소 링크와 언제부터 달라지는지 이슈에 적어주세요. 실제 기기마다 성능이 다릅니다. 3D가 열리지 않으면 [사진첩](../photo-gallery/STILL-PHOTO-GALLERY.ko.md)을 바로 볼 수 있습니다.

## Blender 파일과 GLB는 어떻게 다르나요?

`.blend`는 Blender 편집 원본, GLB는 브라우저용 메시입니다. [Blender 원본 묶음](https://github.com/hslcrb/gyeongju-digital-twin/releases/tag/blender-2026.11.27)은 배포 당시 편집 자산을 모은 릴리즈이지 매 커밋의 자동 미러가 아닙니다. [다운로드와 모델 구분](BLENDER-DOWNLOAD.ko.md)

## 사진이 실제 거리 사진인가요? 그대로 다시 써도 되나요?

아닙니다. 사진첩은 웹 뷰어에서 찍은 정지 화면과 Blender의 렌더를 모은 것입니다. 공개 열람은 모든 자료의 재배포 허락과 별개입니다. 원자료·외부 에셋 사용 규칙은 [출처 문서](../data/SOURCES.ko.md)에서 각각 확인하세요.

## 요청이나 오타를 어디에 남기나요?

[GitHub 이슈](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose)에서 **장소·시설 구현 요청** 또는 **오류·화면·사용 의견**을 골라 주세요. 구현 지점, 상황, 기대와 실제의 차이를 적으면 됩니다. 현재는 GitHub 이슈로만 제보를 받습니다. 외부 풀 리퀘스트(PR)는 받지 않습니다. [자세한 제출 방법](../../CONTRIBUTING.md)
