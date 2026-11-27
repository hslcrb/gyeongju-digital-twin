# 경주 옥산서원 역락문·무변루 공개 외피

안강읍 옥산서원길 216-27의 **역락문(亦樂門)**과 **무변루(無邊樓)** 두 동을 하나의 월드 GLB로 추가했다. 옥산서원 전체 복원이나 독락당·양동마을 관가정·불국사 재현이 아니다. 담장, 다른 재실과 주거 영역, 구인당·사당, 실내·출입 기능, 의례와 이용자, 인접 다리·길·마당·계곡 등은 다루지 않았다. 열린 구간을 내부 동선으로 만들지 않고, 보이는 외피 판문과 외부 양옆 난간만 모델링했다.

## 자료와 정확도

- [국가유산포털 보물 무변루](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaAsno=21720000&ccbaCpno=1123721720000&ccbaCtcd=37&ccbaKdcd=12&pageNo=1_1_1_0)의 무변루 정면과 [국가유산 디지털 서비스 무변루 공개 사진](https://digital.khs.go.kr/buis/buisDetail.do?bizUid=13983502643880499112&ctptNo=1123721720000&ctptUid=13921654500105000017&nation=&stakeholdersSes=) 중 정면 근경·우측면·외부 배면 사진으로 오래된 적갈색 기둥, 푸른 회색 판문, 일반 맞배와 낮은 두 부섭지붕의 고저 차를 대조했다.
- [경주시 공식 옥산서원 사진 자료](https://www.gyeongju.go.kr/tour/page.do?chaNo=3273&cmd=2&mnu_uid=2517)는 2017년 역락문 및 무변루 정면의 이름을 명시한다. [국가유산 디지털 서비스 역락문 외관 공개 사진](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333701540000&type=O&sn=3)의 기와·적갈색 기둥·석재와 [라펜트 공개 정면 사진](https://www.lafent.com/mbweb/magazine/view.html?gbn=02&news_id=5913&wrter=%EA%B9%80%EC%98%81%EB%AF%BC)를 대조했다. 문짝의 실제 개폐나 석단 전면의 별도 오르내리는 계단은 재현하지 않았다. 원본 페인트 문양이 아니라 새 기하 모양이며, 현판 역시 공개 명칭을 일반 글꼴로 새로 윤곽화했다. 사진과 서체 원본은 결과에 포함하지 않았다.
- [UNESCO 신청문서 공개 부속서](https://whc.unesco.org/document/168614) PDF 70쪽(인쇄 068쪽) 10·11번은 두 건물의 외부 위치를 서로 구분한다. PDF 72쪽(인쇄 070쪽)의 무변루 공개 입면과 73쪽(071쪽)의 단면 그림에서 지붕 높이 비례·양쪽 외부 부섭지붕 및 석조 기단 대략을 읽었다. 방이나 의례 공간의 내부 구조는 모델에 옮기지 않았다. 오차를 숨기지 않기 위해 눈대중 외피 규모를 현장 실측치로 쓰지 않는다.
- 지도에서 [역락문 W791068676 v1](https://www.openstreetmap.org/way/791068676) 6점, [무변루 W791068675 v1](https://www.openstreetmap.org/way/791068675) 4점 이름과 점열을 그대로 기단 기준으로 삼았다. 남북 방향의 몸체 폭은 각각 약 8.08m, 13.80m, OSM 무변루 몸체 바깥의 실제 보이는 두 작은 외부지붕까지 전체 약 18.4m이다. 두 중심 간 거리 약 11.4m. 가지·나무·담장을 추가하지 않았다. © OpenStreetMap contributors / ODbL 1.0.
- 지역 모델의 실제 Copernicus DSM 삼각형을 보간했다. 배포 지역 GLB와 같은 Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`. 표시용 기준 역락문 194.406494m, 무변루 196.927510m(차이 2.521016m)다. 250m 기반의 지역 지표에 각 기단 바닥을 약 18cm 삽입해 떠 보이지 않게 했고, 양끝 기둥의 개별 받침도 같은 면에 닿는다. 거친 지형 표시 때문에 석재 노출 높이는 현장 사진과 다를 수 있다. 별도 새 지면이나 도로 절개는 없다.
- 도시 외피 원본의 후보 owner 0, 지역·도로·도시·관가정·경주타워의 로컬 GLB와 보수적 외피 경계 교차 0. 기존 모든 GLB와 도로·수목은 그대로이며 모델 전환에 프록시 숨김이 없다. 배경 지형과 빛은 Blender 검수 렌더 전용이다.

## 구성·성능·검수

기와와 돌을 단순 재질로만 흉내내지 않고, 반복 기와 솟음부와 둥근 수막새, 보이는 외부 지붕 석단·기둥·목재 판재 및 얕은 릴리프 난간으로 만들었다. 편집 가능한 Blender에는 건물별 컬렉션 두 개와 미리보기 지형, 카메라가 있다. 웹은 웹 이미지·미리보기 지면·광원 없이 단일 world-space Meshopt GLB 540,724B이고, 재질 배치 77→32 draw, 46,688 삼각형이다. 퇴화한 중복 면 2개만 압축 과정에서 제외했다.

```sh
python scripts/derive-oksan-seowon.py oksan-public.osm data/gyeongju-oksan-seowon-exterior.json
node scripts/inspect-oksan-seowon-context.ts assets data/gyeongju-oksan-seowon-context.json
python scripts/prepare-oksan-seowon-places.py src/gyeongju-oksan-seowon-exterior-places.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-oksan-seowon.py -- build-oksan --render
gltfpack -i build-oksan/gyeongju-oksan-seowon-exterior.glb -o assets/gyeongju-oksan-seowon-exterior.glb -cc -vp 16 -vn 10 -km
node --test tests/gyeongju-oksan-seowon-exterior.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=build-oksan node tests/browser-gyeongju-oksan-seowon-exterior.ts
```

필요하면 Blender 생성기 `--font`로 Noto Serif CJK를 지정한다. 독립 Cycles 2컷, 위치/두 기단·양끝 지붕/3개 표식 Node 테스트, 33개 편집 가능 메시 .blend 재개방 및 Chromium의 `?place=oksan-gate`, `?place=oksan-mubyeonru` 두 별도 실제 지도 보기를 확인했다.

[15회차 Blender 원본의 두 외피](../../../models/gyeongju-night-facilities-15.blend) · [역락문 실제 Chromium](../../renders/gyeongju-oksan-seowon-exterior-oksan-gate-browser.jpg) · [무변루 실제 Chromium](../../renders/gyeongju-oksan-seowon-exterior-oksan-mubyeonru-browser.jpg).
