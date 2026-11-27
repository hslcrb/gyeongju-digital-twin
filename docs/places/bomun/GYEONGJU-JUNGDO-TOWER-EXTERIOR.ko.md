# 황룡원 중도타워의 현존 공개 외관

**경주시 신평동 엑스포로 40**의 현존 중도타워만 구현했다. 이 건물은 황룡사 옛 구층목탑의 모습을 현대적으로 해석해 2016년 공개된 건물이다. 경주엑스포대공원의 음각형 **경주타워**, 별도 연수동, 황룡사지 현존 유구, 황룡사 역사문화관 또는 신라 시대의 사라진 실물 탑이 아니다. 실내, 상업 운영, 구내 동선·출입, 원본 로고나 외부 시설 전체는 모델링하지 않았다. 내부가 보이지 않는 폐쇄형 창 외피다.

## 무엇을 확인했나

- [한국관광공사 코리아 유니크 베뉴](https://k-mice.visitkorea.or.kr/uniquevenue/main/sub.kto?lang=ko&uvid=36), [대한민국 구석구석 황룡원](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=8f73bbe8-db0f-4dfc-8abd-1a5ea0bb0c5b): 주소와 대상 확인 및 공식 공개 외관 사진.
- [경주시 포토갤러리 2026-04-04 중도탑](https://gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1650&parm_bod_uid=317405&step=258): 선명한 층간 금빛 띠, 황금 상륜부와 굽은 처마 끝 등 외관 교차 확인. 원본 사진·항공 타일은 새 메시의 참고만 했고 배포하지 않는다.
- [OpenStreetMap W566064600 v3](https://www.openstreetmap.org/way/566064600), [명칭 점 N12905895387](https://www.openstreetmap.org/node/12905895387), [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9): 4점 약 26.55×26.28m 기단 지리 위치·기울기 확인. 이름이 황룡원인 별도 [연수동 W566064596](https://www.openstreetmap.org/way/566064596), 별도 [경주타워 W566064609](https://www.openstreetmap.org/way/566064609)를 제외했다. 항공 영상은 높은 탑에서 나타나는 원근 위치 이동을 그대로 평면처럼 삼지 않고, 기단 및 지붕 방향 확인에 사용했다.
- [2016 공개 보도](https://www.yna.co.kr/view/AKR20160706128600053)와 [높이 구분 보도](https://www.kookje.co.kr/news2011/asp/newsbody.asp?code=050&key=20160716.22011190746)에서 공개된 약 68m 탑신·85m 상륜부 포함 높이를 재현 기준으로 사용했다. 9개 처마의 중간 높이와 곡률, 기와 굵기, 공포와 금색 부재 및 외부 창 등은 사진을 해석한 모델이며 현장 실측이나 원 도면 복제가 아니다.
- 배포와 동일한 지역 `gyeongju.glb`의 실제 Copernicus DSM 삼각형 두 면으로 기단 각 꼭짓점 지면을 읽고, 지형 틈을 막기 위해 수직 석단을 0.25m만 아래 시작했다. 지역 GLB Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`; 중심 표시 높이 222.25377m. 주변 경사는 3D 장면 높이이며 현장 실측 표고가 아니다. 지형·충돌 규칙 변경은 없다.
- 포함한 범위를 여유 있게 크게 잡은 지역 경계와 비교했을 때 기존 개별 모델까지 이격 하한은 경주타워 461m, HICO 212m, 보문정 481m, 솔거미술관 675m, 경주월드 모델 경계 448m, 황룡사지 5.1km 이상이다. 도시 프록시 수정이나 마스크가 없다. Blender에만 배경과 두 각도의 렌더용 광원을 두었다.

## 조형과 확인

화강석 기단·외부 낮은 석난간, 9층의 탄젠셜 곡면 기와와 용마루 및 외피층마다 목재 기둥, 겹 공포, 실제 세분화한 서까래 단부, 2~9층의 금빛 외부 띠, 상륜부를 메시로 제작했다. Blender 원본은 외피 층별 컬렉션 9개, 기단, 상륜부와 렌더 컨텍스트로 분리돼 있다. 모바일·웹용은 형상 및 재질을 보존하며 Meshopt 압축과 재질별 결합으로 캐시 비용과 드로우 수를 줄였다. 원본 197 드로우를 24로 묶었고 265,842 삼각형은 유지한다. 웹 3,032,352바이트, 사진·래스터 텍스처·장면 조명 0개. 기존 앱의 선택 및 근접 스트리밍을 사용한다.

```sh
python scripts/derive-jungdo-tower.py jungdo.osm data/gyeongju-jungdo-tower-exterior.json
node scripts/inspect-jungdo-tower-context.ts assets data/gyeongju-jungdo-tower-context.json
python scripts/prepare-jungdo-tower-place.py src/gyeongju-jungdo-tower-exterior-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-jungdo-tower.py -- build-jungdo --render
gltfpack -i build-jungdo/gyeongju-jungdo-tower-exterior.glb -o assets/gyeongju-jungdo-tower-exterior.glb -cc -vp 16 -vn 10 -km
node --test tests/gyeongju-jungdo-tower-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-jungdo node tests/browser-gyeongju-jungdo-tower-exterior.ts
```

실제 Chromium의 `?place=jungdo-tower`와 독립 Cycles 전체·높은 외관을 올려보는 공개 사진 각도의 두 결과를 확인했다. Blender 재개방 50개 편집 메시(미리보기 지형 1개 포함), 좌표·지형·GLB 2개 테스트 통과.

[13회차 편집용 Blender의 중도타워 장면](../../../models/gyeongju-night-facilities-13.blend)

| 외관 전경 · Blender Cycles | 공개 사선 · Blender Cycles |
| --- | --- |
| ![구층 처마 전체](../../renders/gyeongju-jungdo-tower-exterior-overview.jpg) | ![구층 처마와 상륜을 올려본 각도](../../renders/gyeongju-jungdo-tower-exterior-public-angle.jpg) |

[실제 Chromium 화면](../../renders/gyeongju-jungdo-tower-exterior-browser.jpg)
