# 경주 자연 시스템 · 예보로 바뀌는 하늘

경주 중심 위경도(35.837° N, 129.210° E)의 **시간별 예보**를 읽고, 접속 시각에 맞는 하늘을 같은 3D 장면에서 자동으로 선택한다. 메인 화면에 별도의 날씨 배너나 시간 조작 패널을 띄우지 않는다. 필요하면 기존 **자료와 모델 범위 → 하늘 미리보기**를 펼쳐 날짜·시각을 움직이거나 매직아워를 확인할 수 있다.

## 경주 예보에서 장면까지

1. Cloudflare Pages의 같은 출처 `/api/weather`가 [Open-Meteo Forecast API](https://open-meteo.com/en/docs)의 경주 4일치 시간별 WMO 날씨 코드, 구름량, 가시거리, 강수를 읽는다. 위치는 프로젝트 고정값이며 사용자 위치를 묻지 않는다. 상류 응답 캐시 45분, 브라우저 45분 재확인. 외부 요청 실패 시 최근의 유효한 예보를 사용하고, 없으면 계절·시각 계산으로 자연스럽게 동작한다. [무료 비상업 API 조건](https://open-meteo.com/en/terms) 및 데이터 출처를 문서와 사이트에 표기했다.
2. 태양 높이·방향, 저녁 지평선의 색, 별의 높이·방향은 **날짜와 경주 위경도**로 매번 계산한다. 고정된 CSS 야간 필터가 아니다. 매직아워 미리보기는 현지 일몰 계산 약 9분 전에 놓인다. 지형 뒤로 해가 숨는 정확한 순간, 달, 실측 구름 위치를 예측하는 도구는 아니다.
3. 예보를 이용해 **맑음·구름 조금·흐림·안개·비·눈·매직아워·밤** 계열을 고른다. 각 계열은 서로 다른 태양 높이·산란·회전·운량과 색 분위기를 가지는 12개 프리셋을 보유한다. 날짜가 바뀌면 같은 계열이라도 다른 프리셋으로 순환한다. 가시거리·강수는 안개와 외장 재질의 거칠기에 반영하고, 구름이 많을수록 별빛은 줄어든다. 비·눈의 입자나 쌓이는 양은 아직 재현하지 않는다.

## 96개 Blender 월드와 실제 렌더

- [편집 가능한 Blender 월드 라이브러리](../models/gyeongju-weather-worlds.blend): 8계열 × 12장면, 총 96개. 하늘 파노라마 4장을 내부에 넣었으며 이름은 예를 들어 `clear-01`, `golden-12`다. Blender에서는 같은 카탈로그를 Nishita와 사진 노드에 연결하고, 웹에서는 Three.js에서 대응하는 값을 사용한다. 웹이 Blender 렌더의 픽셀을 그대로 재생하는 방식은 아니다.
- [맑음 12종·매직아워 12종 실제 Cycles 렌더](renders/sky-atlas-clear-golden.jpg) · [나머지 72종 실제 Cycles 렌더](renders/sky-atlas-weather.jpg)
- 촬영 파노라마: [맑음](https://polyhaven.com/a/kloofendal_43d_clear_puresky), [부분 구름](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky), [흐림](https://polyhaven.com/a/kloofendal_overcast_puresky), [밤](https://polyhaven.com/a/moonless_golf). Greg Zaal·Jarod Guest / Poly Haven CC0. 실제 촬영 구름 이미지지만 경주에서 촬영한 하늘이라는 뜻은 아니다. 야간 촬영물은 별이 보이지 않을 정도로 흐리고 천정 색감만 가져오며, 별 위치는 경주에서 다시 계산한다. 회전과 정규화는 [공유 프리셋](../src/gyeongju-sky-presets.json)으로 재현한다.

```sh
python scripts/sky-presets.py
blender -b --python-exit-code 1 -P scripts/build-gyeongju-sky-lab.py -- out/sky-lab --render
node --test tests/street-astronomy.test.mjs tests/street-weather.test.mjs
npm run build
```

## 보고용 렌더 모아보기

![맑음 12종과 매직아워 12종의 실제 Blender 렌더 비교표](renders/sky-atlas-clear-golden.jpg)

![구름 조금, 흐림, 안개, 비, 눈, 밤 각 12종의 실제 Blender 렌더 비교표](renders/sky-atlas-weather.jpg)
