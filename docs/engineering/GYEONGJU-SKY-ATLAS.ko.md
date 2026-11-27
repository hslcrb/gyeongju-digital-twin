# 경주 자연 시스템 · 예보로 바뀌는 하늘

경주 중심 위경도(35.837° N, 129.210° E)의 **시간별 예보**를 읽고, 접속 시각에 맞는 하늘을 같은 3D 장면에서 자동으로 선택한다. 메인 화면에 별도의 날씨 배너나 시간 조작 패널을 띄우지 않는다. 필요하면 기존 **자료와 모델 범위 → 하늘 미리보기**를 펼쳐 날짜·시각을 움직이거나 매직아워를 확인할 수 있다.

## 경주 예보에서 장면까지

1. Cloudflare Pages의 같은 출처 `/api/weather`가 [Open-Meteo Forecast API](https://open-meteo.com/en/docs)의 경주 4일치 시간별 WMO 날씨 코드, 구름량, 가시거리, 강수를 읽는다. 위치는 프로젝트 고정값이며 사용자 위치를 묻지 않는다. 상류 응답 캐시 45분, 브라우저 45분 재확인. 외부 요청 실패 시 최근의 유효한 예보를 사용하고, 없으면 계절·시각 계산으로 자연스럽게 동작한다. [무료 비상업 API 조건](https://open-meteo.com/en/terms) 및 데이터 출처를 문서와 사이트에 표기했다.
2. 태양 높이·방향, 저녁 지평선의 색, 별의 높이·방향은 **날짜와 경주 위경도**로 매번 계산한다. 고정된 CSS 야간 필터가 아니다. 매직아워 미리보기는 현지 일몰 계산 약 9분 전에 놓인다. 지형 뒤로 해가 숨는 정확한 순간, 달, 실측 구름 위치를 예측하는 도구는 아니다.
3. 예보를 이용해 **맑음·구름 조금·흐림·안개·비·눈·매직아워·밤** 계열을 고른다. 각 계열은 서로 다른 태양 높이·산란·회전·운량과 색 분위기를 가지는 12개 프리셋을 보유한다. 날짜가 바뀌면 같은 계열이라도 다른 프리셋으로 순환한다. 가시거리·강수는 안개와 외장 재질의 거칠기에 반영하고, 구름이 많을수록 별빛은 줄어든다. 비·눈의 입자나 쌓이는 양은 아직 재현하지 않는다.

## 96개 Blender 월드와 실제 렌더

- [편집 가능한 Blender 월드 라이브러리](../../models/gyeongju-weather-worlds.blend): 8계열 × 12장면, 총 96개. 하늘 파노라마 4장을 내부에 넣었으며 이름은 예를 들어 `clear-01`, `golden-12`다. Blender에서는 같은 카탈로그를 Nishita와 사진 노드에 연결하고, 웹에서는 Three.js에서 대응하는 값을 사용한다. 웹이 Blender 렌더의 픽셀을 그대로 재생하는 방식은 아니다.
- [맑음 12종·매직아워 12종 실제 Cycles 렌더](../renders/sky-atlas-clear-golden.jpg) · [나머지 72종 실제 Cycles 렌더](../renders/sky-atlas-weather.jpg)
- 촬영 파노라마: [맑음](https://polyhaven.com/a/kloofendal_43d_clear_puresky), [부분 구름](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky), [흐림](https://polyhaven.com/a/kloofendal_overcast_puresky), [밤](https://polyhaven.com/a/moonless_golf). Greg Zaal·Jarod Guest / Poly Haven CC0. 실제 촬영 구름 이미지지만 경주에서 촬영한 하늘이라는 뜻은 아니다. 야간 촬영물은 별이 보이지 않을 정도로 흐리고 천정 색감만 가져오며, 별 위치는 경주에서 다시 계산한다. 회전과 정규화는 [공유 프리셋](../../src/gyeongju-sky-presets.json)으로 재현한다.

```sh
python scripts/sky-presets.py
blender -b --python-exit-code 1 -P scripts/build-gyeongju-sky-lab.py -- out/sky-lab --render
node --test tests/street-astronomy.test.mts tests/street-weather.test.mts
npm run build
```

## 보고용 렌더 모아보기

![맑음 12종과 매직아워 12종의 실제 Blender 렌더 비교표](../renders/sky-atlas-clear-golden.jpg)

![구름 조금, 흐림, 안개, 비, 눈, 밤 각 12종의 실제 Blender 렌더 비교표](../renders/sky-atlas-weather.jpg)

## 같은 밤의 안개·비·눈을 구분하기

밤의 천체 계산과 야간 프리셋은 유지한다. 예전에는 밤 계열을 선택한 뒤 강수와 가시거리와 무관하게 하늘을 거의 같은 밝기로 그렸다. 이제 같은 구름량이어도 WMO 코드, 강수, 가시거리가 밤의 지평선 산란·별빛 감쇠·선택 장소의 공기 깊이를 바꾼다. 천체 방향과 시각, 96개 프리셋, 구름 회전, 기존 지형은 유지한다. 얇은 영향은 황혼에 서서히 들어오며 전역 카메라의 근거리 안개에는 기존 상한이 있다. 관측 시정이나 실시간 별 가림을 검증한 모델은 아니다. 비·눈 알갱이나 적설도 추가하지 않는다.

같은 11월 26일 22:00 KST, 같은 카메라, 같은 야간 11번으로 고정해 구름량 4%에 맑음 / 짙은 안개 / 강한 비 / 눈 예보 응답을 각각 넣었다. 900·390px 실제 Chromium에서 별 투과 계수는 **1.000 / 0.037 / 0.240 / 0.747**로 나타났으며 표면 주변 안개 값도 달랐다. 변경 전후 맑은 밤의 900px 검수 영역(600×650)은 **달라진 픽셀 0개**였다. 짙은 안개·비·눈은 각각 다른 새 픽셀을 만들었다. 아래는 라이브 날씨 관측이 아니라 회귀용 입력이다.

![같은 카메라·날짜의 네 예보 샘플에서 본 실제 Chromium 밤하늘](../renders/night-weather-browser-comparison.jpg)

[Blender 광학 비교 원본](../../models/gyeongju-night-optical-lab.blend)도 야간 11번 프리셋을 복사한 편집 장면 네 개로 만들었다. 네 월드의 광학 계수는 웹 코드에서 내보낸 동일 예제다. Cycles 비교본은 하늘 재질을 검토한다. 웹에서 실시간 계산하는 실제 천체 위치와 장소 안개는 이 별도 비교 파일의 기능이 아니다. 기존 96개 프리셋 원본은 수정하지 않았다.

![Blender 실제 Cycles 네 장면의 밤빛 비교](../renders/night-weather-blender-comparison.jpg)

```sh
mkdir -p out
node scripts/export-night-optics.mjs > out/night-optics.json
blender -b --python-exit-code 1 -P scripts/build-night-optical-lab.blender.py -- models/gyeongju-weather-worlds.blend out/night-optics.json out/gyeongju-night-optical-lab.blend --render
node --test tests/night-weather-optics.test.mts tests/street-weather.test.mts tests/street-astronomy.test.mts
npm run build
# Playwright와 Chromium이 설치된 환경의 실제 렌더 검수
node tests/browser-night-weather.ts
```
