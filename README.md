# 경주 디지털 트윈

경주시 행정 경계의 산지·도심·동해안을 한 Blender 장면에서 탐색하는 비공식 디지털 트윈. 황리단길은 공개 지도에 있는 건물 윤곽과 골목부터, 경주 요금소는 기와를 얹은 관문 외관부터 시작했다.

| 경주시 전역 | 황리단길 · 대릉원 | 경주 요금소 |
| --- | --- | --- |
| ![경주시 전역 Blender 조감](docs/renders/gyeongju-overview.jpg) | ![황리단길 Blender 조감](docs/renders/gyeongju-hwangridan.jpg) | ![경주 요금소 Blender 조감](docs/renders/gyeongju-toll.jpg) |

- [상세 개발기](docs/DEVLOG.ko.md) · [작업 계획](docs/PLAN.ko.md) · [출처와 재생성](docs/SOURCES.ko.md)
- **최신 통합 편집 원본**: 아래 명령으로 복원하는 `out/gyeongju-world.blend` 한 파일. `models/gyeongju.blend`는 초기 광역 원본이며, `assets/`의 GLB는 웹 배치용이다.
- `npm ci && npm test && npm run build` 후 `npm run dev`로 로컬에서 볼 수 있다. 별도의 런타임 지도 서버나 외부 폰트·지도 API는 없다.
- 운영 주소는 `twin.gyeongju.rhee.life`. 공개 배포가 아닌 Cloudflare Access 제한 운영을 기준으로 한다.

범위: 시 전체의 표고와 경계, 공개 OSM 스냅샷의 적용 대상 도로 전부와 주요 철도, 황리단길 주변 외곽, 일부 대표 시설의 개념 모델 및 위치. 실제 건물 및 실내 전수 재현, 측량, 교통 안내, 시설 운영 정보, 실제 지붕·표지·도로 폭의 실측을 뜻하지 않는다.

- 교육시설 외관: [근화여중 본관 Blender 원본·스틸·검증 기록](docs/GEUNHWA-MIDDLE-EXTERIOR.ko.md).

- 한 좌표계에서 탐색: [연속 장면의 합성, 재생성 및 편집용 Blender 명령](docs/CONTINUOUS-WORLD.ko.md).

- 추가 자료: [경주시 OSM 도로·차선·조명과 Blender 원본](docs/ROADS.ko.md) · [황리단길 3곳의 실제 사진 기반 상점 외관](docs/HWANGRIDAN-STREETFRONTS.ko.md) · [경주월드·드라켄과 무궁화호 탑승](docs/GYEONGJU-WORLD.ko.md).


## 통합 Blender 한 파일 열기

GitHub에는 검증 가능한 이진 조각을 보관한다. 아래 명령은 각 조각과 전체 SHA-256을 검사한 뒤 실제 Blender 파일 하나를 만든다. 결과 파일에는 경주시 지형·도로·건물, 황리단길 상점, 경주월드·드라켄과 무궁화호 주행 애니메이션이 함께 들어 있다. 외부 GLB나 다른 `.blend`를 따로 열 필요가 없다.

```sh
python scripts/reassemble-world-blend.py out/gyeongju-world.blend
blender --background out/gyeongju-world.blend --python-exit-code 1 --python scripts/check-world-blend.py
blender out/gyeongju-world.blend
```

두 번째 명령은 주요 컬렉션, 외부 파일 의존성, 드라켄 상세 메시와 양쪽 차량의 출발 및 동일 승강장 복귀를 확인한다. [통합 원본의 해시·조각 목록](models/world-source/manifest.json) · [드라켄 최신 외관](docs/DRAKEN-EXTERIOR.ko.md).
