# 경주 디지털 트윈
**경주의 골목에서 동해의 물가까지. 직접 걸어보고, 위로 올라가고, 다시 돌아오는 지도.**

공개 지도와 지형 자료에 Blender로 만든 건물·길·숲·수면을 얹은 비공식 3D 경주입니다. 경주의 모습을 기억하고 살펴보는 데 쓰는 작업이며, 실제 측량 자료나 시설 이용 안내가 아닙니다. 건물과 시설은 확인되는 범위부터 만들고 있습니다.

[경주 열기](https://twin.gyeongju.rhee.life/) · [스틸컷 사진첩](docs/STILL-PHOTO-GALLERY.ko.md) · [데이터·건축물대장 확인 범위](docs/DATA-PROVENANCE.ko.md) · [장소 제안·오류 접수](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose) · [Blender 다운로드 안내](docs/BLENDER-DOWNLOAD.ko.md) · [문서 전체 길잡이](docs/README.md)

![황리단길과 대릉원의 지붕, 골목과 녹지를 담은 Blender 조감](docs/renders/gyeongju-hwangridan.jpg)

## 어디서 시작하면 좋을까요?

| 보고 싶은 곳 | 열어 보기 | 모델과 검수 |
| --- | --- | --- |
| 대릉원 | [봉분과 산책로](https://twin.gyeongju.rhee.life/?place=daereungwon) | [천마총 외부](docs/CHEONMACHONG-PORTAL.ko.md) · [봉분·탐방로](docs/DAEREUNGWON-EXTERIOR.ko.md) · [돌담](docs/DAEREUNGWON-STONEWALL.ko.md) |
| 감포 | [송대말 갯바위](https://twin.gyeongju.rhee.life/?place=songdaemal-rock-shore) · [전촌솔밭해변](https://twin.gyeongju.rhee.life/?place=gampo-jeonchon-beach) | [송대말 암반과 너울](docs/SONGDAEMAL-INTERTIDAL.ko.md) · [해안 지형](docs/GAMPO-NATURE.ko.md) · [해안 너울과 쇄파](docs/GAMPO-BREAKERS.ko.md) |
| 보문호 | [보문호 북안](https://twin.gyeongju.rhee.life/?place=bomun-north-shore) | [물결·호안·카메라](docs/BOMUN-WATER.ko.md) · [물속 나무 수정](docs/FOREST-FRESHWATER.ko.md) |
| 근화여중 | [본관 외관과 근거](docs/GEUNHWA-MIDDLE-EXTERIOR.ko.md) | [운동장 북쪽 확인 구간](docs/GEUNHWA-EARTH-FIELD.ko.md) · [주변 지형](docs/GEUNHWA-GRADE.ko.md). 운동장 전체를 재현한 것은 아닙니다. |
| 경주시청과 고속도로 | [시청 앞마당·공영주차장](https://twin.gyeongju.rhee.life/?place=cityhall-public-parking) | [시청 전후](docs/GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.ko.md) · [고속국도 1·20·65](docs/EXPRESSWAY-FURNITURE.ko.md) |

**PC**에서는 `G`로 보행, `F`로 자유비행, `W/A/S/D`로 이동합니다. 비행 중 `Q/E`로 높이를 바꿉니다. **휴대폰**에서는 보행·비행 버튼과 이동 패드를 씁니다. **하단 장소 메뉴를 좌우로 밀고** 경계·시간 설정은 도구에서 엽니다. [모바일 세로·가로 조작](docs/MOBILE-PLACE-DOCK.ko.md). [전체 조작과 통과 불가 조건](docs/WALK-AND-FLIGHT.ko.md). 뷰어와 [GitHub 저장소](https://github.com/hslcrb/gyeongju-digital-twin)는 로그인 없이 열 수 있습니다. 뷰어의 PC 사이드바 또는 모바일 **도구 → 오픈소스 저장소 보기**에서 소스와 문서로 이동합니다.

## 리마인(REMINE) 여러분께

리센느(RESCENE)를 응원하는 리마인 여러분, 환영합니다. 경주가 낯설다면 **대릉원 산책로 → 황리단길 골목 → 감포 해안** 순서로, 보고 싶은 곳부터 천천히 둘러보세요. 코드를 몰라도 “이 풍경을 더 보고 싶어요”, “제가 기억하는 길과 이 부분이 달라요” 같은 한 줄이 장면을 다듬는 데 도움이 됩니다.

팬이 직접 만드는 비공식 작업입니다. 리센느, 소속사, 공식 팬클럽 또는 경주시가 운영하거나 후원하는 프로젝트가 아닙니다. [REMINE 공식 명칭 확인](https://artist.mnetplus.world/main/stg/rescene-official/contents/67fc67ab205cc42cacb7f636).

## 의견 보내기: 코드는 필요 없습니다

[새 이슈 열기](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose) → **장소·시설 구현 요청** 또는 **오류·화면·사용 의견** → 장소와 원하는 변화, 혹은 지금 보이는 문제를 작성 → **Submit new issue**. 같은 주제가 이미 있으면 기존 글에 보탤 수 있습니다. 공개 지도 링크나 공유 가능한 스크린샷은 선택입니다. 토큰이 붙은 주소나 타인의 개인정보는 올리지 마세요.

**현재 외부 기여는 Issues만 받습니다. 외부 Pull Request(PR)는 접수하지 않습니다.** 종료일은 정하지 않았으며, 제출이 구현이나 일정을 확정하지는 않습니다. [초보자용 입력 예시와 제출 순서](CONTRIBUTING.md) · [English contribution guide](CONTRIBUTING.en.md)

## 어떻게 만들었나요?

```mermaid
flowchart LR
  A["공개 지도·지형·현장 참조"] --> B["Blender: 지형·시설·수면을 편집 가능한 메시로"]
  B --> C["GLB: 브라우저용 파일로 내보내기"]
  C --> D["같은 원점에서 불러오고 반복 형상은 인스턴싱"]
  D --> E["깊이·조명·물결·에지 처리"]
  E --> F["보행과 비행으로 실제 화면 검수"]
```

- **편집 원본과 화면용 파일:** `.blend`는 수정할 원본이고, GLB는 브라우저에 전달할 지오메트리입니다. [단일 기준 월드](models/gyeongju-world.blend)와 지역별 후속 모델의 역할은 다릅니다. [어떤 파일을 열지 보기](docs/BLENDER-DOWNLOAD.ko.md).
- **반복 지오메트리:** 숲처럼 같은 메시를 반복하는 곳에서는 배치를 한꺼번에 GPU로 전달합니다. [숲 인스턴싱 전후](docs/GPU-INSTANCING-PAIRED-FOREST.ko.md).
- **물과 계단 현상:** 해안의 너울·포말과 호수의 잔물결은 별개입니다. 웹 기본 경계 처리(MSAA)를 유지하고, `?aa=edge`는 선택형 공간 보강입니다. [물과 화면 검수 길잡이](docs/TECHNIQUES.ko.md).
- **모바일 렌더:** 고밀도 터치 기기는 카메라 이동 중에만 픽셀을 줄이고 멈추면 복원합니다. [실험 결과와 한계](docs/MOBILE-MOTION-RESOLUTION.ko.md).
- **직접 실행:** 저장소 접근 권한이 있다면 `npm ci && npm test && npm run build`로 확인한 다음 `npm run dev`로 탐색할 수 있습니다.

[시설 낮·밤 렌더 갤러리](docs/FACILITY-DAY-NIGHT-GALLERY.ko.md) · [주제별 이전 렌더와 장면 기록](docs/TOUR-AND-RENDERS.ko.md) · 개발기 [한국어](docs/DEVLOG.ko.md) / [English](docs/DEVLOG.en.md) · [출처](docs/SOURCES.ko.md)
