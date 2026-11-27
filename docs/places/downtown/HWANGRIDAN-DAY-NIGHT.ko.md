# 황리단길과 노동동 · 입면 2차, 낮과 밤

## 지도 위에 무엇이 새로 생겼나

| 모델 | 사실과 재현의 경계 | 낮 렌더 |
| --- | --- | --- |
| 올리브 | [경주시 주소](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7295&mnu_uid=2287)와 [입면·마당 사진](https://kr.trip.com/moments/detail/gyeongju-431-119446416/). 연두색 골목 문, 7-6 주소판, 나무 유리문, 낮은 벤치와 화분을 별개 메시로 제작. | [보기](../../renders/street-olivee.jpg) |
| 노워즈 | [경주시 태종로 744, 2층](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=22&mnu_uid=2287)과 [입구 사진](https://kr.trip.com/moments/detail/gyeongju-431-144822344/). 초록 창틀, 하얀 사각 타일·줄눈, 작은 붉은 간판을 건물에 직접 모델링. 층 높이는 근사. | [보기](../../renders/street-no-words.jpg) |
| 황남주택 | [경주시 주소](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=379&mnu_uid=4812)와 [시공사 사진](https://www.coteacote.co.kr/INNERCIRCLE/?bmode=view&idx=6681657). 흰 회벽·목재 격자·세로 간판과 자갈 마당, 테이블·의자까지 구현. 확인한 정면 한 동을 기준으로 했다. | [보기](../../renders/street-hwangnam-jutaek.jpg) |
| 황남 두꺼비식당 | [경주시 주소](https://www.gyeongju.go.kr/tour_bak/page.do?cmd=2&con_uid=7482&mnu_uid=2287)와 [관광공사 입구 사진](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=fe89168c-6d2f-44c1-8236-9e7ebbe070e0). 붉은 포털 전구 각각, 깊이가 보이는 입구·돌 디딤판·대나무를 분리. | [보기](../../renders/street-hwangnam-toad.jpg) |
| 프리미엄댄스학원 | [공식 채널](https://www.youtube.com/channel/UCBatunD4YgAwzy8Xrd1ucOw) 기준 **중앙로29번길 4, 2층**, 노동동 104-2. 좌표와 근접 OSM 건물 윤곽은 대조했으나 확인된 정면 사진이 없어 2층의 창호와 간판은 개념 모델이다. 다른 점포 상호나 실내 구조는 넣지 않았다. | [보기](../../renders/street-premium-dance-studio.jpg) |
| 황남쫀드기·경주 황금십원빵·가배향주 | 이전 주소·모델을 보존했다. [1차의 근거](HWANGRIDAN-STREETFRONTS.ko.md) 위에 청회색 처마·붉은 하부, 노란 간판·목재 박공, 벽돌·유리 표면을 구분해 광택과 미세 재질을 더했다. | [쫀드기](../../renders/street-hwangnam-jjondeugi.jpg) · [십원빵](../../renders/street-gyeongju-sipwonppang.jpg) |

지도에서 각 장소를 누르면 건물 정면으로 이동한다. 건물 외곽은 기존 OpenStreetMap 도심 스냅샷을 쓰고, [장소 원장](../../../src/hwangridan-streetfronts-places.json)에 주소, 고도, 사진 주소, OSM way와 변경 범위를 남겼다. 최대 **11개** 겹침 제거 영역(상점·학원 8곳 + 기존 3영역)을 지원하지만 도로·지형은 자르지 않는다. 주소점이 문지방·필지 중앙과 같다는 가정은 하지 않는다. 모든 거리 상점이 실측 재현된 것은 아니다.

## 실제 촬영 하늘, 별 방향, 그림자

아래 시각은 원래 비교 렌더의 기준이다. 운영은 [자동 예보·96개 하늘 라이브러리](../../engineering/GYEONGJU-SKY-ATLAS.ko.md)로 확장했다.

- **낮 14:30 KST**: Poly Haven의 [Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) (Greg Zaal·Jarod Guest, CC0). HDR 파노라마를 1,024×512 JPEG로 변환해 웹 배경과 편집 원본에 사용했다. 타 지역에서 찍은 실제 구름이며 해당 일자의 경주 날씨 기록은 아니다. 태양 방향은 경주의 날짜·시간 근사식으로 별도 계산한다.
- **밤 22:00 KST**: [Moonless Golf](https://polyhaven.com/a/moonless_golf) (Greg Zaal, CC0) 촬영본의 천정 쪽을 흐리게 섞어 색과 산란감만 사용한다. 촬영지 지평선, 불빛과 별 좌표는 끌어오지 않는다. [d3-celestial 카탈로그](https://github.com/ofrohn/d3-celestial/blob/master/data/stars.6.json)의 밝은 별 1,838개에서 [미 해군천문대 계산법](https://aa.usno.navy.mil/faq/alt_az)에 따라 경주 위경도·2026-11-26 22:00 KST의 별 방향을 계산하고 지평선 아래는 제외했다. 지형으로 가려지는 부분은 메시가 가린다. 별의 고유운동·세차·대기 굴절, 달, 실시간 밤 날씨는 재현하지 않는다. 목록은 [프로젝트 BSD 3-Clause](../../../assets/licenses/d3-celestial-stars.txt).
- 웹은 건물에 실제 그림자를 그린다. 낮은 선택한 장소 중심의 방향광, 밤은 따뜻한 스포트라이트가 입면과 노면을 비춘다. 기와·목재·회벽·벽돌·칠한 금속은 거칠기와 재질 변화가 다르게 보이도록 미터 단위의 셰이더를 적용했다. 옛 UI를 그대로 쓰고 **자료와 모델 범위 → 하늘 미리보기 → 밤으로 전환 → 밤하늘 올려다보기**로 하늘을 확인할 수 있다.
- Blender Cycles의 [황남주택 야간 렌더](../../renders/street-hwangnam-jutaek-night.jpg)와 [황남 두꺼비 야간 렌더](../../renders/street-hwangnam-toad-night.jpg)는 카탈로그 별과 면조명을 포함한다. 첫 검수에서 램프에 도심 모델의 km 단위를 중복 적용해 회벽이 과노출됐다. 환산을 바로잡아 기와·회벽·등불의 톤을 따로 보이게 했다. 렌더의 배경 바닥은 입면 검수용이며, 웹에서는 실제 좌표의 도로와 지형을 쓴다.

## 눈누와 재생성

[눈누 고운바탕](https://noonnu.cc/font_page/733)·[눈누 고운돋움](https://noonnu.cc/font_page/734)을 검토했다. 제작자 [고운바탕 원문](https://github.com/yangheeryu/Gowun-Batang/blob/master/OFL.txt)·[고운돋움 원문](https://github.com/yangheeryu/Gowun-Dodum/blob/master/OFL.txt)의 SIL OFL 1.1을 확인하고, 한옥 상호에는 바탕 굵은 획, 층수·입간판·학원 표기에는 돋움을 적용했다. 실제 상표 로고는 복사하지 않았다. 글자는 Blender에서 메시로 변환되어 브라우저가 글꼴을 추가로 내려받지 않는다. 원본 폰트 파일은 저장소에 넣지 않는다.

```sh
blender -b --python-exit-code 1 -P scripts/hwangridan-streetfronts.py -- out/street \
  --batang /path/to/GowunBatang-Bold.ttf --dodum /path/to/GowunDodum-Regular.ttf \
  --places src/hwangridan-streetfronts-places.json --render --new-renders --night
npx --no-install gltfpack -i out/street/hwangridan-streetfronts-raw.glb \
  -o assets/hwangridan-streetfronts.glb -cc -vpf -vn 12 -kn -km
```

[한 파일로 편집하는 상점·학원 Blender](../../../models/hwangridan-streetfronts.blend)에 여덟 장소, 개별 창호·간판 메시, 재질과 낮 하늘을 담았다. 경주 전역 원본 `models/gyeongju-world.blend`는 변경하지 않는다.

## 렌더 갤러리

| 올리브 · 골목문과 유리창 | 노워즈 · 초록 창호와 타일 |
| --- | --- |
| ![연두색 골목 문과 기와지붕, 실제 Blender 낮 렌더](../../renders/street-olivee.jpg) | ![태종로 노워즈 초록 창틀과 흰 타일의 실제 Blender 낮 렌더](../../renders/street-no-words.jpg) |

| 황남주택 · 회벽과 마당 | 황남 두꺼비 · 포털과 전구 |
| --- | --- |
| ![흰 회벽과 세로 간판, 자갈 마당이 보이는 실제 Blender 낮 렌더](../../renders/street-hwangnam-jutaek.jpg) | ![황남 두꺼비 붉은 입구와 전구 메시의 실제 Blender 낮 렌더](../../renders/street-hwangnam-toad.jpg) |
| ![황남주택 처마와 좌석, 계산한 별빛이 담긴 실제 Blender 야간 렌더](../../renders/street-hwangnam-jutaek-night.jpg) | ![두꺼비식당 입구 뒤로 그림자가 지고 주변에 따뜻한 불빛이 도는 실제 Blender 야간 렌더](../../renders/street-hwangnam-toad-night.jpg) |

| 황남쫀드기 · 붉은 하단과 목재 | 경주 황금십원빵 · 노란 간판과 박공 |
| --- | --- |
| ![황남쫀드기 포석로 사진 기반 근사 모델](../../renders/street-hwangnam-jjondeugi.jpg) | ![경주 황금십원빵의 글자와 주화 장식을 별개로 모델링한 낮 렌더](../../renders/street-gyeongju-sipwonppang.jpg) |

![프리미엄댄스학원: 공식 주소와 OSM 건물 윤곽을 바탕으로 하되 확인되지 않은 2층 창호·간판을 개념으로 그린 Blender 렌더](../../renders/street-premium-dance-studio.jpg)
